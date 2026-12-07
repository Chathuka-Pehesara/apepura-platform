# Performance Testing

- **Tools:** `k6` / `Locust` against staging with seeded 100,000+ synthetic incidents and Sri Lanka ADM1–ADM4 + OSM road layers.
- **Targets:** `NFR-001` (< 300ms read p95), `NFR-002` (< 800ms report submit p95), `NFR-014` (< 100ms PostGIS query), `NFR-015` (< 50ms pgvector HNSW).
