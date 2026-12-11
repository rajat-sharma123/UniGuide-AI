"""SQLite + SQLAlchemy persistence for UniGuide AI demonstration referrals."""

from __future__ import annotations

import os
import secrets
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import List

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, JSON, String, Text, create_engine, inspect, text
from sqlalchemy.orm import declarative_base, relationship, sessionmaker

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_DB_PATH = ROOT_DIR / "backend" / "saharoute.db"

DB_URL = os.environ.get("SAHAROUTE_DATABASE_URL") or f"sqlite:///{os.environ.get('SAHAROUTE_DB_PATH', str(DEFAULT_DB_PATH))}"

engine = create_engine(
    DB_URL,
    connect_args={"check_same_thread": False} if DB_URL.startswith("sqlite") else {},
    future=True,
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
Base = declarative_base()

VALID_STATUSES: List[str] = [
    "Draft",
    "Submitted",
    "Accepted",
    "Appointment Scheduled",
    "Connected",
    "Follow-up Required",
    "Cancelled",
    "Declined",
]

ALLOWED_TRANSITIONS = {
    "Draft": {"Submitted", "Cancelled"},
    "Submitted": {"Accepted", "Follow-up Required", "Cancelled", "Declined"},
    "Accepted": {"Appointment Scheduled", "Follow-up Required", "Cancelled", "Declined"},
    "Appointment Scheduled": {"Connected", "Follow-up Required", "Cancelled", "Declined"},
    "Follow-up Required": {"Accepted", "Appointment Scheduled", "Connected", "Cancelled", "Declined"},
    "Connected": {"Follow-up Required"},
    "Cancelled": set(),
    "Declined": set(),
}


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Referral(Base):
    __tablename__ = "referrals"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    reference_number = Column(String(32), unique=True, nullable=False, index=True)
    access_token = Column(String(64), nullable=False)
    department_id = Column(String(64), nullable=False)
    department_name = Column(String(128), nullable=False)
    student_name = Column(String(128), nullable=False, default="")
    phone_number = Column(String(32), nullable=False, default="")
    email = Column(String(254), nullable=False, default="")
    support_categories = Column(Text, nullable=False)  # JSON list string
    referral_summary = Column(Text, nullable=False)
    shared_fields = Column(Text, nullable=False)  # JSON list string
    preferred_channel = Column(String(64), nullable=False, default="Video Call")
    accessibility_needs = Column(Text, nullable=False, default="[]")  # JSON list string
    consent_given = Column(Boolean, nullable=False, default=False)
    consent_timestamp = Column(DateTime(timezone=True), nullable=True)
    status = Column(String(32), nullable=False, default="Submitted")
    is_simulated = Column(Boolean, nullable=False, default=True)
    next_action = Column(Text, nullable=False)
    appointment_window = Column(String(128), nullable=True)
    appointment = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    events = relationship(
        "ReferralEvent",
        back_populates="referral",
        cascade="all, delete-orphan",
        order_by="ReferralEvent.created_at",
    )


class ReferralEvent(Base):
    __tablename__ = "referral_events"

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    referral_id = Column(String(36), ForeignKey("referrals.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(String(32), nullable=False)
    actor = Column(String(64), nullable=False, default="Student")
    note = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    referral = relationship("Referral", back_populates="events")


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
    referral_columns = {
        "appointment": "JSON",
        "student_name": "VARCHAR(128) NOT NULL DEFAULT ''",
        "phone_number": "VARCHAR(32) NOT NULL DEFAULT ''",
        "email": "VARCHAR(254) NOT NULL DEFAULT ''",
    }
    with engine.begin() as connection:
        existing_columns = {
            column["name"] for column in inspect(connection).get_columns("referrals")
        }
        for column_name, column_definition in referral_columns.items():
            if column_name not in existing_columns:
                connection.execute(
                    text(
                        f"ALTER TABLE referrals ADD COLUMN {column_name} {column_definition}"
                    )
                )


def generate_reference_number() -> str:
    stamp = datetime.now(timezone.utc).strftime("%y%m%d")
    code = secrets.token_hex(3).upper()
    return f"SR-{stamp}-{code}"


def generate_access_token() -> str:
    return secrets.token_urlsafe(24)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
