# LangGraph Architecture

> **Diagram Reference:** `DIA-006` ([AGENT_WORKFLOW.mmd](../diagrams/AGENT_WORKFLOW.mmd))

---

## 1. Shared Graph State (`IncidentGraphState`)

```python
class IncidentGraphState(TypedDict):
    execution_id: str
    correlation_id: str
    report_id: str
    incident_id: Optional[str]
    category_code: str
    language: Literal["si", "ta", "en"]
    normalized_summary: Optional[str]
    vision_findings: list[dict]
    geo_context: Optional[dict]          # ADM1-4 + OSM road_class
    duplicate_candidates: list[dict]
    duplicate_decision: Optional[str]    # MERGED | REVIEW | NEW
    severity_assessment: Optional[dict]
    proposed_authority: Optional[dict]
    hitl_approval: Optional[dict]        # Signed human approval payload
    token_usage: dict
    errors: list[str]
    status: str
```

---

## 2. Execution Mechanics
- **Checkpointer:** `AsyncPostgresSaver` (`ADR-012`) persists state after every node, enabling crash recovery and long-lived HITL `interrupt()` pauses.
- **Conditional Edges:**
  - `ag002_multimodal` → if `media_count == 0`, skip vision node and run text-only classification.
  - `ag003_dedup` → if `duplicate_decision == "MERGED"`, skip `ag004_authority` (already assigned on parent incident) and end graph.
- **Retry & Timeout Policy:** Each LLM/MCP node uses exponential backoff (max 3 retries, 10s per tool call, 45s total graph timeout). On exhaustion, writes `AI_TRIAGE_FAILED` to `DB-021` (`agent_executions`) and leaves the incident fully usable in the manual triage queue (`BR-007`).
- **Tracing:** Every graph run emits a LangSmith trace ID and OpenTelemetry `traceparent` linked to `DB-021`.
