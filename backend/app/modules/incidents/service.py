"""Public Incident Read Service (TASK-019, API-012..015, SEC-004)."""

from __future__ import annotations

import math
import uuid
from dataclasses import dataclass, field
from typing import Protocol

from app.modules.incidents.schemas import (
    IncidentDetailResponse,
    IncidentTimelineEvent,
    NearbyIncidentItem,
    PublicIncidentPin,
)


class IncidentNotFoundError(LookupError):
    """Raised when an incident_id does not exist."""


class IncidentReadRepository(Protocol):
    """Read-only repository interface for public incident queries."""

    def list_by_bbox(
        self,
        *,
        min_lat: float | None,
        min_lng: float | None,
        max_lat: float | None,
        max_lng: float | None,
        status: str | None,
        category_code: str | None,
        limit: int,
    ) -> list[PublicIncidentPin]:
        """Return anonymized incidents matching bbox and filters."""
        ...

    def find_nearby(self, *, lat: float, lng: float, radius_m: int) -> list[NearbyIncidentItem]:
        """Return open incidents within radius_m sorted by distance."""
        ...

    def get_detail(self, incident_id: uuid.UUID) -> IncidentDetailResponse | None:
        """Return anonymized incident detail."""
        ...

    def get_timeline(self, incident_id: uuid.UUID) -> list[IncidentTimelineEvent]:
        """Return chronological timeline events for an incident."""
        ...


def _haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    r = 6_371_000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lng2 - lng1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


@dataclass
class InMemoryIncidentReadRepository:
    """In-memory store for public incident read queries without PostgreSQL."""

    _incidents: dict[uuid.UUID, IncidentDetailResponse] = field(default_factory=dict)
    _timelines: dict[uuid.UUID, list[IncidentTimelineEvent]] = field(default_factory=dict)

    def seed_incident(
        self,
        incident: IncidentDetailResponse,
        timeline: list[IncidentTimelineEvent] | None = None,
    ) -> None:
        self._incidents[incident.id] = incident
        self._timelines[incident.id] = timeline or []

    def list_by_bbox(
        self,
        *,
        min_lat: float | None,
        min_lng: float | None,
        max_lat: float | None,
        max_lng: float | None,
        status: str | None,
        category_code: str | None,
        limit: int,
    ) -> list[PublicIncidentPin]:
        results: list[PublicIncidentPin] = []
        for inc in self._incidents.values():
            if status and inc.status != status:
                continue
            if category_code and inc.category_code != category_code:
                continue
            if min_lat is not None and inc.lat < min_lat:
                continue
            if max_lat is not None and inc.lat > max_lat:
                continue
            if min_lng is not None and inc.lng < min_lng:
                continue
            if max_lng is not None and inc.lng > max_lng:
                continue
            results.append(PublicIncidentPin(**inc.model_dump()))
            if len(results) >= limit:
                break
        return results

    def find_nearby(self, *, lat: float, lng: float, radius_m: int) -> list[NearbyIncidentItem]:
        hits: list[NearbyIncidentItem] = []
        for inc in self._incidents.values():
            if inc.status in ("DUPLICATE", "REJECTED", "RESOLVED"):
                continue
            dist = _haversine_m(lat, lng, inc.lat, inc.lng)
            if dist <= radius_m:
                hits.append(NearbyIncidentItem(**inc.model_dump(), distance_m=dist))
        return sorted(hits, key=lambda x: x.distance_m)

    def get_detail(self, incident_id: uuid.UUID) -> IncidentDetailResponse | None:
        return self._incidents.get(incident_id)

    def get_timeline(self, incident_id: uuid.UUID) -> list[IncidentTimelineEvent]:
        return list(self._timelines.get(incident_id, []))


class IncidentReadService:
    """Service for public incident map, nearby duplicate check, detail, and timeline."""

    def __init__(self, repo: IncidentReadRepository) -> None:
        self._repo = repo

    def list_incidents(
        self,
        *,
        min_lat: float | None = None,
        min_lng: float | None = None,
        max_lat: float | None = None,
        max_lng: float | None = None,
        status: str | None = None,
        category_code: str | None = None,
        limit: int = 50,
    ) -> list[PublicIncidentPin]:
        return self._repo.list_by_bbox(
            min_lat=min_lat,
            min_lng=min_lng,
            max_lat=max_lat,
            max_lng=max_lng,
            status=status,
            category_code=category_code,
            limit=limit,
        )

    def find_nearby(
        self, *, lat: float, lng: float, radius_m: int = 100
    ) -> list[NearbyIncidentItem]:
        return self._repo.find_nearby(lat=lat, lng=lng, radius_m=radius_m)

    def get_detail(self, incident_id: uuid.UUID) -> IncidentDetailResponse:
        inc = self._repo.get_detail(incident_id)
        if inc is None:
            raise IncidentNotFoundError(f"Incident {incident_id} not found")
        return inc

    def get_timeline(self, incident_id: uuid.UUID) -> list[IncidentTimelineEvent]:
        if self._repo.get_detail(incident_id) is None:
            raise IncidentNotFoundError(f"Incident {incident_id} not found")
        return self._repo.get_timeline(incident_id)
