"""Pydantic schemas for Public Incident Map, Nearby & Detail APIs (API-012..015, SEC-004)."""

import uuid
from datetime import datetime

from pydantic import BaseModel


class PublicIncidentPin(BaseModel):
    """Anonymized public incident summary (zero reporter PII per SEC-004)."""

    id: uuid.UUID
    reference_code: str
    category_code: str
    sub_category_code: str | None = None
    status: str
    severity: str
    lat: float
    lng: float
    adm3_pcode: str | None = None
    road_name: str | None = None
    reliability_score: int = 0
    created_at: datetime


class NearbyIncidentItem(PublicIncidentPin):
    """Nearby open incident item for duplicate prevention (API-013, FR-010)."""

    distance_m: float


class EvidencePhotoItem(BaseModel):
    """Public/owner-safe image attachment metadata for an incident."""

    id: uuid.UUID
    url: str
    media_type: str
    created_at: datetime


class IncidentDetailResponse(PublicIncidentPin):
    """Detailed public incident view (API-014)."""

    evidence_count: int = 0
    confirmation_count: int = 0
    is_ai_triaged: bool = False
    description: str | None = None
    report_id: uuid.UUID | None = None
    evidence: list[EvidencePhotoItem] = []
    agent_triage: dict[str, object] | None = None


class IncidentTimelineEvent(BaseModel):
    """Public timeline entry for an incident (API-015)."""

    id: uuid.UUID
    action: str
    from_status: str | None = None
    to_status: str | None = None
    actor_type: str
    notes: str | None = None
    created_at: datetime
