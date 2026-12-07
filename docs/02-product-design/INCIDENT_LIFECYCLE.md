# Incident Lifecycle & State Machine

> **Diagram Reference:** See `DIA-012` in [INCIDENT_LIFECYCLE.mmd](../diagrams/INCIDENT_LIFECYCLE.mmd).

---

## 1. Incident States (`DB-006.status`)

| State | Meaning | Triggered By | Next Allowed States |
| :--- | :--- | :--- | :--- |
| `REPORTED` | Initial state when a new Consolidated Incident is created from a Citizen Report. | Citizen (`ROLE-02`) | `TRIAGED`, `DUPLICATE`, `REJECTED` |
| `TRIAGED` | Classified, reverse-geocoded, and severity-estimated (by AI or manual admin). | `AG-001`/`AG-002` or Moderator | `VERIFIED`, `DUPLICATE`, `REJECTED` |
| `VERIFIED` | Confirmed as a valid real-world issue via evidence sufficiency or community/moderator check. | Community/Moderator/AI-assisted | `ASSIGNED_TO_AUTHORITY`, `DUPLICATE` |
| `ASSIGNED_TO_AUTHORITY` | Responsible authority identified and dossier/notification dispatched (after HITL approval). | Support/Mod (`ROLE-04`/`08`) | `IN_PROGRESS`, `ESCALATED` |
| `IN_PROGRESS` | Authority acknowledged or field repair work is underway. | Authority Rep (`ROLE-06`) / Support | `PENDING_VERIFICATION`, `ESCALATED` |
| `PENDING_VERIFICATION` | Repair evidence submitted; awaiting independent human/community verification (`FR-035`). | Authority Rep (`ROLE-06`) / Support | `RESOLVED`, `REOPENED` |
| `RESOLVED` | Verified fixed with post-repair evidence and human confirmation. | Moderator / Ver. Rep / Support | `REOPENED` |
| `REOPENED` | Reopened due to failed repair or recurring hazard with new evidence (`FR-036`). | Citizen + Moderator | `ASSIGNED_TO_AUTHORITY`, `IN_PROGRESS` |
| `ESCALATED` | SLA breached or authority unresponsive; flagged for supervisory escalation. | System SLA / Support | `ASSIGNED_TO_AUTHORITY`, `IN_PROGRESS` |
| `DUPLICATE` | Merged into a canonical parent Incident (`parent_incident_id` set). | `AG-003` (high conf) / Moderator | *(Terminal)* |
| `REJECTED` | Spam, out-of-scope, or invalid test submission. | Moderator / Support | *(Terminal)* |

---

## 2. Hard Invariants
1. **No AI-Only Closure:** `AG-006` can recommend `VERIFICATION_PASSED` or `VERIFICATION_FAILED`, but cannot transition `PENDING_VERIFICATION` → `RESOLVED` autonomously.
2. **Audit Every Transition:** Every state change writes an immutable row to `DB-025` (`audit_logs`) with `actor_id`, `actor_type` (`HUMAN` | `AGENT` | `SYSTEM`), `from_status`, `to_status`, and `reason`.
