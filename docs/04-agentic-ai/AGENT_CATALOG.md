# Agent Catalog (`AG-001` – `AG-007`)

| ID | Agent Name | Type / Autonomy | Primary Skills Used | Allowed MCP Servers | Execution Trigger |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `AG-001` | **Intake & Triage Orchestrator** | Supervisor Graph | `SK-012` | `MCP-002`, `MCP-006` | `report.submitted` event |
| `AG-002` | **Multimodal Evidence & Classification Agent** | Autonomous Specialist | `SK-001`, `SK-002`, `SK-006`, `SK-011`, `SK-012` | `MCP-002`, `MCP-006` | Dispatched by `AG-001` |
| `AG-003` | **Geospatial & Duplicate Correlation Agent** | Autonomous Specialist | `SK-003`, `SK-004`, `SK-007` | `MCP-001`, `MCP-002`, `MCP-003` | After `AG-002` completes |
| `AG-004` | **Jurisdiction & Authority Routing Agent** | Semi-Autonomous (Advisory) | `SK-005` | `MCP-001`, `MCP-004`, `MCP-008` | After `AG-003` (new/unassigned incident) |
| `AG-005` | **Evidence Package & Correspondence Agent** | **HITL-Gated** | `SK-008`, `SK-009` | `MCP-002`, `MCP-004`, `MCP-005`, `MCP-006` | Incident reaches `VERIFIED` or follow-up due |
| `AG-006` | **Resolution Verification Agent** | **HITL-Gated** | `SK-009`, `SK-010`, `SK-011` | `MCP-002`, `MCP-003`, `MCP-006` | Incident enters `PENDING_VERIFICATION` |
| `AG-007` | **Proactive Risk & Pattern Discovery Agent** | Scheduled Batch | `SK-007`, `SK-011` | `MCP-001`, `MCP-002`, `MCP-007` | Daily/Weekly cron job |

---

## Agent Responsibilities & Boundaries

1. **`AG-001` (Intake & Triage Orchestrator):** Validates report readiness, checks token budget, routes to `AG-002`→`AG-003`→`AG-004`, handles retries/timeouts, and ensures AI recommendations are tagged `is_ai_inferred = true`.
2. **`AG-002` (Multimodal Evidence & Classification):** Transcribes Sinhala/Tamil/English voice notes, extracts structured road damage attributes from photos, assigns category/sub-category, and estimates initial severity.
3. **`AG-003` (Geospatial & Duplicate Correlation):** Validates coordinates against ADM/road segments, searches nearby incidents + pgvector embeddings, and either auto-links high-confidence duplicates or queues borderline matches for `ROLE-04`.
4. **`AG-004` (Jurisdiction & Authority Routing):** Combines road class (`E`/`A`/`B`/`C`/`D`/`R`) + ADM3/ADM4 boundary + Authority Directory (`MCP-004`) to propose the responsible authority with confidence score and reasoning.
5. **`AG-005` (Evidence Package & Correspondence):** Synthesizes consolidated photos, chronology, and location into a structured Dossier (`DRAFT_PENDING_APPROVAL`) and pauses at a LangGraph `interrupt()` until human approval (`FR-030`).
6. **`AG-006` (Resolution Verification):** Compares pre-repair and post-repair photos (`SK-010`) and community confirmations; outputs a verification recommendation (`PASS` / `FAIL` / `INSUFFICIENT_EVIDENCE`) for Moderator/Community sign-off.
7. **`AG-007` (Proactive Risk & Pattern Discovery):** Discovers cross-incident links (e.g., blocked drain + road flooding) and generates labeled `"Unconfirmed Risk Advisories"` (`FR-021`).
