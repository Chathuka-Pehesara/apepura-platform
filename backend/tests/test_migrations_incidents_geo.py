"""Unit tests for Incident, Report, Media, and Geo models and 002_incidents_geo migration (TASK-007)."""

from pathlib import Path

import pytest
from alembic.command import downgrade, upgrade
from alembic.config import Config

from app.core.database import Base
from app.modules.geo.models import AdministrativeRegion, RoadSegment
from app.modules.incidents.models import (
    CitizenReport,
    Evidence,
    GeographicLocation,
    Incident,
    IncidentCategory,
    IncidentConfirmation,
)


def test_incidents_and_geo_metadata_contains_expected_tables() -> None:
    """Verify DB-005..012 models are registered on Base.metadata."""
    expected = {
        "citizen_reports",
        "incidents",
        "incident_categories",
        "evidence",
        "incident_confirmations",
        "geographic_locations",
        "administrative_regions",
        "road_segments",
    }
    assert expected.issubset(set(Base.metadata.tables.keys()))
    assert CitizenReport.__tablename__ == "citizen_reports"
    assert Incident.__tablename__ == "incidents"
    assert IncidentCategory.__tablename__ == "incident_categories"
    assert Evidence.__tablename__ == "evidence"
    assert IncidentConfirmation.__tablename__ == "incident_confirmations"
    assert GeographicLocation.__tablename__ == "geographic_locations"
    assert AdministrativeRegion.__tablename__ == "administrative_regions"
    assert RoadSegment.__tablename__ == "road_segments"


def test_alembic_002_incidents_geo_offline_upgrade_and_downgrade_sql(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify 002_incidents_geo generates valid PostGIS and pgvector DDL without DB."""
    backend_dir = Path(__file__).resolve().parents[1]
    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    upgrade(cfg, "001_core:002_incidents_geo", sql=True)
    upgrade_sql = capsys.readouterr().out
    assert "CREATE TABLE administrative_regions" in upgrade_sql
    assert "CREATE TABLE road_segments" in upgrade_sql
    assert "CREATE TABLE incidents" in upgrade_sql
    assert "CREATE TABLE citizen_reports" in upgrade_sql
    assert "ix_citizen_reports_embedding_hnsw" in upgrade_sql
    assert "vector_cosine_ops" in upgrade_sql

    downgrade(cfg, "002_incidents_geo:001_core", sql=True)
    downgrade_sql = capsys.readouterr().out
    assert "DROP TABLE geographic_locations" in downgrade_sql
    assert "DROP TABLE administrative_regions" in downgrade_sql
