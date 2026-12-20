"""AG-006 & SK-010: Repair Evidence Verification Agent (TASK-051, BR-006, BR-012)."""

from __future__ import annotations

from typing import Any

from agents.graphs.intake_graph import IncidentGraphState


def evaluate_repair_evidence(
    *,
    has_before_photo: bool,
    has_after_photo: bool,
    visual_repair_score: float,
    community_resolved_confirmations: int,
    community_disputed_count: int = 0,
) -> dict[str, Any]:
    """SK-010: Produce an advisory closure recommendation; never auto-close."""
    clamped = max(0.0, min(1.0, visual_repair_score))

    if not has_before_photo or not has_after_photo:
        recommendation = "INSUFFICIENT_EVIDENCE"
        rationale = "Both pre-repair and post-repair photos are required for verification."
    elif community_disputed_count > 0:
        recommendation = "NEEDS_REINSPECTION"
        rationale = f"{community_disputed_count} community dispute(s) reported after repair claim."
    elif clamped >= 0.80 and community_resolved_confirmations >= 1:
        recommendation = "RECOMMEND_CLOSURE"
        rationale = (
            "Visual evidence and community confirmation indicate the issue appears repaired."
        )
    else:
        recommendation = "REQUEST_COMMUNITY_CONFIRMATION"
        rationale = "Awaiting additional community verification before moderator closure."

    return {
        "recommendation": recommendation,
        "visual_repair_score": round(clamped, 3),
        "community_resolved_confirmations": community_resolved_confirmations,
        "community_disputed_count": community_disputed_count,
        "auto_closed": False,  # BR-012: Never auto-close without human moderator confirmation
        "requires_moderator_decision": True,
        "rationale": rationale,
    }


def ag006_node(state: IncidentGraphState) -> dict[str, Any]:
    """AG-006 LangGraph node: evaluate repair evidence as advisory only."""
    raw: dict[str, Any] = dict(state)
    evidence = evaluate_repair_evidence(
        has_before_photo=bool(raw.get("has_before_photo", False)),
        has_after_photo=bool(raw.get("has_after_photo", False)),
        visual_repair_score=float(raw.get("visual_repair_score", 0.0)),
        community_resolved_confirmations=int(raw.get("community_resolved_confirmations", 0)),
        community_disputed_count=int(raw.get("community_disputed_count", 0)),
    )
    return {"repair_verification_advisory": evidence}
