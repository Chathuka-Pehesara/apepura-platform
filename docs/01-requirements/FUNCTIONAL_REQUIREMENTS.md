# Functional Requirements (`FR-001` – `FR-045`)

---

## Module 01 — Citizen Application (`FR-001` – `FR-008`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-001` | Citizens can register and authenticate via phone OTP or email/password with JWT session management. | `BR-001`, `BR-008` | P0 | Phase 1 |
| `FR-002` | Users can select and switch UI language between Sinhala (`si`), Tamil (`ta`), and English (`en`). | `BR-001` | P0 | Phase 1 |
| `FR-003` | Citizens can submit a road incident report with category, description, GPS coordinates (or manual map pin fallback), and up to 5 compressed photos/videos. | `BR-001`, `BR-013` | P0 | Phase 1 |
| `FR-004` | Citizens can record and attach a voice note (up to 60s) as an alternative to typing a description. | `BR-001` | P1 | Phase 1 |
| `FR-005` | Mobile app supports offline report drafting in local storage and automatic background sync when connectivity returns. | `BR-013` | P1 | Phase 1 |
| `FR-006` | Citizens and guests can browse nearby incidents via an interactive OpenStreetMap/MapLibre map and list view with status/category filters. | `BR-001`, `BR-006` | P0 | Phase 1 |
| `FR-007` | Citizens can track the full timeline, status changes, and public evidence of their submitted reports and followed incidents. | `BR-006` | P0 | Phase 1 |
| `FR-008` | Citizens can manage privacy settings, notification preferences, and request PDPA data export or account erasure. | `BR-008` | P0 | Phase 1 |

## Module 02 — Community Intelligence (`FR-009` – `FR-014`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-009` | Registered citizens can confirm an existing nearby incident ("Still Present" / "Resolved") with optional photo evidence. | `BR-002` | P0 | Phase 1 |
| `FR-010` | Before submitting a new report, the system displays nearby open incidents within a configurable radius (default 100m) to prevent duplicates. | `BR-002` | P0 | Phase 1 |
| `FR-011` | Citizens can submit structured additional evidence (photos, hazard notes) to an existing consolidated incident. | `BR-002` | P0 | Phase 1 |
| `FR-012` | Community discussions on incidents support threaded comments with automated/manual abuse reporting and moderator hiding. | `BR-002` | P1 | Phase 1 |
| `FR-013` | The platform displays an objective Evidence Reliability Indicator (based on independent reporters, media count, and moderator checks) rather than popularity votes. | `BR-002` | P1 | Phase 2 |
| `FR-014` | Moderators and Verified Community Representatives can publish localized Community Safety Warnings on high-severity hazards. | `BR-002`, `BR-012` | P1 | Phase 2 |

## Module 03 — Incident Intelligence (`FR-015` – `FR-021`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-015` | The system maintains separate entities for raw Citizen Reports (`DB-005`) and Consolidated Incidents (`DB-006`), supporting N:1 consolidation. | `BR-003` | P0 | Phase 1 |
| `FR-016` | AI agents automatically transcribe voice notes and translate/normalize Sinhala, Tamil, and English text for internal indexing while preserving originals. | `BR-001`, `BR-003` | P1 | Phase 2 |
| `FR-017` | AI agents classify incident sub-types and analyze uploaded road images for damage type and visible safety hazards (`SK-001`, `SK-002`). | `BR-003` | P1 | Phase 2 |
| `FR-018` | AI agents detect spatial + semantic duplicate reports and recommend merging into an existing Consolidated Incident (`SK-003`). | `BR-003` | P1 | Phase 2 |
| `FR-019` | AI agents estimate incident severity (Low, Medium, High, Critical) using structured rubric criteria (`SK-006`, `SK-011`). | `BR-003` | P1 | Phase 2 |
| `FR-020` | AI agents detect cross-incident relationships (e.g., blocked drain + adjacent road flooding) and link them in the Incident Intelligence Graph. | `BR-010` | P2 | Phase 4 |
| `FR-021` | AI agents identify proactive risk zones based on historical recurrence and seasonal patterns, clearly labeled as "Unconfirmed Risk Advisory". | `BR-010`, `BR-012` | P2 | Phase 4 |

## Module 04 — Geographic Intelligence (`FR-022` – `FR-026`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-022` | Every report is reverse-geocoded deterministically via PostGIS against Sri Lanka ADM1–ADM4 boundaries (Province, District, DSD, GND). | `BR-004` | P0 | Phase 1 |
| `FR-023` | The system snaps incident coordinates to the nearest OpenStreetMap road segment and extracts road name and OSM highway class. | `BR-004` | P1 | Phase 2 |
| `FR-024` | The system computes a Location Confidence Score based on GPS accuracy, EXIF/manual pin match, and road snapping distance. | `BR-004` | P1 | Phase 2 |
| `FR-025` | Spatial clustering groups nearby incidents along road corridors or administrative polygons for heatmap and pattern discovery. | `BR-010` | P2 | Phase 4 |
| `FR-026` | Administrative boundaries, road classifications, and jurisdiction rules are tenant/country-configurable without code changes. | `BR-004`, `BR-009` | P1 | Phase 1 |

## Module 05 — Authority Intelligence (`FR-027` – `FR-031`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-027` | The platform maintains a verified Authority Directory (`DB-013`) covering RDA, PRDAs, Municipal Councils, Urban Councils, and Pradeshiya Sabhas. | `BR-005` | P0 | Phase 1 |
| `FR-028` | Jurisdiction mapping rules (`DB-014`) determine the likely responsible authority from road class + ADM3/ADM4 boundary (`SK-005`). | `BR-004`, `BR-005` | P1 | Phase 3 |
| `FR-029` | AI agents generate a structured Incident Intelligence Dossier (PDF/JSON/Email draft) with evidence, chronology, and location (`SK-008`). | `BR-005` | P1 | Phase 3 |
| `FR-030` | Official correspondence to any authority requires explicit human approval (`HITL`) before dispatch or export (`BR-012`). | `BR-012` | P0 | Phase 3 |
| `FR-031` | The system tracks authority submission methods (email, manual portal reference, official letter) and response timestamps. | `BR-005`, `BR-006` | P1 | Phase 3 |

## Module 06 — Resolution Management (`FR-032` – `FR-036`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-032` | Incidents follow a strict state machine: `REPORTED` → `TRIAGED` → `VERIFIED` → `ASSIGNED_TO_AUTHORITY` → `IN_PROGRESS` → `PENDING_VERIFICATION` → `RESOLVED` (with `REOPENED` and `REJECTED`/`DUPLICATE`). | `BR-006` | P0 | Phase 1 |
| `FR-033` | Follow-up tasks and SLA reminders can be scheduled for unresponsive or stalled incidents. | `BR-006` | P1 | Phase 3 |
| `FR-034` | Resolution claims require post-repair photographic evidence; AI compares before/after images as supporting evidence (`SK-010`). | `BR-006`, `BR-012` | P1 | Phase 3 |
| `FR-035` | Incidents cannot transition to `RESOLVED` without human verification (Authority + Moderator/Community confirmation). | `BR-006`, `BR-012` | P0 | Phase 1 |
| `FR-036` | Citizens or moderators can reopen a `RESOLVED` incident with new evidence if the repair failed or was incomplete. | `BR-006` | P0 | Phase 1 |

## Module 07 — Government & Authority Dashboard (`FR-037` – `FR-040`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-037` | Authenticated Authority Representatives can view only incidents mapped to their authorized jurisdiction/organization. | `BR-005`, `BR-008` | P1 | Phase 3 |
| `FR-038` | Authority users can filter priority queues by severity, road class, DSD/GND, and age, and review aggregated evidence. | `BR-005` | P1 | Phase 3 |
| `FR-039` | Authority users can post official progress updates, upload repair evidence, and respond to citizen inquiries. | `BR-006` | P1 | Phase 3 |
| `FR-040` | Authority Administrators can manage their organization's representatives and view jurisdiction-level resolution analytics. | `BR-005` | P1 | Phase 3 |

## Module 08 — Administration & Governance (`FR-041` – `FR-045`)

| ID | Requirement | Business Ref | Priority | Phase |
| :--- | :--- | :--- | :--- | :--- |
| `FR-041` | Platform Admins can manage users, assign roles (`ROLE-01`–`ROLE-09`), and review Verified Community Representative applications. | `BR-014` | P0 | Phase 1 |
| `FR-042` | Platform Admins can configure Incident Categories and category-specific dynamic field schemas without code deployments. | `BR-009` | P1 | Phase 1 |
| `FR-043` | Platform Admins can manage Authority Directory entries, jurisdiction polygons, and road ownership overrides. | `BR-004`, `BR-005` | P0 | Phase 1 |
| `FR-044` | Super Admins can enable/disable AI agents, inspect Agent Skill registries, monitor MCP server health, and view LangGraph traces. | `BR-003`, `BR-014` | P1 | Phase 2 |
| `FR-045` | Moderators and Admins can process abuse flags, review immutable audit logs, and execute PDPA erasure requests. | `BR-008`, `BR-014` | P0 | Phase 1 |
