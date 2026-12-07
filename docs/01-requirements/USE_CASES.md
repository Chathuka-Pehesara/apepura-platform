# Use Cases (`UC-001` – `UC-018`)

| ID | Use Case Name | Primary Actor(s) | Preconditions | Main Flow Summary | Related FRs |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `UC-001` | Register & Authenticate Citizen | Guest Visitor (`ROLE-01`) | Valid phone or email | User selects SI/TA/EN, verifies OTP, receives JWT, profile created. | `FR-001`, `FR-002` |
| `UC-002` | Submit Road Incident Report (Online) | Registered Citizen (`ROLE-02`) | Authenticated | Capture photo/voice, confirm GPS/map pin, check nearby duplicates, submit; API persists `DB-005` & queues AI job. | `FR-003`, `FR-004`, `FR-010` |
| `UC-003` | Draft & Sync Offline Report | Registered Citizen (`ROLE-02`) | Mobile app installed | User drafts report offline; app stores encrypted local draft with idempotency key and syncs when online. | `FR-005` |
| `UC-004` | Explore Nearby Incidents on Map | Guest / Citizen (`ROLE-01`/`02`) | None | User pans MapLibre map; backend executes PostGIS bbox query returning anonymized incident pins. | `FR-006` |
| `UC-005` | Confirm Existing Incident & Add Evidence | Registered Citizen (`ROLE-02`) | Authenticated | User selects open incident, taps "Confirm Still Present", uploads new photo; Evidence Reliability updates. | `FR-009`, `FR-011`, `FR-013` |
| `UC-006` | Automated Multimodal Intake & Triage | AI Agents (`AG-001`, `AG-002`) | New report `DB-005` | Agent transcribes voice, analyzes photo (`SK-002`), classifies road issue (`SK-001`), estimates severity (`SK-006`). | `FR-016`, `FR-017`, `FR-019` |
| `UC-007` | Automated Duplicate Detection & Merge | AI Agent (`AG-003`), Moderator (`ROLE-04`) | Triaged report | Agent queries PostGIS (100m) + pgvector similarity (`SK-003`). High-confidence match links to `DB-006`; borderline queued for moderator. | `FR-015`, `FR-018` |
| `UC-008` | Reverse Geocode & Road Snapping | Deterministic Service + `AG-003` | Report coordinates | PostGIS joins ADM1–ADM4 polygons (`FR-022`); OSM road snapping extracts road name/class (`FR-023`). | `FR-022`, `FR-023`, `FR-024` |
| `UC-009` | Identify Likely Responsible Authority | AI Agent (`AG-004`) | Road class + ADM3/4 | Agent evaluates jurisdiction rules (`SK-005`) against `DB-013`/`DB-014` and outputs ranked authority recommendation. | `FR-027`, `FR-028` |
| `UC-010` | Generate & Approve Official Dossier (HITL) | AI Agent (`AG-005`), Support/Mod (`ROLE-04`/`08`) | Verified incident | Agent drafts dossier (`SK-008`). Human reviews facts vs. AI inference, approves, and dispatches/exports. | `FR-029`, `FR-030`, `FR-031` |
| `UC-011` | Authority Triage & Progress Update | Authority Rep (`ROLE-06`) | Authenticated + Jurisdiction | Rep views assigned queue, inspects evidence, updates status to `IN_PROGRESS`, posts ETA note. | `FR-037`, `FR-038`, `FR-039` |
| `UC-012` | Submit & Verify Resolution Evidence | Authority Rep (`ROLE-06`), `AG-006`, Mod (`ROLE-04`) | Incident `IN_PROGRESS` | Post-repair photo uploaded; `AG-006` compares before/after (`SK-010`); Moderator + Community confirm before `RESOLVED`. | `FR-034`, `FR-035` |
| `UC-013` | Reopen Prematurely Closed Incident | Citizen (`ROLE-02`), Moderator (`ROLE-04`) | Incident `RESOLVED` | Citizen uploads photo showing unresolved hazard; Moderator approves transition to `REOPENED`. | `FR-036` |
| `UC-014` | Moderate Abusive Content | Moderator (`ROLE-04`) | Flagged comment/media | Moderator reviews flagged item, hides content, issues warning/strike, logs audit event. | `FR-012`, `FR-045` |
| `UC-015` | Discover Cross-Incident Drainage/Flood Pattern | AI Agent (`AG-007`) | Scheduled batch | Agent analyzes spatial/temporal clusters (`SK-007`), links drainage & flood incidents in Knowledge Graph. | `FR-020`, `FR-025` |
| `UC-016` | Publish Proactive Risk Advisory | AI Agent (`AG-007`), Admin (`ROLE-08`) | Historical recurrence | Agent flags high-risk corridor (`SK-011`); human reviews and publishes labeled "Unconfirmed Risk Advisory". | `FR-021`, `FR-014` |
| `UC-017` | Execute PDPA Data Export or Erasure | Citizen (`ROLE-02`), Support (`ROLE-08`) | Verified user request | User requests export/erasure; system anonymizes PII while preserving anonymized civic evidence. | `FR-008`, `FR-045` |
| `UC-018` | Configure New Issue Category | Super Admin (`ROLE-09`) | Authenticated | Admin defines new category schema (e.g., Streetlights) and registers Skill/Authority mapping. | `FR-042`, `FR-044` |
