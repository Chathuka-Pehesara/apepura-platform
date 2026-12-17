"""ORM models for DB-021 (agent_executions), DB-022 (agent_skills), DB-023 (mcp_tool_registry)."""

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Index, Integer, String, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, generate_uuid7
from app.core.models import JsonPayload


class AgentExecution(Base):
    """DB-021: LangGraph execution trace, token usage, and latency."""

    __tablename__ = "agent_executions"
    __table_args__ = (Index("ix_agent_exec_lookup", "incident_id", "agent_id", "status"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    agent_id: Mapped[str] = mapped_column(String(32), nullable=False)
    incident_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    report_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    langsmith_trace_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    status: Mapped[str] = mapped_column(String(24), default="RUNNING", nullable=False)
    token_input: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    token_output: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    latency_ms: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class AgentSkill(Base):
    """DB-022: Versioned Agent Skill registry (SK-001..012)."""

    __tablename__ = "agent_skills"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    skill_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    version: Mapped[str] = mapped_column(String(16), default="1.0.0", nullable=False)
    category_scope: Mapped[str] = mapped_column(String(64), default="ALL", nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    config_json: Mapped[dict[str, Any]] = mapped_column(JsonPayload, default=dict, nullable=False)


class McpToolRegistry(Base):
    """DB-023: MCP Server & Tool governance registry (TOOL-001..032)."""

    __tablename__ = "mcp_tool_registry"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    server_id: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    tool_id: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    tool_name: Mapped[str] = mapped_column(String(100), nullable=False)
    is_enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    rate_limit_rpm: Mapped[int] = mapped_column(Integer, default=60, nullable=False)
