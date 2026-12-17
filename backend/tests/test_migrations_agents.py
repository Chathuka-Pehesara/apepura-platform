"""Unit tests for Agent Execution, Skill & MCP Registry 003_agents migration (TASK-035)."""

from pathlib import Path

import pytest
from alembic.command import downgrade, upgrade
from alembic.config import Config

from app.core.database import Base
from app.modules.admin.agent_models import AgentExecution, AgentSkill, McpToolRegistry


def test_agent_registry_metadata_registered() -> None:
    """Verify DB-021..023 models are registered on Base.metadata."""
    assert {"agent_executions", "agent_skills", "mcp_tool_registry"}.issubset(
        set(Base.metadata.tables.keys())
    )
    assert AgentExecution.__tablename__ == "agent_executions"
    assert AgentSkill.__tablename__ == "agent_skills"
    assert McpToolRegistry.__tablename__ == "mcp_tool_registry"


def test_alembic_003_agents_offline_upgrade_and_downgrade_sql(
    capsys: pytest.CaptureFixture[str],
) -> None:
    """Verify 003_agents generates valid PostgreSQL DDL without DB."""
    backend_dir = Path(__file__).resolve().parents[1]
    cfg = Config(str(backend_dir / "alembic.ini"))
    cfg.set_main_option("script_location", str(backend_dir / "alembic"))

    upgrade(cfg, "002_incidents_geo:003_agents", sql=True)
    upgrade_sql = capsys.readouterr().out
    assert "CREATE TABLE agent_executions" in upgrade_sql
    assert "CREATE TABLE agent_skills" in upgrade_sql
    assert "CREATE TABLE mcp_tool_registry" in upgrade_sql
    assert "CREATE TABLE langgraph_checkpoints" in upgrade_sql

    downgrade(cfg, "003_agents:002_incidents_geo", sql=True)
    downgrade_sql = capsys.readouterr().out
    assert "DROP TABLE langgraph_checkpoints" in downgrade_sql
    assert "DROP TABLE agent_executions" in downgrade_sql
