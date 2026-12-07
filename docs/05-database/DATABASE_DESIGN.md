# Database Design (PostgreSQL 16 + PostGIS 3.4 + pgvector)

> **Primary Key Policy:** UUIDv7 (`uuid` type) across all 26 core entities (`DB-001`–`DB-026`) (`ADR-005`).  
> **Diagram Reference:** `DIA-013` ([DATABASE_ERD.mmd](../diagrams/DATABASE_ERD.mmd))

---

## 1. Normalization & Extensibility Decisions
- **3NF Core:** Users, Roles, Reports, Incidents, Authorities, and Audit Logs are normalized to 3NF to prevent update anomalies.
- **Controlled Denormalization:** `incidents` (`DB-006`) caches `confirmation_count`, `evidence_count`, and `reliability_score` (updated transactionally) for fast `< 300ms` map/list queries (`NFR-001`).
- **Extensible Category Attributes (`ADR-009`):** `citizen_reports.category_attributes` and `incidents.category_attributes` use `JSONB` validated against `incident_categories.attribute_schema` (`DB-007`), allowing future domains (waste, water, lighting) without schema migrations.

## 2. Indexing Strategy
- **Spatial (PostGIS):** `GIST` indexes on `incidents.geom`, `administrative_regions.geom`, `road_segments.geom`, and `authorities.jurisdiction_geom`.
- **Vector (pgvector):** `HNSW` index (`vector_cosine_ops`) on `citizen_reports.description_embedding` (`vector(768)` / `vector(1536)`).
- **Operational:** Composite B-Tree indexes on `(status, severity, adm3_pcode, created_at DESC)` for Authority & Moderator priority queues.

## 3. Migration Strategy
- Managed via **Alembic** with forward-only versioned migrations, zero-downtime `CONCURRENTLY` index creation in production, and automated schema drift checks in CI.
