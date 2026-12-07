# Security Architecture (`SEC-001` – `SEC-020`)

> **Standards Alignment:** OWASP ASVS Level 2, Sri Lanka CERT\|CC Web Application Security Guidelines, Sri Lanka PDPA No. 9 of 2022.  
> **Diagram Reference:** `DIA-015` (Security Trust Boundaries)

| ID | Control Area | Security Requirement |
| :--- | :--- | :--- |
| `SEC-001` | **Transport** | Enforce TLS 1.3 everywhere; HSTS enabled; reject plaintext HTTP. |
| `SEC-002` | **Auth & OTP** | Short-lived JWT (15m) + rotating refresh tokens; OTP rate-limited (3/15m) & 5-attempt lockout. |
| `SEC-003` | **RBAC & ABAC** | Enforce `ROLE-01`–`09` + `organization_id`/`jurisdiction_ids` on every endpoint (`FR-037`). |
| `SEC-004` | **PII Isolation** | Never return citizen phone, email, or exact home coordinates in public or Authority APIs. |
| `SEC-005` | **Encryption at Rest** | AES-256 encryption for PostgreSQL volumes, S3 buckets, and backups. |
| `SEC-006` | **Secrets Management** | Store secrets in cloud KMS/Vault; zero secrets in Git or Docker images. |
| `SEC-007` | **Rate Limiting** | Redis token-bucket rate limits per IP and per user on auth, reporting, and media presign. |
| `SEC-008` | **Input Validation** | Strict Pydantic v2 schemas; parameterized SQLAlchemy queries (zero raw string SQL). |
| `SEC-009` | **Security Headers** | Strict CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, CORS allowlist. |
| `SEC-010` | **MCP Auth** | Scoped internal service JWTs + mTLS between LangGraph workers and `MCP-001`–`MCP-008`. |
| `SEC-011` | **Prompt Injection** | XML data delimiters + system instruction hierarchy + schema-validated tool outputs. |
| `SEC-012` | **No Direct DB** | AI agents have zero PostgreSQL credentials; all access goes through `MCP-001`–`MCP-008`. |
| `SEC-013` | **HITL Crypto Gate** | `TOOL-017` requires signed `human_approval_id` before any external authority dispatch. |
| `SEC-014` | **Media Security** | Presigned S3 uploads verified via magic-byte check, ClamAV malware scan, and EXIF PII scrub. |
| `SEC-015` | **SSRF Protection** | `MCP-008` enforces strict domain allowlist; blocks private IP ranges (`169.254.0.0/16`, `10.0.0.0/8`). |
| `SEC-016` | **No Code Exec** | Agents and MCP tools never invoke `eval`, `exec`, or shell subprocesses. |
| `SEC-017` | **Dependency Security** | Automated `pip-audit`, `npm audit`, and Trivy container scans in CI. |
| `SEC-018` | **Audit Logging** | Append-only `DB-025` logs all auth, role changes, state transitions, and tool calls. |
| `SEC-019` | **Backup & DR** | Encrypted daily snapshots + WAL archiving; RPO ≤ 1h, RTO ≤ 4h (`NFR-020`). |
| `SEC-020` | **Incident Response** | Breach notification runbook aligned with Sri Lanka DPA & CERT\|CC escalation. |
