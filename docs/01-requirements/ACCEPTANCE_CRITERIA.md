# Acceptance Criteria

> **Rule:** Every critical requirement (`FR-001`–`FR-045`) and user story (`US-001`–`US-030`) must satisfy measurable, testable acceptance criteria before release.

---

## 1. Citizen Reporting & Resilience (`FR-001`–`FR-008`)

- **`AC-FR-001` (Auth):** Given a valid Sri Lankan mobile number (`+94...`), when the user requests an OTP, an SMS code is delivered within 30s; invalid OTPs lock after 5 attempts for 15 minutes.
- **`AC-FR-002` (Multilingual):** Switching language to `si` or `ta` updates 100% of navigation, form labels, status badges, and error messages without app restart.
- **`AC-FR-003` (Report Submission):** Submitting a report with a 4 MB photo compresses it client-side to ≤ 500 KB, strips non-essential personal EXIF tags (retaining/validating coordinates), and returns HTTP `201 Created` in < 800 ms (p95) even if AI workers are offline.
- **`AC-FR-005` (Offline Sync):** Creating 2 reports while in Airplane Mode stores them locally; restoring network syncs both exactly once using client-generated UUID idempotency keys.
- **`AC-FR-008` (PDPA Privacy):** Public `GET /api/v1/incidents/{id}` responses never contain `reporter_phone`, `reporter_email`, `reporter_name`, or exact user home coordinates.

## 2. Community & Anti-Manipulation (`FR-009`–`FR-014`)

- **`AC-FR-009` (Confirmation):** A user can confirm an incident only once; duplicate confirmation attempts return `409 Conflict`.
- **`AC-FR-010` (Duplicate Prevention):** Selecting a pin within 100m of an open incident surfaces a non-blocking "Is this the same issue?" drawer showing up to 3 nearby incidents before final submission.
- **`AC-FR-013` (No Popularity Voting):** Incident severity and priority ordering in queues cannot be altered solely by repeated upvotes from a single user or coordinated burst without physical evidence.

## 3. Agentic Intelligence & Geospatial (`FR-015`–`FR-026`)

- **`AC-FR-015` (Report vs Incident):** Merging 3 Citizen Reports into 1 Consolidated Incident preserves all 3 original `DB-005` records, links them to 1 `DB-006` record, and aggregates all evidence attachments.
- **`AC-FR-017` (Classification):** Given a clear daytime pothole photo and Sinhala/Tamil/English text, `AG-002` classifies the sub-category with ≥ 85% accuracy on the evaluation dataset.
- **`AC-FR-022` (PostGIS Reverse Geocode):** Given any coordinate inside Sri Lanka's land boundary, deterministic PostGIS lookup returns valid ADM1 (Province), ADM2 (District), ADM3 (DSD), and ADM4 (GND) P-codes in < 50 ms.

## 4. Authority, HITL & Resolution (`FR-027`–`FR-040`)

- **`AC-FR-030` (HITL Gate):** `AG-005` can create a dossier with status `DRAFT_PENDING_APPROVAL`, but cannot invoke email/external dispatch tools (`TOOL-017`+) without a signed `human_approval_id` from `ROLE-04`/`08`/`09`.
- **`AC-FR-035` (Resolution Gate):** Attempting to `PATCH` an incident to `RESOLVED` without at least one post-repair evidence record and human verification returns `422 Unprocessable Entity`.
- **`AC-FR-037` (Jurisdiction Isolation):** An Authority Representative for `ORG-A` requesting an incident assigned to `ORG-B` receives `403 Forbidden`.
