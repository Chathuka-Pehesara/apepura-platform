"""TC-018 & TC-019: Tests for AG-005, SK-008 & HITL Dossier Approval."""

from __future__ import annotations

import uuid

import pytest
from agents.nodes.ag005_dossier import generate_dossier_payload

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.authorities.hitl import DossierCreateRequest, HitlDossierService


def test_tc018_sk008_dossier_requires_human_approval() -> None:
    dossier = generate_dossier_payload(
        incident_id="inc-001",
        reference_code="AP-2026-0001",
        proposed_authority={"authority_name": "RDA", "authority_type": "RDA"},
        summary_text="Large pothole on A1 highway",
        severity="HIGH",
        evidence_count=3,
        confirmation_count=5,
    )
    assert dossier["status"] == "DRAFT_PENDING_APPROVAL"
    assert dossier["requires_human_approval"] is True
    assert dossier["authority_is_confirmed"] is False


def test_tc019_hitl_approve_and_reject_lifecycle() -> None:
    svc = HitlDossierService(audit=AuditService(store=InMemoryAuditStore()))
    draft = svc.create_draft(
        DossierCreateRequest(
            incident_id=uuid.uuid4(),
            reference_code="AP-2026-0002",
            recipient_authority="PRDA (Western)",
            subject="Flooded drain on C-class road",
            body_markdown="# Report",
        ),
        actor_id="AG-005",
    )
    assert len(svc.list_pending()) == 1

    approved = svc.approve(draft.id, actor_id="mod-001")
    assert approved.status == "APPROVED_READY_TO_SEND"
    assert approved.approved_by == "mod-001"
    assert len(svc.list_pending()) == 0

    with pytest.raises(ValueError, match="already APPROVED_READY_TO_SEND"):
        svc.reject(draft.id, actor_id="mod-002", reason="Too late")
