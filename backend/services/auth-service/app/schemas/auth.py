import re
from uuid import UUID

from pydantic import BaseModel, EmailStr, Field, field_validator

from shared.sanitize import sanitize_email, sanitize_text

PHONE_RE = re.compile(r"^\+?[0-9]{10,15}$")
PASSWORD_RE = re.compile(r"^(?=.*[A-Za-z])(?=.*\d).{8,72}$")


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=72)
    full_name: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=10, max_length=16)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return sanitize_email(value)

    @field_validator("full_name")
    @classmethod
    def clean_name(cls, value: str) -> str:
        cleaned = sanitize_text(value, max_length=120)
        if len(cleaned) < 2:
            raise ValueError("Full name is required")
        return cleaned

    @field_validator("phone")
    @classmethod
    def clean_phone(cls, value: str) -> str:
        cleaned = sanitize_text(value).replace(" ", "").replace("-", "")
        if not PHONE_RE.match(cleaned):
            raise ValueError("Phone must be 10-15 digits, optional leading +")
        return cleaned

    @field_validator("password")
    @classmethod
    def strong_password(cls, value: str) -> str:
        if not PASSWORD_RE.match(value):
            raise ValueError("Password must be 8-72 characters and include a letter and a number")
        return value


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=72)

    @field_validator("email")
    @classmethod
    def clean_email(cls, value: str) -> str:
        return sanitize_email(value)


class UserResponse(BaseModel):
    id: UUID
    email: EmailStr
    full_name: str
    phone: str
    is_active: bool

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse
