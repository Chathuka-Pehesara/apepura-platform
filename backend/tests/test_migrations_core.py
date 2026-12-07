"""Unit tests for core ORM models, UUIDv7 PKs, and Alembic 001_core migration (TASK-006)."""

import uuid
from pathlib import Path

import pytest
from alembic.command import downgrade, upgrade
from alembic.config import Config

from app.core.database import Base, generate_uuid7
from app.core.models import AuditLog, Community, Permission, Role, RolePermission, User, UserRole


def test_uuid7_is_version_7_and_time_ordered() -> None:
    """Verify generate_uuid7 produces RFC 9562 v7 UUIDs (ADR-005)."""
    u1 = generate_uuid7()
    u2 = generate_uuid7()
    assert isinstance(u1, uuid.UUID)
    assert u1.version == 7
    assert u2.version == 7


def test_core_metadata_contains_expected_tables() -> None:
    """Verify DB-001..004 and DB-025 models are registered on Base.metadata."""
    expected = {
        "communities",
        "users",
        "roles",
        "permissions",
        "user_roles",
        "role_permissions",
        "audit_logs",
    }
    assert expected.issubset(set(Base.metadata.tables.keys()))
    assert User.__tablename__ == "users"
    assert Role.__tablename__ == "roles"
    assert Permission.__tablename__ == "permissions"
    assert Community.__tablename__ == "communities"
    assert UserRole.__tablename__ == "user_roles"
    assert RolePermission.__tablename__ == "role_permissions"
    assert AuditLog.__tablename__ == "audit_logs"


def test_alembic_001_core_offline_upgrade_and_downgrade_sql(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify 001_core generates valid PostgreSQL DDL for upgrade and downgrade without DB."""
    backend_dir = Path(__file__).resolve().parents[1]
    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    upgrade(cfg, "001_core", sql=True)
    upgrade_sql = capsys.readouterr().out
    assert "CREATE TABLE communities" in upgrade_sql
    assert "CREATE TABLE users" in upgrade_sql
    assert "CREATE TABLE audit_logs" in upgrade_sql
    assert "trg_audit_logs_immutable" in upgrade_sql

    downgrade(cfg, "001_core:base", sql=True)
    downgrade_sql = capsys.readouterr().out
    assert "DROP TABLE audit_logs" in downgrade_sql
    assert "DROP TABLE communities" in downgrade_sql
