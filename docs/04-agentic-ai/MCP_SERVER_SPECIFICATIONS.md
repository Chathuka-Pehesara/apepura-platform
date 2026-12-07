# MCP Server Specifications (`MCP-001` – `MCP-008`)

| Server ID | Auth & Scope | Rate Limit | Security Boundaries | Error Handling & Audit |
| :--- | :--- | :--- | :--- | :--- |
| `MCP-001` (Geographic) | Service JWT (`geo:read`) | 120 req/min/worker | Read-only PostGIS views; no access to `users` table or reporter home coordinates. | Returns `GEO_OUT_OF_BOUNDS` for ocean/foreign coords; logs all queries. |
| `MCP-002` (Incident) | Service JWT (`incident:read`, `incident:triage_write`) | 100 req/min/worker | Can write AI-inferred fields (`proposed_category`, `severity_score`) only; **cannot** set `status=RESOLVED` or delete records. | `409` on locked/terminal incidents; full `DB-025` audit. |
| `MCP-003` (Community) | Service JWT (`community:read`, `warning:draft`) | 60 req/min/worker | Returns anonymized `reporter_hash` only; `draft_safety_warning` creates `PENDING_APPROVAL` record only. | Graceful empty list if no confirmations; audit-logged. |
| `MCP-004` (Authority) | Service JWT (`authority:read`, `dossier:draft`) | 60 req/min/worker | Read-only on `DB-013`/`DB-014`; `create_dossier_draft` cannot dispatch externally. | `AUTHORITY_NOT_FOUND` fallback triggers manual Support queue. |
| `MCP-005` (Notification) | Service JWT (`notify:draft`, `notify:dispatch_hitl`) | 30 req/min/worker | `TOOL-017` (`send_approved_dossier`) **requires** valid, unexpired `human_approval_id` signed by `ROLE-04`/`08`/`09`. | Rejects with `403 HITL_APPROVAL_REQUIRED` if signature missing. |
| `MCP-006` (Evidence) | Service JWT (`evidence:read`, `evidence:enrich`) | 80 req/min/worker | Refuses signed URLs for media where `scan_status != 'CLEAN'`; strips PII before returning. | `MEDIA_QUARANTINED` error if infected/unscanned. |
| `MCP-007` (Analytics) | Service JWT (`analytics:read`, `advisory:draft`) | 20 req/min/worker | Aggregates only (minimum k-anonymity threshold `k >= 3` for spatial clusters). | Timeout 15s on heavy spatial scans; audit-logged. |
| `MCP-008` (External Research) | Service JWT (`research:read`) | 15 req/min/worker | Strict domain allowlist (`rda.gov.lk`, `openstreetmap.org`, cached local mirrors); no arbitrary URL fetching (SSRF protection). | `DOMAIN_NOT_ALLOWLISTED` blocks SSRF attempts and alerts security. |
