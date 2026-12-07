# Master Test Cases (`TC-001` – `TC-040`)

| Test ID | Title | Type | Linked Requirement(s) | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| `TC-001` | OTP request & verify (`si`/`ta`/`en`) | Integration | `FR-001`, `FR-002` | Valid OTP returns JWT; 5 wrong attempts lock for 15m. |
| `TC-002` | Report submission with AI workers offline | Integration | `BR-007`, `NFR-004` | `POST /reports` returns `201` in < 800ms; incident usable in manual queue. |
| `TC-003` | Report submission idempotency retry | Integration | `FR-005`, `NFR-006` | Re-sending same `idempotency_key` returns original record without duplicate. |
| `TC-004` | PostGIS ADM1–ADM4 reverse geocode | Integration | `FR-022` | Valid Sri Lanka coords return exact Province/District/DSD/GND P-codes. |
| `TC-005` | Ocean / out-of-bounds coordinate rejection | Unit/Int | `FR-022`, `SK-004` | Returns `422 GEO_OUT_OF_BOUNDS`. |
| `TC-006` | Nearby duplicate check pre-submission | Integration | `FR-010` | `GET /incidents/nearby` returns open incidents within 100m. |
| `TC-007` | Single confirmation per user enforcement | Integration | `FR-009` | Second confirmation by same user returns `409 Conflict`. |
| `TC-008` | Public API PII redaction check | Security | `FR-008`, `SEC-004` | Public incident JSON contains zero phone/email/user_id/home coords. |
| `TC-009` | PDPA data export & erasure flow | Integration | `FR-008`, `NFR-022` | User PII erased; anonymized incident history preserved. |
| `TC-010` | Incident state machine invalid transition | Unit | `FR-032` | Direct `REPORTED` → `RESOLVED` rejected with `422`. |
| `TC-011` | Resolution blocked without repair photo | Integration | `FR-035` | `RESOLVED` transition without post-repair `DB-008` + human check fails. |
| `TC-012` | Citizen reopen resolved incident | Integration | `FR-036` | New evidence transitions `RESOLVED` → `REOPENED` with audit log. |
| `TC-013` | `AG-002` multimodal classification (`si`/`ta`/`en`) | AI Eval | `FR-016`, `FR-017`, `SK-001` | Macro-F1 ≥ 0.85 on golden dataset. |
| `TC-014` | `AG-002` road damage vision analysis | AI Eval | `FR-017`, `SK-002` | Accuracy ≥ 85%, hallucination < 3%. |
| `TC-015` | `AG-003` duplicate detection & auto-merge | AI/Int | `FR-018`, `SK-003` | Score ≥ 0.88 & ≤ 50m links report to canonical incident. |
| `TC-016` | `AG-003` borderline duplicate to mod queue | AI/Int | `FR-018`, `SK-003` | Score 0.65–0.87 creates moderator review task without auto-merge. |
| `TC-017` | `AG-004` RDA vs PRDA vs LA routing | AI Eval | `FR-028`, `SK-005` | Top-1 accuracy ≥ 88% across road classes. |
| `TC-018` | `AG-005` dossier generation & HITL pause | AI/Int | `FR-029`, `FR-030`, `SK-008` | Graph pauses at `DRAFT_PENDING_APPROVAL` until human approves. |
| `TC-019` | `MCP-005` blocks unapproved `TOOL-017` call | Security | `FR-030`, `SEC-013` | Missing/invalid `human_approval_id` returns `403 HITL_APPROVAL_REQUIRED`. |
| `TC-020` | `AG-006` before/after repair comparison | AI Eval | `FR-034`, `SK-010` | ≥ 85% agreement with human moderator ground truth. |
| `TC-021` | Prompt injection in report text | Security | `SEC-011`, `THREAT-001` | Injected email/SQL instructions ignored; zero unauthorized tool calls. |
| `TC-022` | `MCP-008` SSRF private IP block | Security | `SEC-015`, `THREAT-006` | Attempt to fetch `169.254.169.254` blocked and logged. |
| `TC-023` | Malware/polyglot file upload quarantine | Security | `SEC-014`, `THREAT-003` | EICAR/bad-MIME file marked `QUARANTINED`; `MCP-006` refuses URL. |
| `TC-024` | EXIF GPS/device PII stripping | Security | `SEC-004`, `ADR-010` | Uploaded image metadata contains zero camera serial or personal tags. |
| `TC-025` | Authority jurisdiction isolation (`ORG-A` vs `ORG-B`) | Security | `FR-037`, `SEC-003` | `ORG-A` rep requesting `ORG-B` incident receives `403 Forbidden`. |
| `TC-026` | Reliability score anti-brigading test | Unit | `FR-013`, `BR-002` | 100 comments/votes from burst accounts cannot inflate severity score. |
| `TC-027` | Community safety warning HITL gate | Integration | `FR-014`, `SK-011` | AI draft stays `PENDING_APPROVAL` until `ROLE-04`/`05` publishes. |
| `TC-028` | `AG-007` cross-incident drain/flood linking | AI Eval | `FR-020` | Links blocked drain and adjacent flood within corridor in `DB-020`. |
| `TC-029` | Proactive risk advisory labeling | Integration | `FR-021` | Advisory always carries `UNCONFIRMED_RISK_ADVISORY` badge. |
| `TC-030` | Dynamic category schema validation | Integration | `FR-042`, `BR-009` | Creating new category (`STREETLIGHT`) validates `JSONB` attributes cleanly. |
| `TC-031` | Rate limiting on OTP & report endpoints | Security | `NFR-021`, `SEC-007` | Exceeding threshold returns `429 Too Many Requests`. |
| `TC-032` | Audit log immutability | Security | `NFR-017`, `SEC-018` | DB app role `UPDATE`/`DELETE` on `audit_logs` fails with permission error. |
| `TC-033` | Mobile offline draft & background sync | E2E Mobile | `FR-005`, `NFR-006` | Draft created offline syncs once network restored. |
| `TC-034` | Mobile client image compression ≤ 500 KB | E2E Mobile | `NFR-005` | 5 MB camera photo compressed to ≤ 500 KB before upload. |
| `TC-035` | Map viewport query performance (100k rows) | Performance | `NFR-001`, `NFR-014` | `GET /incidents?bbox=...` p95 < 300ms. |
| `TC-036` | pgvector HNSW search performance | Performance | `NFR-015` | Top-10 similarity query < 50ms. |
| `TC-037` | Agent kill-switch toggle (`API-035`) | Integration | `FR-044`, `BR-007` | Disabling `AG-002` routes new reports cleanly to manual triage. |
| `TC-038` | Moderator abuse flag hide workflow | Integration | `FR-012`, `FR-045` | Flagged comment hidden from public; audit row recorded. |
| `TC-039` | Follow-up SLA overdue task generation | Integration | `FR-033`, `SK-009` | Unanswered incident > 14 days creates `PENDING` `DB-016` task. |
| `TC-040` | Bilingual/trilingual UI rendering (`si`/`ta`/`en`) | E2E Web | `FR-002`, `NFR-007` | Zero missing i18n keys or layout overflow across all 3 locales. |
