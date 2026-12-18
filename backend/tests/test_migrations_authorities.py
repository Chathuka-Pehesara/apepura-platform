"""Unit tests for 004_authorities_resolutions migration (TASK-042)."""

from pathlib import Path

import pytest
from alembic.command import downgrade, upgrade
from alembic.config import Config

from app.core.database import Base
from app.modules.authorities.models import (
    Authority,
    AuthorityAssignment,
    Communication,
    FollowupTask,
    JurisdictionMapping,
    Resolution,
    VerificationRecord,
)


def test_authority_and_resolution_metadata_registered() -> None:
    """Verify DB-013..019 models are registered on Base.metadata."""
    expected = {
        "authorities",
        "jurisdiction_mappings",
        "authority_assignments",
        "followup_tasks",
        "communications",
        "resolutions",
        "verification_records",
    }
    assert expected.issubset(set(Base.metadata.tables.keys()))
    assert Authority.__tablename__ == "authorities"
    assert JurisdictionMapping.__tablename__ == "jurisdiction_mappings"
    assert AuthorityAssignment.__tablename__ == "authority_assignments"
    assert FollowupTask.__tablename__ == "followup_tasks"
    assert Communication.__tablename__ == "communications"
    assert Resolution.__tablename__ == "resolutions"
    assert VerificationRecord.__tablename__ == "verification_records"


def test_alembic_004_offline_upgrade_and_downgrade_sql(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify 004_authorities_resolutions generates valid PostgreSQL DDL."""
    backend_dir = Path(__file__).resolve().parents[1]
    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    upgrade(cfg, "003_agents:004_authorities_resolutions", sql=True)
    upgrade_sql = capsys.readouterr().out
    assert "CREATE TABLE authorities" in upgrade_sql
    assert "CREATE TABLE verification_records" in upgrade_sql

    downgrade(cfg, "004_authorities_resolutions:003_agents", sql=True)
    downgrade_sql = capsys.readouterr().out
    assert "DROP TABLE verification_records" in downgrade_sql
    assert "DROP TABLE authorities" in downgrade_sql
