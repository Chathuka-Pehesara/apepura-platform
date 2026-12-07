# Data Retention & PDPA Lifecycle

| Data Category | Retention Period | Action on Expiry / PDPA Erasure Request |
| :--- | :--- | :--- |
| **User PII (`DB-001`)** | Active account + 30 days post-deletion | Hard-delete `phone_e164`, `email`, `display_name`; replace `reporter_id` references with anonymized tombstones (`BR-008`). |
| **OTP & Session Tokens (Redis)** | 5 min (OTP) / 30 days (Refresh) | Automatic TTL eviction. |
| **Citizen Reports & Incidents (`DB-005`, `DB-006`)** | Permanent (civic historical record) | Retained in **anonymized** form after user PII erasure. |
| **Quarantined / Rejected Media (`DB-008`)** | 7 days | Hard-deleted from S3/MinIO. |
| **LangGraph Checkpoints** | 30 days | Pruned by scheduled cleanup worker. |
| **Audit Logs (`DB-025`)** | 7 years | Append-only immutable archive; PII fields masked after account erasure. |
