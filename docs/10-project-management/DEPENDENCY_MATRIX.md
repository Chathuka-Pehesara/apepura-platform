# Task Dependency Matrix

## Critical Path (Phase 0 → Phase 1 MVP → Phase 2 AI → Phase 3 Resolution)

```text
TASK-001 (Docker) → TASK-003 (FastAPI) → TASK-006 (Core DB) → TASK-007 (Geo/Incident DB)
  → TASK-008 (Sri Lanka GIS ETL) → TASK-010 (PostGIS Geocode) → TASK-016 (Report API)
  → TASK-019 (Map/Nearby API) → TASK-020 (FSM) → TASK-023/026 (Web/Mobile) → TASK-024/027 (Reporting UI)
```

### Parallelizable Tracks
- **Security & Auth Track:** `TASK-011` → `TASK-012` → `TASK-013` → `TASK-014` (runs parallel to GIS ETL `TASK-008`).
- **Media Track:** `TASK-017` → `TASK-018` (runs parallel to Web/Mobile scaffolding).
- **MCP Fleet Track (Phase 2):** `TASK-030` unlocks `TASK-031`, `TASK-032`, `TASK-033`, `TASK-034` in parallel.
- **Authority Track (Phase 3):** `TASK-042` → `TASK-043` runs parallel to `TASK-044` and `TASK-048`.

*Unresolved Dependencies Check:* **0 unresolved circular or missing dependencies.** Every task `TASK-001`–`TASK-060` traces to a valid predecessor or `None`.
