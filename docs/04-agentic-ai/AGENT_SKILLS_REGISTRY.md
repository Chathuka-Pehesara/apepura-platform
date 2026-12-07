# Agent Skills Registry (`SK-001` – `SK-012`)

> **Architecture Principle:** Skills are versioned, category-extensible capability modules stored in `DB-022` (`agent_skills`) and loaded by LangGraph agents at runtime.

| Skill ID | Skill Name | Primary Agent(s) | Reusable Across Categories? | MVP / Phase |
| :--- | :--- | :--- | :--- | :--- |
| `SK-001` | Incident Classification Skill | `AG-002` | Yes (config-driven taxonomy) | Phase 2 |
| `SK-002` | Road Damage Analysis Skill | `AG-002` | Road-specific (template for `SK-002-*` extensions) | Phase 2 |
| `SK-003` | Duplicate Incident Detection Skill | `AG-003` | Yes | Phase 2 |
| `SK-004` | Geographic Verification Skill | `AG-003` | Yes | Phase 2 |
| `SK-005` | Authority Identification Skill | `AG-004` | Yes (rules-driven) | Phase 3 |
| `SK-006` | Severity Assessment Skill | `AG-002` | Yes (rubric-driven) | Phase 2 |
| `SK-007` | Community Evidence Aggregation Skill | `AG-003`, `AG-007` | Yes | Phase 2 |
| `SK-008` | Incident Report Generation Skill | `AG-005` | Yes | Phase 3 |
| `SK-009` | Resolution Tracking Skill | `AG-005`, `AG-006` | Yes | Phase 3 |
| `SK-010` | Repair Evidence Verification Skill | `AG-006` | Yes | Phase 3 |
| `SK-011` | Public Safety Assessment Skill | `AG-002`, `AG-006`, `AG-007` | Yes | Phase 2 |
| `SK-012` | Multilingual Report Understanding Skill | `AG-001`, `AG-002` | Yes (`si`, `ta`, `en` + extensible) | Phase 2 |

Full 13-point specifications for every skill are defined in [SKILL_SPECIFICATIONS.md](SKILL_SPECIFICATIONS.md).
