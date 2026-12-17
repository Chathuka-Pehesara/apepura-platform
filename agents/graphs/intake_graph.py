"""LangGraph Intake & Triage Orchestrator AG-001 (TASK-036, LANGGRAPH_ARCHITECTURE.md)."""

from __future__ import annotations

import uuid
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any, Literal, TypedDict


class IncidentGraphState(TypedDict):
    """Shared state persisted across LangGraph nodes and checkpoints."""

    execution_id: str
    correlation_id: str
    report_id: str
    incident_id: str | None
    category_code: str
    language: Literal["si", "ta", "en"]
    media_count: int
    normalized_summary: str | None
    vision_findings: list[dict[str, Any]]
    geo_context: dict[str, Any] | None
    duplicate_candidates: list[dict[str, Any]]
    duplicate_decision: str | None
    severity_assessment: dict[str, Any] | None
    proposed_authority: dict[str, Any] | None
    token_usage: dict[str, int]
    errors: list[str]
    status: str


@dataclass
class InMemoryCheckpointSaver:
    """Checkpointer mirroring AsyncPostgresSaver for unit tests."""

    checkpoints: dict[str, list[dict[str, Any]]] = field(default_factory=dict)

    def save(self, thread_id: str, node_name: str, state: IncidentGraphState) -> None:
        self.checkpoints.setdefault(thread_id, []).append(
            {"node": node_name, "status": state["status"], "state": dict(state)}
        )


NodeFn = Callable[[IncidentGraphState], IncidentGraphState]


class IntakeOrchestrator:
    """Supervisor graph (AG-001) orchestrating AG-002 -> AG-003 -> AG-004."""

    def __init__(
        self,
        *,
        ag002_node: NodeFn,
        ag003_node: NodeFn,
        ag004_node: NodeFn,
        checkpointer: InMemoryCheckpointSaver | None = None,
        max_tokens: int = 12_000,
    ) -> None:
        self._ag002 = ag002_node
        self._ag003 = ag003_node
        self._ag004 = ag004_node
        self._cp = checkpointer or InMemoryCheckpointSaver()
        self._max_tokens = max_tokens

    def run(self, initial_state: IncidentGraphState) -> IncidentGraphState:
        """Execute AG-001 supervisor graph with checkpointing, token cap, and fallback."""
        state: IncidentGraphState = dict(initial_state)  # type: ignore[assignment]
        thread_id = state["execution_id"]

        try:
            state = self._ag002(state)
            self._cp.save(thread_id, "ag002_multimodal", state)

            total_tokens = state["token_usage"].get("input", 0) + state["token_usage"].get(
                "output", 0
            )
            if total_tokens > self._max_tokens:
                state["errors"].append("Token budget exceeded (NFR-012)")
                state["status"] = "AI_TRIAGE_FAILED"
                self._cp.save(thread_id, "budget_stop", state)
                return state

            state = self._ag003(state)
            self._cp.save(thread_id, "ag003_dedup", state)

            # Conditional edge: skip AG-004 if report merged into existing incident
            if state.get("duplicate_decision") == "MERGED":
                state["status"] = "COMPLETED_MERGED"
                self._cp.save(thread_id, "end_merged", state)
                return state

            state = self._ag004(state)
            state["status"] = "COMPLETED"
            self._cp.save(thread_id, "ag004_authority", state)
            return state
        except Exception as exc:  # noqa: BLE001
            state["errors"].append(str(exc))
            state["status"] = "AI_TRIAGE_FAILED"
            self._cp.save(thread_id, "fallback_manual_triage", state)
            return state


def build_initial_state(
    *,
    report_id: str,
    correlation_id: str | None = None,
    category_code: str = "ROAD_INFRASTRUCTURE",
    language: Literal["si", "ta", "en"] = "en",
    media_count: int = 0,
) -> IncidentGraphState:
    """Create a fresh IncidentGraphState for a submitted report."""
    return IncidentGraphState(
        execution_id=str(uuid.uuid4()),
        correlation_id=correlation_id or str(uuid.uuid4()),
        report_id=report_id,
        incident_id=None,
        category_code=category_code,
        language=language,
        media_count=media_count,
        normalized_summary=None,
        vision_findings=[],
        geo_context=None,
        duplicate_candidates=[],
        duplicate_decision=None,
        severity_assessment=None,
        proposed_authority=None,
        token_usage={"input": 0, "output": 0},
        errors=[],
        status="RUNNING",
    )
