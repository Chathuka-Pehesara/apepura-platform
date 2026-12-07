# Memory Architecture

---

## 1. Memory Tiers & Isolation

| Tier | Scope | Storage | Retention | Isolation Rule |
| :--- | :--- | :--- | :--- | :--- |
| **Short-Term Execution Memory** | Single LangGraph run (`execution_id`) | PostgreSQL `langgraph_checkpoints` | 30 days | Isolated per `report_id` / `incident_id`. |
| **Incident-Specific Memory** | Lifetime of one Consolidated Incident (`DB-006`) | `DB-006` + `DB-008` + `DB-017` | Permanent (anonymized) | Contains **zero** reporter PII (`phone`, `email`, `user_id`). |
| **Community Context** | Aggregated confirmations & warnings per GND/DSD | `DB-009` + `DB-011` | Active + archive | Anonymized `reporter_hash` only; no cross-user profile leakage. |
| **Historical Incident Knowledge** | Resolved/recurring incidents & Knowledge Graph edges | PostGIS + `pgvector` + `DB-019` | Long-term | Used by `AG-003` and `AG-007` for pattern discovery. |
| **Authority Knowledge** | Verified directories, jurisdiction rules, past response SLAs | `DB-013`, `DB-014` | Versioned | Read-only for agents; updated by Admins (`ROLE-08`/`09`). |

**Strict Privacy Guarantee (`BR-008`):** User A's private report metadata or contact details can **never** enter User B's or any Agent's context window.
