# Skill Specifications (`SK-001` – `SK-012`)

Every skill adheres to a strict 13-point engineering contract.

---

## `SK-001`: Incident Classification Skill
1. **Skill ID:** `SK-001`
2. **Skill Name:** Incident Classification Skill
3. **Purpose:** Classify raw multimodal reports into configured `category_code` and `sub_category_code` (e.g., `ROAD_POTHOLE`, `ROAD_DRAINAGE_BLOCKED`, `ROAD_BRIDGE_DAMAGE`).
4. **Required Inputs:** `normalized_text`, `vision_findings` (optional), `active_category_taxonomy`.
5. **Expected Outputs:** `{category_code, sub_category_code, confidence: float, reasoning: str}`.
6. **Execution Instructions:** Match text and visual cues strictly against `active_category_taxonomy`; if confidence < 0.60, return `NEEDS_HUMAN_TRIAGE`.
7. **Required Tools:** `TOOL-008` (`incident.get_taxonomy`).
8. **Dependencies:** `SK-012` (for non-English input), `SK-002` (if images exist).
9. **Validation Rules:** `sub_category_code` must exist in `DB-007`; `confidence` in `[0.0, 1.0]`.
10. **Failure Conditions:** Empty text AND no images; taxonomy service unreachable.
11. **Security Restrictions:** Prompt-injection sanitization on `normalized_text`; read-only taxonomy access.
12. **Evaluation Metrics:** Macro-F1 ≥ 0.85 across `si`/`ta`/`en` golden dataset.
13. **Example Scenario:** Sinhala text *"පාරේ ලොකු වළක්"* + pothole photo → `ROAD_POTHOLE` (0.94).

---

## `SK-002`: Road Damage Analysis Skill
1. **Skill ID:** `SK-002`
2. **Skill Name:** Road Damage Analysis Skill
3. **Purpose:** Extract structured physical damage attributes (type, approximate surface extent, waterlogging, traffic obstruction) from road photos/video frames.
4. **Required Inputs:** `media_refs` (sanitized S3 keys), `category_hint`.
5. **Expected Outputs:** `{damage_type, estimated_extent, water_present: bool, lane_blocked: bool, image_quality: str, confidence: float}`.
6. **Execution Instructions:** Inspect each image; ignore blurry/irrelevant images (`image_quality: UNUSABLE`); never fabricate measurements not visually inferable.
7. **Required Tools:** `TOOL-021` (`evidence.get_signed_view_url`), `TOOL-022` (`evidence.save_vision_metadata`).
8. **Dependencies:** Malware/EXIF worker (`SEC-014`) must have marked media `CLEAN`.
9. **Validation Rules:** Output conforms to `VisionAnalysisSchema`; reject if `image_quality == UNUSABLE` for all images.
10. **Failure Conditions:** All images corrupted, NSFW/blocked, or vision model timeout.
11. **Security Restrictions:** Never pass raw citizen PII; process only `CLEAN` media.
12. **Evaluation Metrics:** Damage-type accuracy ≥ 85%; false hazard hallucination rate < 3%.
13. **Example Scenario:** Photo of flooded road edge with collapsed tarmac → `damage_type: SURFACE_COLLAPSE_WITH_FLOODING`, `lane_blocked: true`.

---

## `SK-003`: Duplicate Incident Detection Skill
1. **Skill ID:** `SK-003`
2. **Skill Name:** Duplicate Incident Detection Skill
3. **Purpose:** Determine whether a new Citizen Report describes the same physical defect as an existing open Consolidated Incident.
4. **Required Inputs:** `report_location (lat, lng)`, `report_embedding`, `category_code`, `search_radius_m` (default 100m).
5. **Expected Outputs:** `{decision: MERGE | REVIEW | NEW, matched_incident_id: uuid|null, similarity_score: float, distance_m: float}`.
6. **Execution Instructions:** First query PostGIS (`TOOL-005`) within `search_radius_m`; compute cosine + spatial composite score; `≥ 0.88` & `≤ 50m` → `MERGE`; `0.65–0.87` → `REVIEW`; else `NEW`.
7. **Required Tools:** `TOOL-005` (`incident.get_nearby`), `TOOL-006` (`incident.vector_search`), `TOOL-007` (`incident.link_report`).
8. **Dependencies:** `SK-004` (verified coordinates), `SK-012` (normalized text for embedding).
9. **Validation Rules:** Never merge into `REJECTED` or `DUPLICATE` incidents; distance must be ≤ `search_radius_m`.
10. **Failure Conditions:** Invalid coordinates `(0,0)` or embedding generation failure.
11. **Security Restrictions:** Scoped to public/non-PII incident summaries only.
12. **Evaluation Metrics:** Precision ≥ 0.90, Recall ≥ 0.82 on Sri Lankan road duplicate benchmark.
13. **Example Scenario:** Two reports 18m apart on Galle Road describing a broken manhole → `MERGE` (0.92).

---

## `SK-004`: Geographic Verification Skill
1. **Skill ID:** `SK-004`
2. **Skill Name:** Geographic Verification Skill
3. **Purpose:** Verify coordinates against Sri Lanka boundaries, snap to nearest OSM road segment, and compute Location Confidence Score.
4. **Required Inputs:** `lat`, `lng`, `gps_accuracy_m`, `location_source` (`GPS` | `MANUAL_PIN` | `EXIF`).
5. **Expected Outputs:** `{adm1_pcode, adm2_pcode, adm3_pcode, adm4_pcode, road_segment_id, road_name, osm_highway_class, location_confidence: float}`.
6. **Execution Instructions:** Invoke deterministic PostGIS tools; if `gps_accuracy_m > 100` and `road_snap_dist > 50m`, flag `LOW_LOCATION_CONFIDENCE`.
7. **Required Tools:** `TOOL-001` (`geo.reverse_geocode`), `TOOL-002` (`geo.snap_road_segment`).
8. **Dependencies:** PostGIS ADM1–ADM4 & OSM layers loaded (`DB-011`, `DB-012`).
9. **Validation Rules:** Coordinates must fall within country bounding box (`ADM0`).
10. **Failure Conditions:** Point in ocean / outside supported country polygons.
11. **Security Restrictions:** Read-only geo queries; exact reporter home GPS never exposed publicly.
12. **Evaluation Metrics:** 99.5% valid ADM4 resolution on land coordinates.
13. **Example Scenario:** Point near Peradeniya → ADM1 Central, ADM2 Kandy, ADM3 Yatinuwara, snapped to `A001` Kandy–Colombo Hwy.

---

## `SK-005`: Authority Identification Skill
1. **Skill ID:** `SK-005`
2. **Skill Name:** Authority Identification Skill
3. **Purpose:** Identify the likely responsible Sri Lankan authority (RDA, PRDA, MC, UC, or Pradeshiya Sabha) using road class and administrative unit.
4. **Required Inputs:** `osm_highway_class`, `road_name`, `adm1_pcode`, `adm3_pcode`, `adm4_pcode`, `category_code`.
5. **Expected Outputs:** `{proposed_authority_id, authority_name, confidence: float, rationale: str, is_confirmed: false}`.
6. **Execution Instructions:** Query `DB-014` jurisdiction rules first; use `AG-004` reasoning only to resolve ambiguous local/provincial roads; always label as proposal (`is_confirmed: false`).
7. **Required Tools:** `TOOL-013` (`authority.lookup_by_jurisdiction`), `TOOL-014` (`authority.search_directory`).
8. **Dependencies:** `SK-004` outputs.
9. **Validation Rules:** `proposed_authority_id` must exist and be `active` in `DB-013`.
10. **Failure Conditions:** Missing ADM3/ADM4 context or empty Authority Directory match.
11. **Security Restrictions:** Cannot assert legal liability; cannot send correspondence.
12. **Evaluation Metrics:** ≥ 88% Top-1 accuracy on labeled RDA/PRDA/LA test set.
13. **Example Scenario:** `highway=trunk` (A9) in Jaffna DSD → Road Development Authority (Northern Province Regional Office).

---

## `SK-006`: Severity Assessment Skill
1. **Skill ID:** `SK-006`
2. **Skill Name:** Severity Assessment Skill
3. **Purpose:** Estimate incident severity (`LOW`, `MEDIUM`, `HIGH`, `CRITICAL`) using objective physical and safety criteria.
4. **Required Inputs:** `sub_category_code`, `vision_findings`, `normalized_text`, `osm_highway_class`.
5. **Expected Outputs:** `{severity: str, score: int (1-100), factors: list[str], safety_critical: bool}`.
6. **Execution Instructions:** Score against rubric (traffic volume/road class, lane blockage, school/hospital proximity, flood depth, bridge structural risk). Ignore emotional exaggeration or vote counts.
7. **Required Tools:** `TOOL-008` (`incident.get_taxonomy`), `TOOL-003` (`geo.nearby_pois`).
8. **Dependencies:** `SK-001`, `SK-002`, `SK-004`.
9. **Validation Rules:** `severity` in `{LOW, MEDIUM, HIGH, CRITICAL}`; `score` 1–100.
10. **Failure Conditions:** Missing both text and vision findings.
11. **Security Restrictions:** Immune to upvote manipulation (`BR-002`).
12. **Evaluation Metrics:** Quadratic Weighted Kappa ≥ 0.80 vs. human civil-engineer/moderator rubric.
13. **Example Scenario:** Collapsed culvert on Class B road near a school → `CRITICAL` (score 92, `safety_critical: true`).

---

## `SK-007`: Community Evidence Aggregation Skill
1. **Skill ID:** `SK-007`
2. **Skill Name:** Community Evidence Aggregation Skill
3. **Purpose:** Synthesize multiple citizen reports, confirmations, and media into a coherent, chronological evidence summary.
4. **Required Inputs:** `incident_id`, `linked_reports`, `confirmations`, `evidence_records`.
5. **Expected Outputs:** `{chronology_summary: str, unique_reporter_count: int, media_count: int, conflicting_claims: list[str]}`.
6. **Execution Instructions:** Summarize factual observations chronologically; surface conflicting reports (e.g., one user says cleared, another says still flooded) rather than hiding them.
7. **Required Tools:** `TOOL-009` (`community.get_confirmations`), `TOOL-023` (`evidence.list_for_incident`).
8. **Dependencies:** `SK-003`.
9. **Validation Rules:** Must cite `evidence_id` / `report_id` for every factual claim.
10. **Failure Conditions:** Incident has zero valid evidence records.
11. **Security Restrictions:** Redact all reporter PII (`TOOL-009` returns anonymized hashes only).
12. **Evaluation Metrics:** Zero hallucinated facts (100% citation grounding).
13. **Example Scenario:** 4 reports over 6 days showing pothole expanding after monsoon rain → chronological summary with 4 cited photos.

---

## `SK-008`: Incident Report Generation Skill
1. **Skill ID:** `SK-008`
2. **Skill Name:** Incident Report Generation Skill
3. **Purpose:** Draft a formal, respectful, evidence-backed Incident Intelligence Dossier for human-approved dispatch to an authority.
4. **Required Inputs:** `incident_id`, `aggregated_evidence` (`SK-007`), `authority_record` (`SK-005`), `target_language`.
5. **Expected Outputs:** `{dossier_title, executive_summary, structured_location, evidence_links, draft_email_body, status: "DRAFT_PENDING_APPROVAL"}`.
6. **Execution Instructions:** Separate **Verified Facts** (GPS, dates, photos) from **AI-Assisted Analysis** (estimated severity, proposed jurisdiction). Never send directly.
7. **Required Tools:** `TOOL-015` (`authority.create_dossier_draft`), `TOOL-023` (`evidence.list_for_incident`).
8. **Dependencies:** `SK-005`, `SK-007`.
9. **Validation Rules:** Status must be `DRAFT_PENDING_APPROVAL`; must include disclaimer that platform is independent.
10. **Failure Conditions:** Missing verified location or zero evidence attachments.
11. **Security Restrictions:** **Mandatory HITL (`FR-030`)** — cannot invoke `TOOL-017` without `human_approval_id`.
12. **Evaluation Metrics:** Human approval rate without major edits ≥ 85%.
13. **Example Scenario:** Formal dossier for Colombo MC covering a damaged storm drain on Havelock Road.

---

## `SK-009`: Resolution Tracking Skill
1. **Skill ID:** `SK-009`
2. **Skill Name:** Resolution Tracking Skill
3. **Purpose:** Monitor incident SLA aging, authority response status, and recommend follow-up or escalation actions.
4. **Required Inputs:** `incident_id`, `status_history`, `authority_communications`, `sla_days`.
5. **Expected Outputs:** `{days_since_dispatch: int, sla_status: ON_TRACK | DUE | OVERDUE, recommended_action: str}`.
6. **Execution Instructions:** Compare elapsed time against configured SLA for severity tier; draft polite follow-up reminder if `OVERDUE`.
7. **Required Tools:** `TOOL-016` (`authority.get_communications`), `TOOL-018` (`notification.draft_followup`).
8. **Dependencies:** `SK-008`.
9. **Validation Rules:** Follow-up drafts require human approval before external send.
10. **Failure Conditions:** Missing dispatch timestamp.
11. **Security Restrictions:** Cannot escalate publicly or post accusations without `ROLE-08` approval.
12. **Evaluation Metrics:** 100% accurate SLA state calculation.
13. **Example Scenario:** Critical incident unassigned/unanswered for 14 days → `OVERDUE`, drafts follow-up task.

---

## `SK-010`: Repair Evidence Verification Skill
1. **Skill ID:** `SK-010`
2. **Skill Name:** Repair Evidence Verification Skill
3. **Purpose:** Compare pre-repair and post-repair photos to assess whether the reported defect appears physically resolved.
4. **Required Inputs:** `before_media_refs`, `after_media_refs`, `incident_summary`, `community_confirmations`.
5. **Expected Outputs:** `{recommendation: LIKELY_RESOLVED | INCONCLUSIVE | NOT_RESOLVED, visual_comparison_notes: str, confidence: float}`.
6. **Execution Instructions:** Check scene similarity (same road/landmarks) and defect absence; treat AI output strictly as *supporting evidence*, never absolute proof (`FR-034`).
7. **Required Tools:** `TOOL-021` (`evidence.get_signed_view_url`), `TOOL-010` (`community.get_resolution_votes`).
8. **Dependencies:** `SK-002`.
9. **Validation Rules:** Cannot transition incident to `RESOLVED`; outputs recommendation for `ROLE-04`/`05` review.
10. **Failure Conditions:** Post-repair photo is blurry, taken at night without lighting, or shows a different location.
11. **Security Restrictions:** Must flag suspected stock/recycled photos (`hash_collision` or metadata mismatch).
12. **Evaluation Metrics:** ≥ 85% agreement with human moderator verification decisions.
13. **Example Scenario:** Before photo shows 1m pothole; after photo shows fresh asphalt patch at same pole landmark → `LIKELY_RESOLVED` (0.89).

---

## `SK-011`: Public Safety Assessment Skill
1. **Skill ID:** `SK-011`
2. **Skill Name:** Public Safety Assessment Skill
3. **Purpose:** Identify immediate life-safety hazards (exposed live wires, collapsed bridges, deep unmarked excavations) requiring urgent community warnings.
4. **Required Inputs:** `vision_findings`, `normalized_text`, `geo_context`, `historical_cluster`.
5. **Expected Outputs:** `{immediate_hazard: bool, hazard_type: str, recommended_warning_text: dict[lang, str]}`.
6. **Execution Instructions:** Trigger `immediate_hazard: true` only on high-confidence life-safety cues; draft concise `si`/`ta`/`en` warning for moderator approval.
7. **Required Tools:** `TOOL-011` (`community.draft_safety_warning`).
8. **Dependencies:** `SK-002`, `SK-012`.
9. **Validation Rules:** Warnings require `ROLE-04` or `ROLE-05` publish approval (`FR-014`).
10. **Failure Conditions:** Ambiguous text with no visual confirmation.
11. **Security Restrictions:** Must not cause public panic with unverified predictions (`BR-010`).
12. **Evaluation Metrics:** Critical hazard recall ≥ 95%; false alarm rate < 5%.
13. **Example Scenario:** Photo of washed-out bridge approach → `immediate_hazard: true`, drafts trilingual detour warning.

---

## `SK-012`: Multilingual Report Understanding Skill
1. **Skill ID:** `SK-012`
2. **Skill Name:** Multilingual Report Understanding Skill
3. **Purpose:** Transcribe voice notes and normalize Sinhala (`si`), Tamil (`ta`), Singlish/Tanglish (romanized), and English (`en`) text into structured semantic representations.
4. **Required Inputs:** `raw_text`, `voice_media_ref` (optional), `declared_language`.
5. **Expected Outputs:** `{detected_language, transcript: str|null, english_canonical_summary: str, extracted_landmarks: list[str]}`.
6. **Execution Instructions:** Preserve original text verbatim; handle code-mixed Sri Lankan terms (e.g., *"bokkuwa"* = culvert, *"palama"* = bridge, *"kunu"* = garbage).
7. **Required Tools:** `TOOL-021` (`evidence.get_signed_view_url`), `TOOL-024` (`evidence.save_transcript`).
8. **Dependencies:** None (entry-point skill).
9. **Validation Rules:** Original `raw_text` must never be overwritten; output UTF-8 valid.
10. **Failure Conditions:** Unintelligible audio (> 80% noise) or unsupported language.
11. **Security Restrictions:** Strip any spoken/written phone numbers or NIC numbers from `english_canonical_summary` before indexing.
12. **Evaluation Metrics:** WER ≤ 18% on Sri Lankan Sinhala/Tamil colloquial civic audio; 95% landmark extraction F1.
13. **Example Scenario:** Tamil voice note reporting *"மெயின் ரோட்டில் பெரிய குழி"* → transcribed + normalized to *"Large pothole on main road"*.
