# Future Expansion Architecture (Phase 5)

> **Status:** Architected in Phase 0–1 (`DB-007` + `JSONB` extensions); **Deferred for Implementation until Phase 5** (`TASK-057`–`TASK-059`).

---

## 1. Category-Agnostic Core Model
The platform never hardcodes road-specific columns onto `citizen_reports` (`DB-005`) or `incidents` (`DB-006`). Instead:
- `incident_categories` (`DB-007`) stores `code`, `name_i18n` (`si`/`ta`/`en`), and `attribute_schema` (JSON Schema).
- Category-specific attributes (e.g., `pole_number` for Streetlights, `waste_type` for Garbage) live in `category_attributes` (`JSONB`).
- Core Skills (`SK-001`, `SK-003`, `SK-004`, `SK-006`, `SK-008`, `SK-010`) are reused; domain-specific vision skills follow `SK-002-<DOMAIN>` pluggable extensions.
