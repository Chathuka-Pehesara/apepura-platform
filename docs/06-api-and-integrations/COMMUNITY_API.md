# Community API (`API-019` – `API-024`)

- **`API-019` (`POST /api/v1/incidents/{id}/confirm`):** Records `STILL_PRESENT` / `RESOLVED` / `WORSENED` (`DB-009`) once per user per incident; recalculates `reliability_score`.
- **`API-020` (`POST /api/v1/incidents/{id}/evidence`):** Attaches additional citizen or authority repair photos (`is_post_repair` flag).
- **`API-022` (`POST /api/v1/incidents/{id}/comments`):** Appends moderated comment; runs toxicity/PII filter before display.
- **`API-024` (`POST /api/v1/incidents/{id}/safety-warnings`):** Publishes localized (`si`/`ta`/`en`) Community Safety Warning (`ROLE-04`/`05`/`08`).
