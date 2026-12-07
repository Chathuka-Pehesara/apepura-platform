# Human-in-the-Loop (HITL) Governance

> **Core Principle (`BR-012`):** AI recommendations are **never** treated as verified facts, and AI never executes high-consequence external or legal actions autonomously.

---

## 1. Mandatory HITL Gates

| Action | Agent Involved | Human Approver Role | Enforcement Mechanism |
| :--- | :--- | :--- | :--- |
| **Sending official correspondence / dossiers to authorities** | `AG-005` | `ROLE-04` / `ROLE-08` / `ROLE-09` | LangGraph `interrupt()` + `TOOL-017` requires signed `human_approval_id`. |
| **Making public claims of authority responsibility** | `AG-004` | `ROLE-08` / `ROLE-09` | AI output is stored as `proposed_authority_id` (`is_confirmed = false`) until confirmed. |
| **Publishing Community Safety Warnings** | `AG-002` / `AG-007` | `ROLE-04` / `ROLE-05` | `TOOL-011` creates `PENDING_APPROVAL`; only human publish sets `ACTIVE`. |
| **Closing an incident as `RESOLVED`** | `AG-006` | `ROLE-04` / `ROLE-05` / `ROLE-08` | State machine blocks `RESOLVED` without human verification record (`FR-035`). |
| **Merging borderline duplicate reports (score 0.65–0.87)** | `AG-003` | `ROLE-04` | Queued in Moderation Console; no auto-merge below `0.88`. |
| **Publishing Proactive Risk Advisories** | `AG-007` | `ROLE-08` | Always labeled `"Unconfirmed Risk Advisory"` (`FR-021`). |
