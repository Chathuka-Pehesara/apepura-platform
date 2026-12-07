# Audit & Accountability

- **Immutable Trail (`DB-025`):** Every incident state transition, duplicate merge, authority assignment, HITL approval, role change, and MCP tool execution writes an append-only audit record.
- **Correlation IDs (`NFR-016`):** Every HTTP request generates a `correlation_id` propagated into Redis jobs, LangGraph `IncidentGraphState`, and `MCP-*` tool logs.
- **Transparency Reports:** Quarterly public metrics (incidents reported, verified, resolved, median resolution time) without exposing citizen PII.
