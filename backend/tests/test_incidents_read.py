"""Unit tests for Public Incident Map, Nearby & Detail APIs (TASK-019, TC-006, TC-008)."""

import uuid
from datetime import UTC, datetime

import pytest

from app.modules.incidents.schemas import IncidentDetailResponse, IncidentTimelineEvent
from app.modules.incidents.service import (
    IncidentNotFoundError,
    IncidentReadService,
    InMemoryIncidentReadRepository,
)


def _seeded_service() -> tuple[IncidentReadService, uuid.UUID]:
    repo = InMemoryIncidentReadRepository()
    inc_id = uuid.uuid4()
    repo.seed_incident(
        IncidentDetailResponse(
            id=inc_id,
            reference_code="R2R-1001",
            category_code="ROAD_INFRASTRUCTURE",
            sub_category_code="ROAD_POTHOLE",
            status="REPORTED",
            severity="HIGH",
            lat=6.9271,
            lng=79.8612,
            adm3_pcode="LK1103",
            road_name="Galle Road",
            reliability_score=65,
            evidence_count=2,
            confirmation_count=3,
            created_at=datetime.now(UTC),
        ),
        timeline=[
            IncidentTimelineEvent(
                id=uuid.uuid4(),
                action="REPORT_SUBMITTED",
                to_status="REPORTED",
                actor_type="HUMAN",
                created_at=datetime.now(UTC),
            )
        ],
    )
    return IncidentReadService(repo=repo), inc_id


def test_nearby_incidents_returns_open_match_within_100m() -> None:
    """Verify TC-006: nearby query returns open incident within 100m."""
    svc, inc_id = _seeded_service()

    hits = svc.find_nearby(lat=6.9273, lng=79.8613, radius_m=100)
    assert len(hits) == 1
    assert hits[0].id == inc_id
    assert hits[0].distance_m < 100.0

    # Far away point returns empty
    assert svc.find_nearby(lat=7.2906, lng=80.6337, radius_m=100) == []


def test_public_incident_detail_contains_zero_pii_and_raises_404_when_missing() -> None:
    """Verify TC-008: public incident JSON contains zero PII fields."""
    svc, inc_id = _seeded_service()
    detail = svc.get_detail(inc_id).model_dump()

    for pii_field in ("reporter_id", "phone_e164", "email", "raw_geom"):
        assert pii_field not in detail

    assert len(svc.get_timeline(inc_id)) == 1

    with pytest.raises(IncidentNotFoundError):
        svc.get_detail(uuid.uuid4())
