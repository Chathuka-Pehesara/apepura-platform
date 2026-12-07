"""Unit tests for Deterministic PostGIS Reverse Geocode & Road Snap Service (TASK-010, TC-004, TC-005)."""

import uuid

import pytest

from app.modules.geo.service import (
    AdminBoundaryHit,
    GeoOutOfBoundsError,
    GeoService,
    InMemoryGeoRepository,
    PostGISQueries,
    RoadSnapHit,
)


def _sample_geo_service() -> GeoService:
    colombo_box = (6.85, 6.98, 79.80, 79.92)
    regions = [
        (colombo_box, AdminBoundaryHit(adm_level=1, pcode="LK1", name_en="Western")),
        (colombo_box, AdminBoundaryHit(adm_level=2, pcode="LK11", name_en="Colombo")),
        (colombo_box, AdminBoundaryHit(adm_level=3, pcode="LK1103", name_en="Colombo")),
        (colombo_box, AdminBoundaryHit(adm_level=4, pcode="LK110301", name_en="Fort")),
    ]
    roads = [
        (
            6.9271,
            79.8612,
            RoadSnapHit(
                road_segment_id=uuid.uuid4(),
                road_name="Galle Road",
                road_code="A002",
                osm_highway="trunk",
                road_class="A",
                snap_distance_m=0.0,
            ),
        )
    ]
    return GeoService(repo=InMemoryGeoRepository(regions=regions, roads=roads), country_code="LK")


def test_reverse_geocode_and_snap_returns_adm1_to_adm4_and_road_class() -> None:
    """Verify TC-004: land coordinates resolve ADM1-ADM4 P-codes and nearest road."""
    service = _sample_geo_service()
    result = service.reverse_geocode_and_snap(
        lat=6.92715,
        lng=79.86122,
        gps_accuracy_m=12.0,
        location_source="GPS",
    )

    assert result.adm1_pcode == "LK1"
    assert result.adm2_pcode == "LK11"
    assert result.adm3_pcode == "LK1103"
    assert result.adm4_pcode == "LK110301"
    assert result.road_name == "Galle Road"
    assert result.road_code == "A002"
    assert result.road_class == "A"
    assert result.snap_distance_m is not None and result.snap_distance_m < 15.0
    assert result.location_confidence == 1.0
    assert result.low_confidence is False


def test_ocean_and_out_of_bounds_coordinates_raise_error() -> None:
    """Verify TC-005: coordinates in the ocean or outside Sri Lanka raise GeoOutOfBoundsError."""
    service = _sample_geo_service()

    # Indian Ocean outside Sri Lanka bounds
    with pytest.raises(GeoOutOfBoundsError):
        service.reverse_geocode_and_snap(lat=4.0, lng=75.0)

    # Inside LK bounding box but no matching land polygon (ocean off Galle)
    with pytest.raises(GeoOutOfBoundsError):
        service.reverse_geocode_and_snap(lat=6.00, lng=79.60)


def test_low_accuracy_far_from_road_flags_low_confidence() -> None:
    """Verify FR-024 / SK-004 low_confidence flag when GPS > 100m and no road within 50m."""
    service = _sample_geo_service()
    result = service.reverse_geocode_and_snap(
        lat=6.88,
        lng=79.82,
        gps_accuracy_m=150.0,
        location_source="GPS",
    )
    assert result.road_segment_id is None
    assert result.low_confidence is True
    assert result.location_confidence < 0.5


def test_postgis_queries_use_parameterized_st_contains_and_st_dwithin() -> None:
    """Verify SEC-008 parameterized PostGIS query templates."""
    assert "ST_Contains" in PostGISQueries.CONTAINING_REGIONS_SQL
    assert ":lng" in PostGISQueries.CONTAINING_REGIONS_SQL
    assert "ST_DWithin" in PostGISQueries.NEAREST_ROAD_SQL
    assert ":max_dist" in PostGISQueries.NEAREST_ROAD_SQL
