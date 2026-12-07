# Risk Register (`RISK-001` – `RISK-015`)

| ID | Risk Description | Likelihood | Impact | Mitigation Strategy |
| :--- | :--- | :---: | :---: | :--- |
| `RISK-001` | **Authority Non-Cooperation / Ignored Dossiers** | High | High | Launch independently; deliver value to citizens first; keep dossiers respectful and zero-spam (`STAKEHOLDER_ANALYSIS.md`). |
| `RISK-002` | **Inaccurate Local vs. Provincial Road Ownership in OSM** | High | Medium | Label AI routing as *Proposed*; allow Moderator/Admin overrides in `DB-012`/`DB-014` (`PROBLEM_STATEMENT.md`). |
| `RISK-003` | **LLM Provider Outage or Rate-Limit Exhaustion** | Medium | High | AI-independent MVP (`BR-007`), multi-provider routing, and per-incident token caps (`NFR-012`). |
| `RISK-004` | **Sinhala/Tamil Colloquial Voice/Text Misclassification** | Medium | Medium | Preserve original text, build Sri Lankan golden eval set (`TASK-041`), route low-confidence (< 0.60) to human triage. |
| `RISK-005` | **Coordinated Spam / Political Brigading** | Medium | High | No popularity voting (`ADR-007`), Redis rate limits (`SEC-007`), burst detection (`TOOL-012`). |
| `RISK-006` | **Prompt Injection Leading to Unauthorized Dispatch** | Medium | Critical | `SEC-011` delimiters + `SEC-013` HITL cryptographic gate on `TOOL-017`. |
| `RISK-007` | **Citizen PII / Home Location Leakage** | Low | Critical | `SEC-004` PII separation, EXIF scrubbing (`ADR-010`), PDPA erasure (`TASK-014`). |
| `RISK-008` | **Premature Closure Without Real Repair** | Medium | High | `FR-035` state machine blocks `RESOLVED` without post-repair photo + human verification. |
| `RISK-009` | **High Cloud Media Storage & Egress Costs** | Medium | Medium | Client-side compression ≤ 500 KB (`NFR-005`) and S3/R2 lifecycle policies. |
| `RISK-010` | **Malicious File Upload via Presigned S3 URLs** | Medium | High | `TASK-018` ClamAV + magic-byte worker quarantines before `MCP-006` access. |
| `RISK-011` | **Defamation / Naming Private Individuals in Reports** | Medium | Medium | Content moderation guidelines, pre-screen filters, rapid takedown (`CONTENT_MODERATION.md`). |
| `RISK-012` | **Low-End Android Device / Poor 3G Connectivity** | High | Medium | Offline SQLite drafts (`TASK-028`), compressed images, lightweight UI. |
| `RISK-013` | **PDPA Regulatory Non-Compliance** | Low | High | Privacy-by-design, `si`/`ta`/`en` consent, 30-day export/erasure (`PRIVACY_POLICY_REQUIREMENTS.md`). |
| `RISK-014` | **AI Hallucinating Severity or Fake Evidence Citations** | Medium | High | Pydantic structured outputs, mandatory `evidence_id` grounding, HITL review (`AI_SAFETY_AND_GUARDRAILS.md`). |
| `RISK-015` | **Scope Creep into Non-Road Categories Before MVP** | Medium | Medium | Strict Phase 1–3 focus on Roads; non-road domains gated to Phase 5 (`EXPANSION_ARCHITECTURE.md`). |
