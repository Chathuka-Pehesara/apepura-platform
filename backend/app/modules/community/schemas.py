"""Pydantic schemas for Community Confirmations, Comments, Abuse Flags & Safety Warnings."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ConfirmationPayload(BaseModel):
    """Request body for API-019 (POST /api/v1/incidents/{id}/confirm)."""

    confirmation_type: Literal["STILL_PRESENT", "RESOLVED", "WORSENED"]
    notes: str | None = Field(default=None, max_length=500)


class ConfirmationResponse(BaseModel):
    """Response body for API-019."""

    confirmation_id: uuid.UUID
    incident_id: uuid.UUID
    confirmation_type: str
    reliability_score: int
    created_at: datetime


class AdditionalEvidencePayload(BaseModel):
    """Request body for API-020 (POST /api/v1/incidents/{id}/evidence)."""

    evidence_id: uuid.UUID
    is_post_repair: bool = False
    notes: str | None = Field(default=None, max_length=500)


class CommentPayload(BaseModel):
    """Request body for API-022 (POST /api/v1/incidents/{id}/comments)."""

    body: str = Field(min_length=2, max_length=1000)


class CommentResponse(BaseModel):
    """Public comment item for API-021 / API-022 (no raw PII)."""

    id: uuid.UUID
    incident_id: uuid.UUID
    author_badge: str
    body: str
    is_hidden: bool = False
    created_at: datetime


class AbuseFlagPayload(BaseModel):
    """Request body for API-023 (POST /api/v1/moderation/flags)."""

    target_type: Literal["INCIDENT", "COMMENT", "MEDIA"]
    target_id: uuid.UUID
    reason: str = Field(min_length=3, max_length=300)


class AbuseFlagResponse(BaseModel):
    """Response body for API-023."""

    flag_id: uuid.UUID
    status: str = "OPEN"
    created_at: datetime


class SafetyWarningPayload(BaseModel):
    """Request body for API-024 (POST /api/v1/incidents/{id}/safety-warnings)."""

    hazard_type: str = Field(min_length=2, max_length=64)
    messages: dict[Literal["si", "ta", "en"], str]


class SafetyWarningResponse(BaseModel):
    """Response body for API-024."""

    warning_id: uuid.UUID
    incident_id: uuid.UUID
    hazard_type: str
    messages: dict[str, str]
    status: str = "ACTIVE"
    created_at: datetime
