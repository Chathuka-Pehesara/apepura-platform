# Data Governance

- **Classification Tiers:** `PUBLIC` (incidents, road classes, ADM boundaries), `INTERNAL` (confirmations, agent runs, audit logs), `RESTRICTED_PII` (users, notifications, raw report reporter_id), `CONFIDENTIAL_GOV` (outbound/inbound official communications).
- **Ownership:** Platform Data Protection Officer (DPO) oversees `RESTRICTED_PII`; Engineering Lead oversees schema migrations and anonymization pipelines.
- **Public Open Data Policy:** Future anonymized civic datasets exclude `DB-001` joins and apply spatial k-anonymity where needed.
