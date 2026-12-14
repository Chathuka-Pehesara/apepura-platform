"""FastAPI router for Public Incident Map, Nearby & Detail APIs (API-012..015)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query

from app.modules.incidents.schemas import (
    IncidentDetailResponse,
    IncidentTimelineEvent,
    NearbyIncidentItem,
    PublicIncidentPin,
)
from app.modules.incidents.service import (
    IncidentNotFoundError,
    IncidentReadService,
    InMemoryIncidentReadRepository,
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])
_default_read_repo = InMemoryIncidentReadRepository()


def get_incident_read_service() -> IncidentReadService:
    """Dependency providing IncidentReadService."""
    return IncidentReadService(repo=_default_read_repo)


@router.get(
    "",
    response_model=list[PublicIncidentPin],
    summary="List Public Incidents by BBox (API-012)",
)
async def list_incidents(
    min_lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    min_lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    max_lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    max_lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    status: str | None = Query(default=None),
    category_code: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[PublicIncidentPin]:
    """Return anonymized incident pins for map viewport (zero PII)."""
    return service.list_incidents(
        min_lat=min_lat,
        min_lng=min_lng,
        max_lat=max_lat,
        max_lng=max_lng,
        status=status,
        category_code=category_code,
        limit=limit,
    )


@router.get(
    "/nearby",
    response_model=list[NearbyIncidentItem],
    summary="Find Nearby Open Incidents (API-013)",
)
async def get_nearby_incidents(
    lat: float = Query(ge=-90.0, le=90.0),
    lng: float = Query(ge=-180.0, le=180.0),
    radius_m: int = Query(default=100, ge=10, le=5000),
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[NearbyIncidentItem]:
    """Return open incidents within radius_m for pre-submission duplicate check."""
    return service.find_nearby(lat=lat, lng=lng, radius_m=radius_m)


@router.get(
    "/{incident_id}",
    response_model=IncidentDetailResponse,
    summary="Get Public Incident Detail (API-014)",
)
async def get_incident_detail(
    incident_id: uuid.UUID,
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> IncidentDetailResponse:
    """Return anonymized incident detail (zero reporter PII)."""
    try:
        return service.get_detail(incident_id)
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/{incident_id}/timeline",
    response_model=list[IncidentTimelineEvent],
    summary="Get Incident Timeline (API-015)",
)
async def get_incident_timeline(
    incident_id: uuid.UUID,
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[IncidentTimelineEvent]:
    """Return chronological status/audit timeline for an incident."""
    try:
        return service.get_timeline(incident_id)
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
