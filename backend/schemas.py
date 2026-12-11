"""Pydantic request and response schemas for UniGuide AI FastAPI backend."""

from __future__ import annotations

import re
from datetime import date, time
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field, field_validator, model_validator


class ChatTurn(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=500)

    @field_validator("content")
    @classmethod
    def validate_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Chat messages cannot be empty.")
        return value


class ChatRequest(BaseModel):
    messages: List[ChatTurn] = Field(..., min_length=1, max_length=12)
    consent_given: bool

    @model_validator(mode="after")
    def validate_message_order(self) -> "ChatRequest":
        if self.messages[-1].role != "user":
            raise ValueError("The latest chat message must be from the student.")
        if any(
            self.messages[index].role == self.messages[index - 1].role
            for index in range(1, len(self.messages))
        ):
            raise ValueError("Chat roles must alternate between student and assistant.")
        return self


class AnalyzeRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=3000)
    manual_categories: List[str] = Field(default_factory=list)
    explicit_urgent_request: bool = False


class RecommendRequest(BaseModel):
    needs: List[str] = Field(..., min_length=1)
    category_probabilities: Optional[Dict[str, float]] = None
    student_type: str = Field(default="all")
    preferred_channel: str = Field(default="Video Call")
    accessibility_requirements: List[str] = Field(default_factory=list)
    mandatory_accessibility: bool = False
    routing_weights: Optional[Dict[str, float]] = None
    top_k: int = Field(default=6, ge=1, le=12)


class ReferralCreateRequest(BaseModel):
    department_id: str = Field(..., min_length=1)
    student_name: str = Field(..., min_length=1, max_length=128)
    phone_number: str = Field(..., min_length=7, max_length=32)
    email: str = Field(..., min_length=3, max_length=254)
    support_categories: List[str] = Field(..., min_length=1)
    referral_summary: str = Field(..., min_length=10, max_length=2500)
    shared_fields: List[str] = Field(
        default_factory=lambda: ["Support Categories", "Edited Referral Summary", "Preferred Communication Channel"]
    )
    preferred_channel: str = Field(default="Video Call")
    accessibility_needs: List[str] = Field(default_factory=list)
    consent_given: bool = Field(...)

    @field_validator("phone_number")
    @classmethod
    def validate_phone_number(cls, value: str) -> str:
        value = value.strip()
        if not re.fullmatch(r"\+?[0-9][0-9 .()\-]{5,30}", value):
            raise ValueError("Enter a valid phone number.")
        return value

    @field_validator("student_name")
    @classmethod
    def validate_student_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Enter your name.")
        return value

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        value = value.strip().lower()
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", value):
            raise ValueError("Enter a valid email address.")
        return value


class AppointmentDetails(BaseModel):
    date: date
    time: time
    venue: str = Field(min_length=1, max_length=160)
    route_head: str = Field(min_length=1, max_length=128)
    with_whom: Optional[str] = Field(default=None, max_length=128)

    @field_validator("venue", "route_head", "with_whom", mode="before")
    @classmethod
    def strip_booking_text(cls, value: Any) -> Any:
        if isinstance(value, str):
            stripped = value.strip()
            return stripped or None
        return value


class ReferralStatusUpdateRequest(BaseModel):
    status: str = Field(..., min_length=1)
    note: Optional[str] = Field(default=None, max_length=500)
    appointment_window: Optional[str] = Field(default=None, max_length=128)
    appointment: Optional[AppointmentDetails] = None
    actor: str = Field(default="Department Coordinator", max_length=64)

    @model_validator(mode="after")
    def require_scheduling_status(self) -> ReferralStatusUpdateRequest:
        if self.appointment and self.status != "Appointment Scheduled":
            raise ValueError("Appointment details require Appointment Scheduled status.")
        return self


class ReferralFollowUpRequest(BaseModel):
    note: str = Field(
        default="Student requested a follow-up update on pending referral.",
        min_length=3,
        max_length=500,
    )


class ReferralCancelRequest(BaseModel):
    reason: str = Field(default="Cancelled by student.", min_length=3, max_length=500)


class HealthResponse(BaseModel):
    status: str
    service: str
    model_loaded: bool
    database_ready: bool
    responsible_ai_notice: str
