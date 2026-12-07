# Incident & Report API (`API-009` – `API-018`)

- **`API-009` (`POST /api/v1/reports`):** Accepts `{idempotency_key, category_code, lat, lng, gps_accuracy_m, location_source, raw_text, language, category_attributes}`. Runs deterministic PostGIS reverse geocode synchronously; creates `DB-005` + initial `DB-006` (or awaits `AG-003` merge); returns `201 Created` in < 800ms (`NFR-002`).
- **`API-010` (`POST /api/v1/reports/{id}/media-presign`):** Returns S3 presigned PUT URL (max 2 MB image, 10 MB video/audio) and creates `PENDING` `DB-008` record.
- **`API-013` (`GET /api/v1/incidents/nearby`):** PostGIS `ST_DWithin` query returning anonymized nearby incidents within `radius_m` (default 100m, max 5000m) for duplicate prevention (`FR-010`).
- **`API-016` (`PATCH /api/v1/incidents/{id}/status`):** Enforces state machine guards (`FR-032`, `FR-035`); rejects `RESOLVED` without post-repair evidence + human verification.
