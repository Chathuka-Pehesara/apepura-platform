# International Expansion Architecture

> **Status:** Architected in Phase 0 (`FR-026`, `NFR-019`); **Target Phase 5 (`TASK-059`)**

To deploy **Reality to Resolution** in any new country/region without code forks:
1. **Administrative Hierarchy (`DB-011`):** `adm_level` (0..4) and `country_code` support any national/subnational polygon tree (e.g., Wards, Municipalities, Counties).
2. **Road & Jurisdiction Rules (`DB-012`, `DB-014`):** Road ownership classes and authority routing rules are data-driven per `country_code`.
3. **Localization & Channels:** `i18next` / `next-intl` locale bundles, SMS gateway adapters, and `incident_categories.name_i18n` (`JSONB`) support arbitrary languages.
4. **Tenant Isolation:** Country/region deployments run with isolated PostgreSQL schemas or dedicated instances to comply with local data residency laws.
