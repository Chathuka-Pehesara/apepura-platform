"""Unit tests for Agent Operations API & Kill-Switch (TASK-040, TC-037)."""

import uuid

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.admin.agents import AgentOpsService


def test_agent_kill_switch_toggles_and_audits() -> None:
    """Verify TC-037: disabling AG-002 updates state and logs audit event."""
    audit_store = InMemoryAuditStore()
    svc = AgentOpsService(audit=AuditService(store=audit_store))

    assert svc.is_enabled("AG-002") is True
    res = svc.toggle_agent(agent_id="AG-002", enabled=False, actor_id="super-1")
    assert res.enabled is False
    assert svc.is_enabled("AG-002") is False

    retrig = svc.retrigger_incident(incident_id=uuid.uuid4(), actor_id="super-1")
    assert retrig["status"] == "queued"
    assert len(audit_store.list_all()) == 2
