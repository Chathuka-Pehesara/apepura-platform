"""Agent Operations API & Kill-Switch Controls (TASK-040, API-033..035, FR-044)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.audit import ActorType, AuditService, InMemoryAuditStore
from app.core.config import get_settings
from app.core.rbac import Principal, RoleCode, require_roles
from app.core.supabase_repo import load_agent_states_db, save_agent_toggle_db


class AgentExecutionSummary(BaseModel):
    """Summary of a LangGraph run (DB-021, API-033)."""

    id: uuid.UUID
    agent_id: str
    incident_id: uuid.UUID | None = None
    langsmith_trace_id: str | None = None
    status: str
    token_input: int = 0
    token_output: int = 0
    latency_ms: int = 0
    created_at: datetime


class AgentTogglePayload(BaseModel):
    """Request body for API-035 (PATCH /api/v1/agents/{agent_id}/toggle)."""

    enabled: bool


class AgentToggleResponse(BaseModel):
    """Response body for API-035."""

    agent_id: str
    enabled: bool


class AgentSummary(BaseModel):
    """Live agent metadata and kill-switch state (GET /api/v1/agents)."""

    id: str
    name: str
    description: str
    enabled: bool


_AGENT_METADATA: dict[str, tuple[str, str]] = {
    "AG-001": ("Intake & Triage", "Classifies incoming reports in Sinhala, Tamil, and English."),
    "AG-002": ("Damage Analysis", "Reviews attached photos and estimates urgency level."),
    "AG-003": ("Duplicate Finder", "Groups nearby reports describing the same hazard."),
    "AG-004": ("Authority Routing", "Suggests the likely responsible Sri Lankan road authority."),
    "AG-005": ("Report Drafter", "Prepares structured dossiers for moderator approval."),
    "AG-006": ("Repair Checker", "Compares before/after photos to assist closure review."),
    "AG-007": ("Pattern Insights", "Finds recurring corridor drainage and flooding risks."),
}


@dataclass
class AgentOpsService:
    """Manages agent execution visibility, retriggers, and kill-switches (BR-007)."""

    audit: AuditService
    _executions: list[AgentExecutionSummary] = field(default_factory=list)
    _enabled_map: dict[str, bool] = field(
        default_factory=lambda: {f"AG-00{i}": True for i in range(1, 8)}
    )

    def list_agents(self) -> list[AgentSummary]:
        return [
            AgentSummary(
                id=agent_id,
                name=_AGENT_METADATA.get(agent_id, (agent_id, ""))[0],
                description=_AGENT_METADATA.get(agent_id, (agent_id, ""))[1],
                enabled=enabled,
            )
            for agent_id, enabled in sorted(self._enabled_map.items())
        ]

    def list_executions(self) -> list[AgentExecutionSummary]:
        return list(self._executions)

    def is_enabled(self, agent_id: str) -> bool:
        return self._enabled_map.get(agent_id, False)

    def toggle_agent(self, *, agent_id: str, enabled: bool, actor_id: str) -> AgentToggleResponse:
        if agent_id not in self._enabled_map:
            raise LookupError(f"Unknown agent_id: {agent_id}")
        self._enabled_map[agent_id] = enabled
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.HUMAN,
            action="AGENT_TOGGLED",
            entity_type="agents",
            entity_id=uuid.uuid5(uuid.NAMESPACE_DNS, agent_id),
            diff={"agent_id": agent_id, "enabled": enabled},
        )
        return AgentToggleResponse(agent_id=agent_id, enabled=enabled)

    def retrigger_incident(self, *, incident_id: uuid.UUID, actor_id: str) -> dict[str, str]:
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.HUMAN,
            action="AGENT_RETRIGGERED",
            entity_type="incidents",
            entity_id=incident_id,
            diff={"incident_id": str(incident_id)},
        )
        return {"status": "queued", "incident_id": str(incident_id)}


router = APIRouter(prefix="/agents", tags=["Agent Ops"])
_default_ops = AgentOpsService(audit=AuditService(store=InMemoryAuditStore()))
_SUPER_ADMIN_GUARD = require_roles(RoleCode.SUPER_ADMIN)
_ADMIN_GUARD = require_roles(RoleCode.SUPPORT_ADMIN, RoleCode.SUPER_ADMIN)


def get_agent_ops_service() -> AgentOpsService:
    """Dependency providing AgentOpsService."""
    return _default_ops


@router.get(
    "",
    response_model=list[AgentSummary],
    summary="List Registered Assistants and Status",
)
async def list_agents(
    principal: Principal = Depends(_ADMIN_GUARD),  # noqa: B008
    service: AgentOpsService = Depends(get_agent_ops_service),  # noqa: B008
) -> list[AgentSummary]:
    _ = principal
    if get_settings().environment != "test":
        persisted = await load_agent_states_db()
        for agent_id, enabled in persisted.items():
            if agent_id in service._enabled_map:
                service._enabled_map[agent_id] = enabled
    return service.list_agents()


@router.get(
    "/executions",
    response_model=list[AgentExecutionSummary],
    summary="List Agent Executions (API-033)",
)
async def list_agent_executions(
    principal: Principal = Depends(_SUPER_ADMIN_GUARD),  # noqa: B008
    service: AgentOpsService = Depends(get_agent_ops_service),  # noqa: B008
) -> list[AgentExecutionSummary]:
    _ = principal
    return service.list_executions()


@router.post(
    "/incidents/{incident_id}/retrigger",
    summary="Retrigger AI Triage (API-034)",
)
async def retrigger_incident(
    incident_id: uuid.UUID,
    principal: Principal = Depends(_ADMIN_GUARD),  # noqa: B008
    service: AgentOpsService = Depends(get_agent_ops_service),  # noqa: B008
) -> dict[str, str]:
    return service.retrigger_incident(incident_id=incident_id, actor_id=str(principal.user_id))


@router.patch(
    "/{agent_id}/toggle",
    response_model=AgentToggleResponse,
    summary="Toggle Agent Kill-Switch (API-035)",
)
async def toggle_agent(
    agent_id: str,
    payload: AgentTogglePayload,
    principal: Principal = Depends(_SUPER_ADMIN_GUARD),  # noqa: B008
    service: AgentOpsService = Depends(get_agent_ops_service),  # noqa: B008
) -> AgentToggleResponse:
    try:
        res = service.toggle_agent(
            agent_id=agent_id,
            enabled=payload.enabled,
            actor_id=str(principal.user_id),
        )
        if get_settings().environment != "test":
            await save_agent_toggle_db(
                agent_id=agent_id,
                enabled=payload.enabled,
                actor_id=str(principal.user_id),
            )
        return res
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
