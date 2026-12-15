"""Unit tests for Community Confirmations, Reliability Score & Moderation (TASK-021)."""

import uuid

import pytest

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.community.schemas import CommentPayload, ConfirmationPayload
from app.modules.community.service import (
    CommunityService,
    DuplicateConfirmationError,
    compute_reliability_score,
)


def test_single_confirmation_per_user_and_duplicate_raises_409() -> None:
    """Verify TC-007: user can confirm an incident only once."""
    svc = CommunityService(audit=AuditService(store=InMemoryAuditStore()))
    inc_id = uuid.uuid4()
    user_id = uuid.uuid4()

    res = svc.confirm_incident(
        incident_id=inc_id,
        user_id=user_id,
        payload=ConfirmationPayload(confirmation_type="STILL_PRESENT"),
    )
    assert res.reliability_score > 0

    with pytest.raises(DuplicateConfirmationError):
        svc.confirm_incident(
            incident_id=inc_id,
            user_id=user_id,
            payload=ConfirmationPayload(confirmation_type="STILL_PRESENT"),
        )


def test_reliability_score_caps_and_resists_popularity_manipulation() -> None:
    """Verify TC-026: score is bounded by objective evidence, not raw vote bursts."""
    burst = compute_reliability_score(
        unique_reporters=1000,
        validated_media_count=0,
        persisted_over_24h=False,
        human_verified=False,
    )
    assert burst == 35


def test_comment_hide_removes_from_public_list_and_audits() -> None:
    """Verify TC-038: hiding a flagged comment removes it from public list and logs audit."""
    audit_store = InMemoryAuditStore()
    svc = CommunityService(audit=AuditService(store=audit_store))
    inc_id = uuid.uuid4()

    c = svc.add_comment(
        incident_id=inc_id,
        user_id=uuid.uuid4(),
        payload=CommentPayload(body="Lane blocked near school"),
    )
    assert len(svc.list_comments(inc_id)) == 1
    assert svc.hide_comment(incident_id=inc_id, comment_id=c.id, mod_id="mod-1") is True
    assert svc.list_comments(inc_id) == []
    assert len(audit_store.list_all()) == 1
