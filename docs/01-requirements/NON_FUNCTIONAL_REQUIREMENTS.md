# Non-Functional Requirements (`NFR-001` – `NFR-022`)

| ID | Category | Requirement | Target Metric / Standard | Priority |
| :--- | :--- | :--- | :--- | :--- |
| `NFR-001` | **Performance** | Core REST API read endpoints (map tiles, incident list, detail) respond rapidly under normal load. | p95 latency < 300 ms | P0 |
| `NFR-002` | **Performance** | Incident submission endpoint persists report and returns acknowledgment without waiting for AI processing. | p95 latency < 800 ms | P0 |
| `NFR-003` | **Availability** | Core citizen reporting and public map availability. | 99.5% monthly uptime (Phase 1); 99.9% (Phase 3+) | P0 |
| `NFR-004` | **Resilience** | Graceful degradation when LLM/AI providers or MCP servers are unavailable (`BR-007`). | 100% of P0 CRUD & manual workflows succeed | P0 |
| `NFR-005` | **Low-Bandwidth** | Client-side image compression before upload on mobile/web. | Target ≤ 500 KB per photo (max 2 MB) | P0 |
| `NFR-006` | **Offline Support** | Mobile app queues draft reports offline and syncs reliably with idempotency keys. | Zero duplicate submissions on retry | P1 |
| `NFR-007` | **Localization** | Full Unicode UTF-8 support for Sinhala (`si`), Tamil (`ta`), and English (`en`) across UI, DB, and AI. | 100% UI string coverage; zero mojibake | P0 |
| `NFR-008` | **Accessibility** | Web and mobile UI meet accessibility standards for readability and screen readers. | WCAG 2.1 Level AA | P1 |
| `NFR-009` | **Security** | All data in transit encrypted; sensitive data at rest encrypted. | TLS 1.3; AES-256 at rest | P0 |
| `NFR-010` | **Privacy (PDPA)** | Strict PII isolation and public coordinate fuzzing/masking for reporter privacy. | Zero PII in public APIs or LLM prompts | P0 |
| `NFR-011` | **Agent Safety** | Agents cannot execute arbitrary code, raw SQL, or unapproved external HTTP calls. | 100% tool calls via scoped MCP (`SEC-012`) | P0 |
| `NFR-012` | **AI Cost Control** | Per-incident AI token/cost ceiling and deterministic pre-filtering before LLM calls. | Configurable token cap per incident | P1 |
| `NFR-013` | **AI Latency** | Asynchronous intake triage (classification + duplicate check + geo) completes promptly. | p95 < 15 seconds end-to-end | P1 |
| `NFR-014` | **Scalability** | PostGIS spatial queries scale to 1M+ incidents using GIST indexes and bounding-box queries. | Spatial query < 100 ms at 1M rows | P1 |
| `NFR-015` | **Scalability** | pgvector similarity search scales to 1M+ report embeddings using HNSW indexing. | Top-K ANN query < 50 ms | P1 |
| `NFR-016` | **Observability** | Structured JSON logs, OpenTelemetry traces, and LangSmith agent execution traces with correlation IDs. | 100% request & agent trace linkage | P0 |
| `NFR-017` | **Auditability** | Immutable append-only audit log for all state transitions, role changes, and HITL approvals. | 100% coverage; 7-year retention | P0 |
| `NFR-018` | **Maintainability** | Modular monolith boundaries with strict domain separation and automated CI checks. | ≥ 80% unit/integration test coverage on core | P1 |
| `NFR-019` | **Portability** | Containerized deployment via Docker with environment-driven country/tenant configuration. | Zero hardcoded Sri Lanka strings in core logic | P1 |
| `NFR-020` | **Backup & DR** | Automated daily PostgreSQL/PostGIS backups and object storage versioning. | RPO ≤ 1 hour; RTO ≤ 4 hours | P0 |
| `NFR-021` | **Abuse Protection** | Rate limiting on auth, report submission, and media uploads; malware/MIME validation. | Zero unvalidated file executions | P0 |
| `NFR-022` | **Data Retention** | Automated lifecycle enforcement for temporary uploads, unverified drafts, and PDPA erasure. | Erasure SLA ≤ 30 days per PDPA | P0 |
