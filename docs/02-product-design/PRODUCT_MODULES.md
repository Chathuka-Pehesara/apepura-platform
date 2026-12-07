# Product Modules (`Module 01` – `Module 08`)

This document defines the 8 cohesive functional modules of **Reality to Resolution**, mapping directly to the modular monolith backend packages and frontend/mobile feature areas.

---

## Module Overview

| Module | Name | Primary Users | Core Responsibility |
| :--- | :--- | :--- | :--- |
| **Module 01** | Citizen Application | `ROLE-01`, `ROLE-02` | Multilingual reporting (text/photo/video/voice), offline drafts, map discovery, tracking, PDPA privacy settings. |
| **Module 02** | Community Intelligence | `ROLE-02`–`ROLE-05` | Incident confirmations, additional evidence, duplicate prevention, moderated discussions, safety warnings. |
| **Module 03** | Incident Intelligence | `AG-001`–`AG-003`, `AG-007` | Report-to-incident consolidation, multimodal analysis, clustering, severity scoring, cross-incident graph. |
| **Module 04** | Geographic Intelligence | PostGIS + `MCP-001` | ADM1–ADM4 reverse geocoding, OSM road snapping, location confidence, spatial clustering, jurisdiction polygons. |
| **Module 05** | Authority Intelligence | `AG-004`, `AG-005`, `ROLE-08` | Verified Authority Directory, jurisdiction rules, HITL-gated dossier/correspondence generation, submission tracking. |
| **Module 06** | Resolution Management | `ROLE-04`–`ROLE-08`, `AG-006` | Incident state machine, follow-up SLAs, before/after repair verification, reopening, escalation. |
| **Module 07** | Government & Authority Dashboard | `ROLE-06`, `ROLE-07` | Jurisdiction-scoped incident overview, priority queues, evidence review, official updates, operational analytics. |
| **Module 08** | Administration & Governance | `ROLE-04`, `ROLE-08`, `ROLE-09` | User/role management, category schemas, authority/geo config, AI/MCP governance, moderation, audit logs. |
