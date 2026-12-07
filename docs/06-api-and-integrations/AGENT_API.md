# Agent Operations API (`API-033` – `API-035`)

- **`API-033` (`GET /api/v1/agents/executions`):** Lists `DB-021` LangGraph runs with `langsmith_trace_id`, token usage, latency, and error status (`ROLE-09`).
- **`API-034` (`POST /api/v1/agents/incidents/{id}/retrigger`):** Manually re-enqueues an incident for AI triage after an LLM outage (`ROLE-08`/`09`).
- **`API-035` (`PATCH /api/v1/agents/{agent_id}/toggle`):** Enables/disables an individual agent (`AG-001`–`AG-007`) cleanly without affecting core CRUD (`BR-007`).
