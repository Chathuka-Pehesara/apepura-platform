"""TC-011 & TC-020: Tests for AG-006 & SK-010 Repair Evidence Verification."""

from __future__ import annotations

from agents.nodes.ag006_verify import evaluate_repair_evidence


def test_tc011_tc020_never_auto_closes_and_handles_disputes() -> None:
    insufficient = evaluate_repair_evidence(
        has_before_photo=True,
        has_after_photo=False,
        visual_repair_score=0.95,
        community_resolved_confirmations=2,
    )
    assert insufficient["recommendation"] == "INSUFFICIENT_EVIDENCE"
    assert insufficient["auto_closed"] is False

    disputed = evaluate_repair_evidence(
        has_before_photo=True,
        has_after_photo=True,
        visual_repair_score=0.90,
        community_resolved_confirmations=2,
        community_disputed_count=1,
    )
    assert disputed["recommendation"] == "NEEDS_REINSPECTION"
    assert disputed["auto_closed"] is False

    ready = evaluate_repair_evidence(
        has_before_photo=True,
        has_after_photo=True,
        visual_repair_score=0.88,
        community_resolved_confirmations=2,
    )
    assert ready["recommendation"] == "RECOMMEND_CLOSURE"
    assert ready["auto_closed"] is False
    assert ready["requires_moderator_decision"] is True
