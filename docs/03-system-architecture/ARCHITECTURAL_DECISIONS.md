# Architecture Decision Records (`ADR-001` – `ADR-012`)

| ID | Decision | Status | Rationale | Consequences |
| :--- | :--- | :--- | :--- | :--- |
| `ADR-001` | **Modular Monolith over Microservices for Core Backend** | Accepted | Avoids distributed systems overhead for a small team while enforcing strict internal domain modules (`reports`, `incidents`, `geo`, `authorities`, `community`). | Clean module interfaces allow future extraction if needed. |
| `ADR-002` | **Separate Async LangGraph Workers from Sync API** | Accepted | LLM inference takes 2–15s; keeping API synchronous for DB writes ensures < 800ms UX and AI-independent MVP (`BR-007`). | Requires idempotent event processing and status polling/push updates. |
| `ADR-003` | **No Direct DB Access for AI Agents (MCP Only)** | Accepted | Prevents prompt-injection SQL exfiltration or unauthorized mutations (`SEC-012`). | All agent capabilities must be wrapped as `TOOL-*` on `MCP-*`. |
| `ADR-004` | **PostgreSQL + PostGIS + pgvector Unified Store** | Accepted | Joins relational data, spatial polygons, and 1536/768-dim embeddings in one ACID database. | Requires careful index tuning (GIST + HNSW). |
| `ADR-005` | **UUIDv7 Primary Keys Across All Entities** | Accepted | Time-ordered UUIDs prevent B-tree index fragmentation while remaining globally unique and non-enumerable. | Slightly larger index size than `BIGINT` (acceptable trade-off). |
| `ADR-006` | **OpenStreetMap + MapLibre GL over Google Maps** | Accepted | Eliminates prohibitive per-load fees for a free public-interest platform (`BR-011`). | Requires self-hosted or third-party OSM vector tile hosting. |
| `ADR-007` | **No Popularity Voting for Incident Priority** | Accepted | Prevents coordinated brigading (`BR-002`); uses objective Evidence Reliability Score instead. | Requires clear UX communication so citizens understand why confirmations ≠ votes. |
| `ADR-008` | **Human-in-the-Loop (HITL) Mandatory for Official Dispatch & Closure** | Accepted | Prevents AI hallucinations from causing legal/reputational harm (`BR-012`). | Adds moderation/support queue latency before official dispatch. |
| `ADR-009` | **Config-Driven Incident Categories (`JSONB` Extensions)** | Accepted | Supports Phase 5 expansion (waste, water, lighting) without altering core `incidents` table (`BR-009`). | Requires JSON Schema validation in Pydantic at write time. |
| `ADR-010` | **Client-Side Media Compression & EXIF Scrubbing** | Accepted | Reduces mobile data cost in Sri Lanka (`NFR-005`) and protects reporter privacy (`BR-008`). | Mobile/web clients must run compression before S3 presigned PUT. |
| `ADR-011` | **S3 Presigned URLs for Media Uploads** | Accepted | Prevents FastAPI workers from buffering multi-MB images/videos. | Requires post-upload malware/MIME verification worker (`SEC-014`). |
| `ADR-012` | **LangGraph Checkpointing in PostgreSQL** | Accepted | Enables durable HITL pauses and replayable agent state across worker restarts. | Adds `langgraph_checkpoints` schema in PostgreSQL. |
