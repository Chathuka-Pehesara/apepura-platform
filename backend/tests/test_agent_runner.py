"""Tests for live triage runner respecting Admin kill-switches."""

from __future__ import annotations

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.admin.agent_runner import run_live_triage
from app.modules.admin.agents import AgentOpsService


def test_live_triage_classifies_and_respects_kill_switches() -> None:
    ops = AgentOpsService(audit=AuditService(store=InMemoryAuditStore()))

    full = run_live_triage(
        raw_text="Deep pothole on main road, vehicles cannot go safely",
        road_class="A",
        ops_service=ops,
    )
    assert full["is_ai_triaged"] is True
    assert full["sub_category_code"] == "ROAD_POTHOLE"
    assert full["severity"] in {"HIGH", "CRITICAL"}
    assert full["proposed_authority"]["authority_type"] == "RDA"
    assert full["proposed_authority"]["is_confirmed"] is False

    # Disable both agents via kill-switch
    ops.toggle_agent(agent_id="AG-002", enabled=False, actor_id="admin-1")
    ops.toggle_agent(agent_id="AG-004", enabled=False, actor_id="admin-1")

    disabled = run_live_triage(
        raw_text="Deep pothole on main road",
        road_class="A",
        ops_service=ops,
    )
    assert disabled["is_ai_triaged"] is False
    assert disabled["sub_category_code"] is None
    assert disabled["proposed_authority"] is None
