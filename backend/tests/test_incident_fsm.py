"""Unit tests for Incident State Machine & Verification Gate (TASK-020, TC-010, TC-011, TC-012)."""

import uuid

import pytest

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.incidents.fsm import (
    IncidentStateMachine,
    IncidentStatus,
    InvalidTransitionError,
    ResolutionGateError,
)


def test_invalid_direct_transition_to_resolved_raises_error() -> None:
    """Verify TC-010: REPORTED -> RESOLVED is rejected."""
    fsm = IncidentStateMachine(audit=AuditService(store=InMemoryAuditStore()))
    with pytest.raises(InvalidTransitionError):
        fsm.transition(
            incident_id=uuid.uuid4(),
            current_status=IncidentStatus.REPORTED,
            target_status=IncidentStatus.RESOLVED,
            actor_id="mod-1",
        )


def test_resolved_blocked_without_post_repair_evidence_and_human_verification() -> None:
    """Verify TC-011: PENDING_VERIFICATION -> RESOLVED requires both evidence and human check."""
    audit_store = InMemoryAuditStore()
    fsm = IncidentStateMachine(audit=AuditService(store=audit_store))
    inc_id = uuid.uuid4()

    with pytest.raises(ResolutionGateError):
        fsm.transition(
            incident_id=inc_id,
            current_status=IncidentStatus.PENDING_VERIFICATION,
            target_status=IncidentStatus.RESOLVED,
            actor_id="mod-1",
            has_post_repair_evidence=False,
            has_human_verification=True,
        )

    res = fsm.transition(
        incident_id=inc_id,
        current_status=IncidentStatus.PENDING_VERIFICATION,
        target_status=IncidentStatus.RESOLVED,
        actor_id="mod-1",
        has_post_repair_evidence=True,
        has_human_verification=True,
    )
    assert res.to_status == IncidentStatus.RESOLVED
    assert len(audit_store.list_all()) == 1


def test_reopen_resolved_incident_and_merge_duplicate() -> None:
    """Verify TC-012 (reopen) and API-017 (merge)."""
    fsm = IncidentStateMachine(audit=AuditService(store=InMemoryAuditStore()))
    inc_id = uuid.uuid4()
    parent_id = uuid.uuid4()

    reopened = fsm.reopen(
        incident_id=inc_id,
        current_status=IncidentStatus.RESOLVED,
        actor_id="citizen-1",
        reason="Pothole reappeared after rain",
    )
    assert reopened.to_status == IncidentStatus.REOPENED

    merged = fsm.merge_into_parent(
        incident_id=inc_id,
        current_status=IncidentStatus.TRIAGED,
        parent_incident_id=parent_id,
        actor_id="mod-1",
    )
    assert merged.to_status == IncidentStatus.DUPLICATE
    assert merged.parent_incident_id == parent_id
