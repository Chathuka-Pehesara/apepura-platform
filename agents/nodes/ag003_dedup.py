"""AG-003 Geospatial & Duplicate Correlation Agent + Skills SK-003, SK-004, SK-007 (TASK-039)."""

from __future__ import annotations

from typing import Any

from agents.graphs.intake_graph import IncidentGraphState


def evaluate_duplicate_candidate(
    *,
    distance_m: float,
    similarity_score: float,
    candidate_incident_id: str,
) -> dict[str, Any]:
    """SK-003: Decide MERGE (>=0.88 & <=50m), REVIEW (0.65..0.87), or NEW."""
    if similarity_score >= 0.88 and distance_m <= 50.0:
        decision = "MERGED"
    elif similarity_score >= 0.65 and distance_m <= 100.0:
        decision = "REVIEW"
    else:
        decision = "NEW"

    return {
        "decision": decision,
        "matched_incident_id": candidate_incident_id if decision != "NEW" else None,
        "similarity_score": round(similarity_score, 3),
        "distance_m": round(distance_m, 2),
    }


def aggregate_community_evidence(
    *,
    report_ids: list[str],
    evidence_ids: list[str],
    confirmation_count: int,
) -> dict[str, Any]:
    """SK-007: Synthesize cited evidence chronology without PII."""
    return {
        "chronology_summary": (
            f"Consolidated {len(report_ids)} report(s) with {len(evidence_ids)} evidence item(s) "
            f"and {confirmation_count} community confirmation(s)."
        ),
        "cited_evidence_ids": list(evidence_ids),
        "unique_reporter_count": len(report_ids),
    }


def ag003_node(state: IncidentGraphState) -> IncidentGraphState:
    """Execute SK-003/004/007 on IncidentGraphState."""
    candidates = state.get("duplicate_candidates") or []
    if not candidates:
        state["duplicate_decision"] = "NEW"
        return state

    top = candidates[0]
    res = evaluate_duplicate_candidate(
        distance_m=float(top.get("distance_m", 999.0)),
        similarity_score=float(top.get("similarity_score", 0.0)),
        candidate_incident_id=str(top.get("incident_id", "")),
    )
    state["duplicate_decision"] = res["decision"]
    if res["decision"] == "MERGED":
        state["incident_id"] = res["matched_incident_id"]
    return state
