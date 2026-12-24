"""Pydantic schemas for OTP Authentication & JWT (API-001..004)."""

import re
import uuid
from typing import Literal

from pydantic import BaseModel, Field, model_validator

_SL_PHONE_RE = re.compile(r"^\+947\d{8}$")
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class OtpRequestPayload(BaseModel):
    """Request body for API-001 (POST /api/v1/auth/otp/request)."""

    phone_e164: str | None = None
    email: str | None = None
    lang: Literal["si", "ta", "en"] = "en"

    @model_validator(mode="after")
    def validate_identifier(self) -> "OtpRequestPayload":
        """Ensure exactly one valid Sri Lankan phone (+947xxxxxxxx) or email is provided."""
        if bool(self.phone_e164) == bool(self.email):
            raise ValueError("Provide exactly one of phone_e164 or email")
        if self.phone_e164 and not _SL_PHONE_RE.match(self.phone_e164):
            raise ValueError("phone_e164 must match Sri Lankan E.164 format (+947xxxxxxxx)")
        if self.email and not _EMAIL_RE.match(self.email):
            raise ValueError("Invalid email address format")
        return self

    @property
    def identifier(self) -> str:
        """Return the normalized target identifier."""
        return self.phone_e164 or (self.email or "").lower()


class OtpRequestResponse(BaseModel):
    """Response body for API-001."""

    status: str = "sent"
    channel: Literal["sms", "email"]
    expires_in_seconds: int = 300


class OtpVerifyPayload(BaseModel):
    """Request body for API-002 (POST /api/v1/auth/otp/verify)."""

    identifier: str = Field(min_length=3, max_length=255)
    otp_code: str = Field(pattern=r"^\d{6}$")
    lang: Literal["si", "ta", "en"] = "en"


class AuthUserSummary(BaseModel):
    """Non-sensitive authenticated user summary returned with tokens."""

    id: uuid.UUID
    preferred_lang: str
    roles: list[str]
    organization_id: uuid.UUID | None = None
    display_name: str | None = None


class TokenPairResponse(BaseModel):
    """Response body for API-002 and API-003."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"  # noqa: S105
    expires_in: int
    user: AuthUserSummary


class RefreshPayload(BaseModel):
    """Request body for API-003 (POST /api/v1/auth/refresh) and API-004 (logout)."""

    refresh_token: str = Field(min_length=10)


class PasswordSetPayload(BaseModel):
    """Request body for POST /api/v1/auth/password/set (after email OTP verify)."""

    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    full_name: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=32)


class PasswordLoginPayload(BaseModel):
    """Request body for POST /api/v1/auth/password/login."""

    email: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=8, max_length=128)
