"""Responsible AI safety, privacy protection, and urgent-help routing rules.

UniGuide AI is a student support-navigation prototype and NOT a medical diagnostic,
crisis intervention, or clinical risk-scoring system.
"""

from __future__ import annotations

import hashlib
import re
from typing import Dict, List

# Explicit non-diagnostic urgent-help trigger phrases indicating immediate danger
# or an explicit request for urgent human assistance.
# This check runs deterministically BEFORE and INDEPENDENTLY of ML classification.
URGENT_HELP_PHRASES: List[str] = [
    "kill myself",
    "end my life",
    "want to die",
    "suicidal",
    "suicide",
    "self-harm",
    "self harm",
    "hurt myself",
    "harm myself",
    "not safe right now",
    "immediate danger",
    "emergency help",
    "urgent help",
    "crisis right now",
    "need urgent assistance",
    "speak to a human immediately",
    "unsafe at home",
    "unsafe in my hostel",
    "being threatened",
    "assault",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
PHONE_RE = re.compile(r"(?:\+?\d{1,3}[\s.-]?)?(?:\(?\d{3}\)?[\s.-]?\d{3}[\s.-]?\d{4}|\d{8,12})")
STUDENT_ID_RE = re.compile(r"\b(?:id|roll|reg|student\s*id)[:#\s-]*[A-Za-z0-9-]{5,15}\b", re.IGNORECASE)


def sanitize_pii(text: str) -> str:
    """Mask obvious PII patterns (emails, phone numbers, student IDs) before storage or ML inference."""
    if not text:
        return ""
    cleaned = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    cleaned = PHONE_RE.sub("[REDACTED_PHONE]", cleaned)
    cleaned = STUDENT_ID_RE.sub("[REDACTED_ID]", cleaned)
    return cleaned.strip()


def safe_log_digest(text: str) -> str:
    """Return a non-reversible SHA-256 prefix and character count so raw student messages are never logged."""
    digest = hashlib.sha256(text.encode("utf-8", errors="ignore")).hexdigest()[:12]
    return f"sha256:{digest} (len={len(text)})"


def detect_urgent_support_need(text: str, explicit_urgent_request: bool = False) -> Dict[str, object]:
    """Check whether immediate human/emergency support options must be displayed.

    Does NOT generate clinical risk scores or diagnoses. Independent of ML model execution.
    """
    normalized = (text or "").lower().strip()
    matched = [phrase for phrase in URGENT_HELP_PHRASES if phrase in normalized]
    triggered = bool(explicit_urgent_request or matched)

    if not triggered:
        return {
            "urgent_triggered": False,
            "reason": None,
            "guidance": None,
            "options": [],
        }

    return {
        "urgent_triggered": True,
        "reason": (
            "Explicit request for urgent human assistance"
            if explicit_urgent_request and not matched
            else "Message contains phrases indicating immediate safety concern or urgent human-support request"
        ),
        "guidance": (
            "UniGuide AI is a navigation prototype and cannot provide emergency response or clinical care. "
            "If you or someone else is in immediate danger, please contact your local official emergency service "
            "or a trusted person immediately."
        ),
        "options": [
            {
                "title": "Local Official Emergency Services",
                "description": (
                    "Call your country's official emergency number immediately "
                    "(e.g., 112 in India/EU, 911 in US/Canada, 999 in UK) or go to the nearest emergency room."
                ),
                "channel": "Official Emergency Dispatch",
                "availability": "24/7 Immediate",
            },
            {
                "title": "On-Campus Security & Duty Welfare Officer (Demo Directory)",
                "description": (
                    "Reach your university's official 24/7 Campus Security Desk or Duty Welfare Officer "
                    "listed on your official university ID card or campus portal."
                ),
                "channel": "In-person Campus Security / Official University Portal",
                "availability": "24/7 (Demonstration reference — verify your institution's directory)",
            },
            {
                "title": "Walk-In Student Health & Counselling Triage",
                "description": (
                    "Visit your Student Health Services or Counselling reception desk during campus hours and ask "
                    "for an urgent same-day human check-in without waiting for an online booking."
                ),
                "channel": "Walk-in Human Support",
                "availability": "Campus Operating Hours",
            },
        ],
    }


RESPONSIBLE_AI_NOTICE = (
    "UniGuide AI is a student support-navigation prototype. It does not diagnose medical or mental health "
    "conditions, does not compute clinical risk scores, and never makes automated disciplinary decisions."
)
