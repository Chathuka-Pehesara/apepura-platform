"""Unit tests for LangGraph Intake Orchestrator AG-001 (TASK-036)."""

import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from agents.graphs.intake_graph import (  # noqa: E402
    IncidentGraphState,
    InMemoryCheckpointSaver,
    IntakeOrchestrator,
    build_initial_state,
)


def _ok_ag002(state: IncidentGraphState) -> IncidentGraphState:
    state["normalized_summary"] = "Large pothole on Galle Road"
    state["token_usage"] = {"input": 200, "output": 80}
    return state


def _new_ag003(state: IncidentGraphState) -> IncidentGraphState:
    state["duplicate_decision"] = "NEW"
    return state


def _merged_ag003(state: IncidentGraphState) -> IncidentGraphState:
    state["duplicate_decision"] = "MERGED"
    return state


def _ok_ag004(state: IncidentGraphState) -> IncidentGraphState:
    state["proposed_authority"] = {"authority_name": "RDA", "is_confirmed": False}
    return state


def test_intake_orchestrator_runs_full_pipeline_and_checkpoints() -> None:
    """Verify AG-001 runs AG-002 -> AG-003 -> AG-004 and saves 3 checkpoints."""
    cp = InMemoryCheckpointSaver()
    orch = IntakeOrchestrator(
        ag002_node=_ok_ag002,
        ag003_node=_new_ag003,
        ag004_node=_ok_ag004,
        checkpointer=cp,
    )
    init = build_initial_state(report_id="rep-1", language="en")
    final = orch.run(init)

    assert final["status"] == "COMPLETED"
    assert final["proposed_authority"] is not None
    assert len(cp.checkpoints[init["execution_id"]]) == 3


def test_intake_orchestrator_skips_ag004_when_merged_and_handles_failure() -> None:
    """Verify conditional MERGED edge skips AG-004 and exceptions fall back cleanly."""
    cp = InMemoryCheckpointSaver()
    orch_merged = IntakeOrchestrator(
        ag002_node=_ok_ag002,
        ag003_node=_merged_ag003,
        ag004_node=_ok_ag004,
        checkpointer=cp,
    )
    res = orch_merged.run(build_initial_state(report_id="rep-2"))
    assert res["status"] == "COMPLETED_MERGED"
    assert res["proposed_authority"] is None

    def _boom(state: IncidentGraphState) -> IncidentGraphState:
        raise RuntimeError("LLM timeout")

    orch_fail = IntakeOrchestrator(
        ag002_node=_boom,
        ag003_node=_new_ag003,
        ag004_node=_ok_ag004,
    )
    failed = orch_fail.run(build_initial_state(report_id="rep-3"))
    assert failed["status"] == "AI_TRIAGE_FAILED"
    assert "LLM timeout" in failed["errors"][0]
