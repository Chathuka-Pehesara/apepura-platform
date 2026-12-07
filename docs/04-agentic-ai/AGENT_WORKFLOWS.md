# Agent Workflows

> **Diagram References:** `DIA-006` ([AGENT_WORKFLOW.mmd](../diagrams/AGENT_WORKFLOW.mmd)), `DIA-009` (Intake Sequence), `DIA-010` (Duplicate Sequence), `DIA-011` (Authority Workflow)

---

## 1. Workflow A: New Citizen Report Intake (`AG-001` → `AG-002` → `AG-003` → `AG-004`)
1. **Trigger:** `report.submitted` event on Redis queue.
2. **Parallel Extraction (`AG-002`):** If voice note exists, transcribe (`SK-012`); if photos exist, run vision damage analysis (`SK-002`); normalize text to canonical summary while keeping original `si`/`ta`/`en` text.
3. **Classification & Severity (`AG-002`):** Run `SK-001` and `SK-006` to output `{category, sub_category, severity, safety_flags, confidence}`.
4. **Geo & Duplicate Check (`AG-003`):** Call `MCP-001` (`TOOL-001`, `TOOL-002`) + `MCP-002` (`TOOL-005`, `TOOL-006`).
   - If duplicate score ≥ 0.88 and distance ≤ 50m: link `DB-005` to existing `DB-006` (`TOOL-007`).
   - If score 0.65–0.87: flag `POSSIBLE_DUPLICATE` for Moderator.
   - Else: create or update `DB-006` in `TRIAGED` state.
5. **Authority Proposal (`AG-004`):** If `DB-006` has no confirmed authority, run `SK-005` via `MCP-004` (`TOOL-013`, `TOOL-014`) and store `proposed_authority_id` + confidence.

## 2. Workflow B: Official Dossier & HITL Dispatch (`AG-005`)
1. **Trigger:** Incident transitions to `VERIFIED`.
2. **`AG-005` Execution:** Aggregates all `DB-008` evidence, chronology, and `DB-013` authority contact method (`SK-008`).
3. **Checkpoint Pause:** Writes `DRAFT_PENDING_APPROVAL` and triggers LangGraph `interrupt("hitl_dossier_approval")`.
4. **Human Resume:** Support/Moderator (`ROLE-04`/`08`) reviews, edits if needed, and approves → graph resumes and invokes `MCP-005` (`TOOL-017`) to send/export.

## 3. Workflow C: Resolution Verification (`AG-006`)
1. **Trigger:** Authority or Citizen uploads post-repair evidence (`PENDING_VERIFICATION`).
2. **`AG-006` Execution:** Fetches pre-repair and post-repair images via `MCP-006`, runs `SK-010`, checks community confirmations via `MCP-003`, and posts a structured Verification Recommendation for human closure (`FR-035`).
