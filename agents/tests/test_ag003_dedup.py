"""Unit tests for AG-003 & SK-003/007 (TASK-039, TC-015, TC-016)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from agents.graphs.intake_graph import build_initial_state  # noqa: E402
from agents.nodes.ag003_dedup import ag003_node, aggregate_community_evidence  # noqa: E402


def test_ag003_merges_high_confidence_and_queues_borderline() -> None:
    """Verify TC-015 (MERGE >=0.88 & <=50m) and TC-016 (REVIEW 0.65..0.87)."""
    s_merge = build_initial_state(report_id="r1")
    s_merge["duplicate_candidates"] = [
        {"incident_id": "inc-100", "distance_m": 18.0, "similarity_score": 0.92}
    ]
    out_merge = ag003_node(s_merge)
    assert out_merge["duplicate_decision"] == "MERGED"
    assert out_merge["incident_id"] == "inc-100"

    s_review = build_initial_state(report_id="r2")
    s_review["duplicate_candidates"] = [
        {"incident_id": "inc-200", "distance_m": 40.0, "similarity_score": 0.76}
    ]
    out_review = ag003_node(s_review)
    assert out_review["duplicate_decision"] == "REVIEW"
    assert out_review["incident_id"] is None

    agg = aggregate_community_evidence(
        report_ids=["r1", "r2"], evidence_ids=["e1"], confirmation_count=3
    )
    assert agg["unique_reporter_count"] == 2
