"""Closed-loop demonstration referral service backed by SQLite + SQLAlchemy."""

from __future__ import annotations

import json
from datetime import date, datetime, timedelta
from typing import Dict, Optional

from fastapi import HTTPException, status
from sqlalchemy import or_
from sqlalchemy.orm import Session

from backend.database import (
    ALLOWED_TRANSITIONS,
    VALID_STATUSES,
    Referral,
    ReferralEvent,
    generate_access_token,
    generate_reference_number,
    utcnow,
)
from backend.routing_engine import DEPT_BY_ID
from backend.safety import sanitize_pii
from backend.schemas import AppointmentDetails, ReferralCreateRequest

LIFECYCLE_STEPS = ["Draft", "Submitted", "Accepted", "Appointment Scheduled", "Connected"]


def _next_working_date(start_dt: Optional[datetime], days_ahead: int) -> date:
    base_dt = start_dt or utcnow()
    target = base_dt.date() + timedelta(days=max(1, int(days_ahead)))
    while target.weekday() >= 5:
        target += timedelta(days=1)
    return target


def _default_appointment_for_referral(ref: Referral, dept: Dict) -> Dict[str, str]:
    wait_days = int(dept.get("estimated_waiting_days") or 2)
    slot_date = _next_working_date(ref.created_at, wait_days)
    return {
        "date": slot_date.isoformat(),
        "time": "10:30",
        "venue": dept.get("default_venue") or f"{ref.department_name} Office (Demo)",
        "route_head": dept.get("council_head") or f"{ref.department_name} Head (Demo)",
        "with_whom": dept.get("default_specialist") or f"{ref.department_name} Specialist (Demo)",
    }


def _count_all_scheduled_appointments(db: Session) -> int:
    rows = (
        db.query(ReferralEvent.referral_id, ReferralEvent.status)
        .order_by(ReferralEvent.referral_id, ReferralEvent.created_at)
        .all()
    )
    total = 0
    prev_by_ref: Dict[str, str] = {}
    for ref_id, ev_status in rows:
        if ev_status == "Appointment Scheduled" and prev_by_ref.get(ref_id) != "Appointment Scheduled":
            total += 1
        prev_by_ref[ref_id] = ev_status
    return total


def _serialize_referral(ref: Referral, include_token: bool = False, db: Optional[Session] = None) -> Dict:
    events = [
        {
            "id": ev.id,
            "status": ev.status,
            "actor": ev.actor,
            "note": ev.note,
            "created_at": ev.created_at.isoformat() if ev.created_at else None,
        }
        for ev in ref.events
    ]
    appointment_count = sum(
        event["status"] == "Appointment Scheduled"
        and (index == 0 or events[index - 1]["status"] != "Appointment Scheduled")
        for index, event in enumerate(events)
    )
    dept = DEPT_BY_ID.get(ref.department_id, {})
    total_all = _count_all_scheduled_appointments(db) if db is not None else appointment_count
    data = {
        "id": ref.id,
        "reference_number": ref.reference_number,
        "department_id": ref.department_id,
        "department_name": ref.department_name,
        "council_head": dept.get("council_head", ""),
        "default_venue": dept.get("default_venue", ""),
        "default_specialist": dept.get("default_specialist", ""),
        "student_name": ref.student_name,
        "phone_number": ref.phone_number,
        "email": ref.email,
        "support_categories": json.loads(ref.support_categories),
        "referral_summary": ref.referral_summary,
        "shared_fields": json.loads(ref.shared_fields),
        "preferred_channel": ref.preferred_channel,
        "accessibility_needs": json.loads(ref.accessibility_needs),
        "consent_given": ref.consent_given,
        "consent_timestamp": ref.consent_timestamp.isoformat() if ref.consent_timestamp else None,
        "status": ref.status,
        "is_simulated": ref.is_simulated,
        "simulation_notice": "Simulated demonstration referral — no live university record is transmitted.",
        "next_action": ref.next_action,
        "appointment_window": ref.appointment_window,
        "appointment": ref.appointment,
        "default_appointment": _default_appointment_for_referral(ref, dept),
        "appointment_count": appointment_count,
        "total_appointments_all_referrals": total_all,
        "lifecycle_steps": LIFECYCLE_STEPS,
        "events": events,
        "created_at": ref.created_at.isoformat() if ref.created_at else None,
        "updated_at": ref.updated_at.isoformat() if ref.updated_at else None,
    }
    if include_token:
        data["access_token"] = ref.access_token
    return data


def _next_action_for_status(current_status: str, dept_name: str, appointment_window: Optional[str]) -> str:
    if current_status == "Submitted":
        return f"Awaiting intake review from {dept_name} (Demo Queue)."
    if current_status == "Accepted":
        return f"{dept_name} accepted your request and is assigning an appointment slot."
    if current_status == "Appointment Scheduled":
        slot = f" ({appointment_window})" if appointment_window else ""
        return f"Prepare for your scheduled session with {dept_name}{slot}."
    if current_status == "Connected":
        return f"You are connected with {dept_name}. You may still request a follow-up if needed."
    if current_status == "Follow-up Required":
        return f"Follow-up flagged — {dept_name} coordinator has been notified to respond."
    if current_status == "Cancelled":
        return "Referral cancelled by student. You may start a new support check-in anytime."
    if current_status == "Declined":
        return "Department indicated a different unit is more appropriate; please review alternative options."
    return "Pending next step."


def create_referral(db: Session, req: ReferralCreateRequest) -> Dict:
    if not req.consent_given:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Explicit student consent is required before submitting a referral.",
        )

    dept = DEPT_BY_ID.get(req.department_id)
    if not dept:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Unknown department_id: {req.department_id}",
        )

    cleaned_summary = sanitize_pii(req.referral_summary)
    if len(cleaned_summary) < 10:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="Referral summary must contain at least 10 characters after sanitization.",
        )

    now = utcnow()
    ref = Referral(
        reference_number=generate_reference_number(),
        access_token=generate_access_token(),
        department_id=dept["department_id"],
        department_name=dept["department_name"],
        student_name=req.student_name,
        phone_number=req.phone_number,
        email=req.email,
        support_categories=json.dumps(req.support_categories),
        referral_summary=cleaned_summary,
        shared_fields=json.dumps(req.shared_fields),
        preferred_channel=req.preferred_channel,
        accessibility_needs=json.dumps(req.accessibility_needs),
        consent_given=True,
        consent_timestamp=now,
        status="Submitted",
        is_simulated=True,
        next_action=_next_action_for_status("Submitted", dept["department_name"], None),
        created_at=now,
        updated_at=now,
    )
    db.add(ref)
    db.flush()

    db.add(
        ReferralEvent(
            referral_id=ref.id,
            status="Draft",
            actor="Student",
            note="Student reviewed shared information and confirmed referral details.",
            created_at=now,
        )
    )
    db.add(
        ReferralEvent(
            referral_id=ref.id,
            status="Submitted",
            actor="Student",
            note=f"Explicit consent recorded. Demonstration referral submitted to {dept['department_name']}.",
            created_at=now,
        )
    )
    db.commit()
    db.refresh(ref)
    return _serialize_referral(ref, include_token=True, db=db)


def get_referral_by_identifier(
    db: Session, identifier: str, token: Optional[str]
) -> Dict:
    ref = (
        db.query(Referral)
        .filter(or_(Referral.id == identifier, Referral.reference_number == identifier))
        .first()
    )
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referral not found.")
    if not token or token != ref.access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid referral access token is required to view this referral.",
        )
    return _serialize_referral(ref, include_token=False, db=db)


def update_referral_status(
    db: Session,
    identifier: str,
    new_status: str,
    note: Optional[str],
    appointment_window: Optional[str],
    token: Optional[str],
    actor: str,
    appointment: Optional[AppointmentDetails] = None,
) -> Dict:
    if new_status not in VALID_STATUSES:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Invalid status '{new_status}'. Must be one of {VALID_STATUSES}.",
        )
    ref = (
        db.query(Referral)
        .filter(or_(Referral.id == identifier, Referral.reference_number == identifier))
        .first()
    )
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referral not found.")
    if not token or token != ref.access_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Valid referral access token is required to update this demonstration referral.",
        )

    allowed = ALLOWED_TRANSITIONS.get(ref.status, set())
    if new_status != ref.status and new_status not in allowed:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Transition from '{ref.status}' to '{new_status}' is not allowed.",
        )

    now = utcnow()
    if new_status == "Appointment Scheduled":
        if appointment is not None:
            ref.appointment = appointment.model_dump(mode="json", exclude_none=True)
            appointment_window = f"{appointment.date:%d %b %Y}, {appointment.time:%H:%M}"
        elif ref.status != new_status or appointment_window:
            ref.appointment = None
            appointment_window = appointment_window or ""
    ref.status = new_status
    if appointment_window is not None:
        ref.appointment_window = appointment_window or None
    ref.next_action = _next_action_for_status(new_status, ref.department_name, ref.appointment_window)
    ref.updated_at = now

    ev_note = note or f"Status updated to {new_status} (Simulated Department Action)."
    db.add(ReferralEvent(referral_id=ref.id, status=new_status, actor=actor, note=ev_note, created_at=now))
    db.commit()
    db.refresh(ref)
    return _serialize_referral(ref, include_token=False, db=db)


def cancel_referral(
    db: Session,
    identifier: str,
    token: Optional[str],
    reason: str,
) -> Dict:
    ref = (
        db.query(Referral)
        .filter(or_(Referral.id == identifier, Referral.reference_number == identifier))
        .first()
    )
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referral not found.")
    if not token or token != ref.access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Valid referral access token required.")
    if ref.status in {"Cancelled", "Declined"}:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=f"Referral is already {ref.status}.")

    now = utcnow()
    ref.status = "Cancelled"
    ref.next_action = _next_action_for_status("Cancelled", ref.department_name, None)
    ref.updated_at = now
    db.add(
        ReferralEvent(
            referral_id=ref.id,
            status="Cancelled",
            actor="Student",
            note=sanitize_pii(reason),
            created_at=now,
        )
    )
    db.commit()
    db.refresh(ref)
    return _serialize_referral(ref, include_token=False, db=db)


def request_follow_up(
    db: Session,
    identifier: str,
    token: Optional[str],
    note: str,
) -> Dict:
    ref = (
        db.query(Referral)
        .filter(or_(Referral.id == identifier, Referral.reference_number == identifier))
        .first()
    )
    if not ref:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Referral not found.")
    if not token or token != ref.access_token:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Valid referral access token required.")
    if ref.status in {"Cancelled", "Declined"}:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Cannot request follow-up for a {ref.status} referral.",
        )

    now = utcnow()
    ref.status = "Follow-up Required"
    ref.next_action = _next_action_for_status("Follow-up Required", ref.department_name, ref.appointment_window)
    ref.updated_at = now
    db.add(
        ReferralEvent(
            referral_id=ref.id,
            status="Follow-up Required",
            actor="Student",
            note=sanitize_pii(note),
            created_at=now,
        )
    )
    db.commit()
    db.refresh(ref)
    return _serialize_referral(ref, include_token=False, db=db)
