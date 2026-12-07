# MCP Architecture

> **Diagram Reference:** `DIA-007` ([MCP_ARCHITECTURE.mmd](../diagrams/MCP_ARCHITECTURE.mmd))

---

## 1. Zero-Trust Tool Boundary

AI Agents (`AG-001`–`AG-007`) **never** connect directly to PostgreSQL, Redis, S3, or external SMTP/SMS gateways. Every capability is exposed through **8 dedicated MCP Servers** built with the **MCP Python SDK (FastMCP)**.

### Security & Governance Controls
1. **Service Authentication:** Agents present short-lived, scoped internal JWTs (`sub=agent:AG-002`, `scopes=[...]`) + mTLS in production.
2. **Per-Server Authorization:** Each MCP server validates the caller's agent ID against an allowlist (`AG-004` cannot call `MCP-005` dispatch tools).
3. **Schema Validation:** Strict Pydantic v2 input/output schemas reject malformed or injected payloads.
4. **Rate Limiting:** Redis token-bucket limits per agent execution prevent runaway loops.
5. **Immutable Audit:** Every `TOOL-*` invocation logs `{execution_id, agent_id, tool_id, input_hash, output_status, latency_ms}` to `DB-025`.

---

## 2. MCP Server Fleet (`MCP-001` – `MCP-008`)

| Server ID | Server Name | Purpose | Tools Exposed |
| :--- | :--- | :--- | :--- |
| `MCP-001` | **Geographic Intelligence MCP** | PostGIS ADM1–ADM4 reverse geocoding, OSM road snapping, POI & cluster queries. | `TOOL-001` – `TOOL-004` |
| `MCP-002` | **Incident Management MCP** | Read/search incidents, vector similarity, link duplicate reports, update AI triage fields. | `TOOL-005` – `TOOL-008` |
| `MCP-003` | **Community Intelligence MCP** | Read anonymized confirmations, resolution votes, draft safety warnings. | `TOOL-009` – `TOOL-012` |
| `MCP-004` | **Authority Directory MCP** | Jurisdiction rule lookup, authority directory search, draft official dossiers. | `TOOL-013` – `TOOL-016` |
| `MCP-005` | **Notification MCP** | HITL-gated external dispatch, follow-up drafts, citizen status notifications. | `TOOL-017` – `TOOL-020` |
| `MCP-006` | **Evidence Management MCP** | Signed view URLs for `CLEAN` media, save vision metadata, save transcripts. | `TOOL-021` – `TOOL-024` |
| `MCP-007` | **Analytics MCP** | Corridor hotspot queries, cross-incident graph reads, proactive risk advisories. | `TOOL-025` – `TOOL-028` |
| `MCP-008` | **External Research MCP** | Read-only allowlisted public reference lookups (e.g., public gazette/road registry cache). | `TOOL-029` – `TOOL-032` |
