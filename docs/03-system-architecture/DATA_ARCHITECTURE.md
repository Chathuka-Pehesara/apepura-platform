# Data Architecture

> **Cross-Reference:** Full schemas in [DATABASE_DESIGN.md](../05-database/DATABASE_DESIGN.md) and [DATA_DICTIONARY.md](../05-database/DATA_DICTIONARY.md).

---

## 1. Data Flow & Storage Tiers

1. **Operational Transactional Store (PostgreSQL 16):** Users, RBAC, Reports (`DB-005`), Consolidated Incidents (`DB-006`), Authority Directory (`DB-013`), Audit Logs (`DB-025`).
2. **Spatial Store (PostGIS 3.4):** ADM0–ADM4 polygons (`DB-011`), OSM road segments (`DB-012`), incident point geometries (`EPSG:4326` + `geography` for accurate meter-based `ST_DWithin` queries).
3. **Vector Store (pgvector):** 768/1536-dim embeddings of normalized incident descriptions (`DB-005.description_embedding`) with HNSW index for fast duplicate/pattern retrieval.
4. **Blob Store (S3-Compatible):** Raw/compressed media (`DB-008`) stored in private buckets; public access only via short-lived signed URLs or sanitized CDN paths after malware scan (`SEC-014`).
5. **Ephemeral Cache (Redis):** OTP hashes (5-min TTL), API rate-limit counters, and job queues.

---

## 2. Privacy-by-Design Data Separation (`BR-008`)
- Reporter PII (`phone`, `email`, `user_id`) is stored in `users` (`DB-001`) and linked to `citizen_reports` (`DB-005`), **never** copied onto public `incidents` (`DB-006`) or `incident_intelligence_packages`.
- Public map APIs snap or fuzz display coordinates if a report is marked `sensitive_location = true` (e.g., inside a private compound) while keeping exact coordinates restricted to authorized triage.
