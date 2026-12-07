# Future Domain: Garbage & Solid Waste Management

> **Status:** Future Implementation (Phase 5 — `TASK-058`)

- **Problem Definition:** Uncollected household waste, illegal dumping, overflowing municipal bins, and blocked waste collection schedules.
- **Reporting & Evidence:** Photo of waste pile/bin; optional `waste_type` (`ORGANIC`, `PLASTIC`, `CONSTRUCTION`, `HAZARDOUS`) and `collection_missed_days` in `category_attributes`.
- **Agents & Skills:** Reuses `AG-001`–`AG-003`, `SK-001`, `SK-003`, `SK-004`; adds `SK-002-WASTE` vision extension to distinguish hazardous/medical waste.
- **Geographic & Authority Routing:** Strictly ADM3/ADM4 Local Authority (MC, UC, Pradeshiya Sabha) via `DB-014` (no RDA road-class dependency).
- **Resolution & Verification:** Post-cleanup photo showing cleared site (`SK-010`) + community confirmation; recurring dump hotspots flagged by `AG-007`.
- **Future Tasks:** `TASK-057`, `TASK-058`.
