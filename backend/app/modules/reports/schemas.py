"""Pydantic schemas for Citizen Report Submission & History (API-009, API-011)."""

import uuid
from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ReportCreatePayload(BaseModel):
    """Request body for API-009 (POST /api/v1/reports)."""

    idempotency_key: uuid.UUID
    category_code: str = Field(default="ROAD_INFRASTRUCTURE", min_length=2, max_length=64)
    lat: float = Field(ge=-90.0, le=90.0)
    lng: float = Field(ge=-180.0, le=180.0)
    gps_accuracy_m: float | None = Field(default=None, ge=0.0)
    location_source: Literal["GPS", "MANUAL_PIN", "EXIF"] = "GPS"
    raw_text: str = Field(default="", max_length=5000)
    language: Literal["si", "ta", "en"] = "en"
    category_attributes: dict[str, Any] = Field(default_factory=dict)


class ReportCreatedResponse(BaseModel):
    """Response body for API-009."""

    report_id: uuid.UUID
    incident_id: uuid.UUID
    reference_code: str
    status: str = "REPORTED"
    adm1_pcode: str | None = None
    adm2_pcode: str | None = None
    adm3_pcode: str | None = None
    adm4_pcode: str | None = None
    road_name: str | None = None
    ai_queued: bool
    created_at: datetime


class MyReportSummary(BaseModel):
    """Item schema for API-011 (GET /api/v1/reports/mine)."""

    report_id: uuid.UUID
    incident_id: uuid.UUID
    reference_code: str
    category_code: str
    status: str
    created_at: datetime
