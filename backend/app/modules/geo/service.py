"""Deterministic PostGIS Reverse Geocode & Road Snapping Service (TASK-010, FR-022..024)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any, Protocol

from pydantic import BaseModel

# Configurable country bounding boxes (min_lat, max_lat, min_lng, max_lng)
COUNTRY_BOUNDS: dict[str, tuple[float, float, float, float]] = {
    "LK": (5.85, 9.90, 79.50, 81.95),
}


class GeoOutOfBoundsError(ValueError):
    """Raised when coordinates fall outside WGS84 or supported country bounds (TC-005)."""


class AdminBoundaryHit(BaseModel):
    """Matched administrative polygon from DB-011."""

    adm_level: int
    pcode: str
    name_en: str
    name_si: str | None = None
    name_ta: str | None = None


class RoadSnapHit(BaseModel):
    """Nearest snapped road segment from DB-012."""

    road_segment_id: uuid.UUID
    road_name: str | None = None
    road_code: str | None = None
    osm_highway: str
    road_class: str
    snap_distance_m: float


class GeoResolutionResult(BaseModel):
    """Combined deterministic geospatial context for a report/incident."""

    country_code: str
    adm1_pcode: str | None = None
    adm2_pcode: str | None = None
    adm3_pcode: str | None = None
    adm4_pcode: str | None = None
    adm_names_en: dict[str, str] = {}
    road_segment_id: uuid.UUID | None = None
    road_name: str | None = None
    road_code: str | None = None
    osm_highway: str | None = None
    road_class: str = "UNKNOWN"
    snap_distance_m: float | None = None
    location_confidence: float
    low_confidence: bool


class GeoRepository(Protocol):
    """Repository protocol for deterministic PostGIS spatial queries (SEC-008)."""

    def find_containing_regions(self, lat: float, lng: float) -> list[AdminBoundaryHit]:
        """Return ADM0..ADM4 polygons containing (lng, lat)."""
        ...

    def find_nearest_road(
        self, lat: float, lng: float, max_distance_m: float = 50.0
    ) -> RoadSnapHit | None:
        """Return the closest road segment within max_distance_m."""
        ...


@dataclass(frozen=True)
class PostGISQueries:
    """Parameterized PostGIS SQL templates using ST_Contains and ST_DWithin (SEC-008)."""

    CONTAINING_REGIONS_SQL: str = (
        "SELECT adm_level, pcode, name_en, name_si, name_ta "
        "FROM administrative_regions "
        "WHERE ST_Contains(geom::geometry, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)) "
        "ORDER BY adm_level ASC"
    )

    NEAREST_ROAD_SQL: str = (
        "SELECT id AS road_segment_id, road_name, road_code, osm_highway, "
        "COALESCE(verified_road_class, inferred_road_class) AS road_class, "
        "ST_Distance(geom, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography) AS snap_distance_m "
        "FROM road_segments "
        "WHERE ST_DWithin(geom, ST_SetSRID(ST_MakePoint(:lng, :lat), 4326)::geography, :max_dist) "
        "ORDER BY snap_distance_m ASC LIMIT 1"
    )


class InMemoryGeoRepository:
    """In-memory geo repository for fast unit testing without Docker/PostgreSQL."""

    def __init__(
        self,
        regions: list[tuple[tuple[float, float, float, float], AdminBoundaryHit]] | None = None,
        roads: list[tuple[float, float, RoadSnapHit]] | None = None,
    ) -> None:
        self._regions = regions or []
        self._roads = roads or []

    def find_containing_regions(self, lat: float, lng: float) -> list[AdminBoundaryHit]:
        hits: list[AdminBoundaryHit] = []
        for (min_lat, max_lat, min_lng, max_lng), region in self._regions:
            if min_lat <= lat <= max_lat and min_lng <= lng <= max_lng:
                hits.append(region)
        return sorted(hits, key=lambda r: r.adm_level)

    def find_nearest_road(
        self, lat: float, lng: float, max_distance_m: float = 50.0
    ) -> RoadSnapHit | None:
        best: RoadSnapHit | None = None
        for r_lat, r_lng, road in self._roads:
            # Approximate meter distance for unit test fixtures
            approx_m = (((lat - r_lat) * 111_320) ** 2 + ((lng - r_lng) * 110_540) ** 2) ** 0.5
            if approx_m <= max_distance_m and (
                best is None or approx_m < best.snap_distance_m
            ):
                best = road.model_copy(update={"snap_distance_m": round(approx_m, 2)})
        return best


def validate_coordinates(lat: float, lng: float, country_code: str = "LK") -> None:
    """Validate WGS84 range and country bounding box (TC-005)."""
    if not (-90.0 <= lat <= 90.0 and -180.0 <= lng <= 180.0):
        raise GeoOutOfBoundsError(f"Invalid WGS84 coordinates: ({lat}, {lng})")
    bounds = COUNTRY_BOUNDS.get(country_code.upper())
    if bounds:
        min_lat, max_lat, min_lng, max_lng = bounds
        if not (min_lat <= lat <= max_lat and min_lng <= lng <= max_lng):
            raise GeoOutOfBoundsError(
                f"Coordinates ({lat}, {lng}) are outside supported bounds for {country_code}"
            )


def compute_location_confidence(
    *,
    gps_accuracy_m: float | None,
    location_source: str,
    snap_distance_m: float | None,
) -> tuple[float, bool]:
    """Compute location confidence [0.0, 1.0] and low_confidence flag (FR-024, SK-004)."""
    score = 1.0
    if gps_accuracy_m is not None:
        if gps_accuracy_m > 100.0:
            score -= 0.35
        elif gps_accuracy_m > 30.0:
            score -= 0.15
    if location_source.upper() == "MANUAL_PIN":
        score -= 0.05
    if snap_distance_m is None:
        score -= 0.25
    elif snap_distance_m > 30.0:
        score -= 0.10

    clamped = round(max(0.0, min(1.0, score)), 2)
    low_confidence = bool(
        (gps_accuracy_m is not None and gps_accuracy_m > 100.0)
        and (snap_distance_m is None or snap_distance_m > 50.0)
    )
    return clamped, low_confidence


class GeoService:
    """Deterministic geospatial service (always available even if AI is off)."""

    def __init__(self, repo: GeoRepository, country_code: str = "LK") -> None:
        self._repo = repo
        self._country_code = country_code

    def reverse_geocode_and_snap(
        self,
        *,
        lat: float,
        lng: float,
        gps_accuracy_m: float | None = None,
        location_source: str = "GPS",
        max_road_snap_m: float = 50.0,
    ) -> GeoResolutionResult:
        """Resolve ADM1-ADM4 boundaries and snap to nearest road segment."""
        validate_coordinates(lat, lng, self._country_code)

        regions = self._repo.find_containing_regions(lat, lng)
        if not regions:
            raise GeoOutOfBoundsError(
                f"No administrative boundary found for ({lat}, {lng}) in {self._country_code}"
            )

        adm_map: dict[int, AdminBoundaryHit] = {r.adm_level: r for r in regions}
        names_en: dict[str, str] = {
            f"adm{lvl}": hit.name_en for lvl, hit in adm_map.items()
        }

        road = self._repo.find_nearest_road(lat, lng, max_distance_m=max_road_snap_m)
        snap_dist = road.snap_distance_m if road else None
        confidence, low_conf = compute_location_confidence(
            gps_accuracy_m=gps_accuracy_m,
            location_source=location_source,
            snap_distance_m=snap_dist,
        )

        return GeoResolutionResult(
            country_code=self._country_code,
            adm1_pcode=adm_map[1].pcode if 1 in adm_map else None,
            adm2_pcode=adm_map[2].pcode if 2 in adm_map else None,
            adm3_pcode=adm_map[3].pcode if 3 in adm_map else None,
            adm4_pcode=adm_map[4].pcode if 4 in adm_map else None,
            adm_names_en=names_en,
            road_segment_id=road.road_segment_id if road else None,
            road_name=road.road_name if road else None,
            road_code=road.road_code if road else None,
            osm_highway=road.osm_highway if road else None,
            road_class=road.road_class if road else "UNKNOWN",
            snap_distance_m=snap_dist,
            location_confidence=confidence,
            low_confidence=low_conf,
        )
