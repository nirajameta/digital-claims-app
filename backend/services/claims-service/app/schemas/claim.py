import re
from datetime import date, datetime
from decimal import Decimal
from uuid import UUID

from pydantic import BaseModel, Field, field_validator

from shared.sanitize import sanitize_text

POLICY_RE = re.compile(r"^[A-Z0-9-]{6,32}$")
CONFIRMATION_TEMPLATE = (
    "Your insurance claim has been submitted successfully. "
    "Claim reference {reference}. Our team will review your documents shortly."
)


class ClaimCreate(BaseModel):
    policy_number: str = Field(min_length=6, max_length=32)
    claim_type: str
    incident_date: date
    description: str = Field(min_length=20, max_length=4000)
    estimated_amount: Decimal = Field(ge=0, le=Decimal("10000000"))

    @field_validator("policy_number")
    @classmethod
    def clean_policy(cls, value: str) -> str:
        cleaned = sanitize_text(value, max_length=32).upper().replace(" ", "")
        if not POLICY_RE.match(cleaned):
            raise ValueError("Policy number must be 6-32 letters, numbers, or hyphens")
        return cleaned

    @field_validator("claim_type")
    @classmethod
    def clean_type(cls, value: str) -> str:
        cleaned = sanitize_text(value).lower()
        allowed = {"auto", "home", "health", "life", "other"}
        if cleaned not in allowed:
            raise ValueError("Invalid claim type")
        return cleaned

    @field_validator("description")
    @classmethod
    def clean_description(cls, value: str) -> str:
        cleaned = sanitize_text(value, max_length=4000)
        if len(cleaned) < 20:
            raise ValueError("Description must be at least 20 characters")
        return cleaned

    @field_validator("incident_date")
    @classmethod
    def not_future(cls, value: date) -> date:
        if value > date.today():
            raise ValueError("Incident date cannot be in the future")
        if value.year < 2000:
            raise ValueError("Incident date is too far in the past")
        return value


class DocumentResponse(BaseModel):
    id: UUID
    original_filename: str
    content_type: str
    size_bytes: int

    model_config = {"from_attributes": True}


class ClaimResponse(BaseModel):
    id: UUID
    reference_number: str
    policy_number: str
    claim_type: str
    incident_date: date
    description: str
    estimated_amount: Decimal
    status: str
    confirmation_message: str
    created_at: datetime
    documents: list[DocumentResponse] = []

    model_config = {"from_attributes": True}
