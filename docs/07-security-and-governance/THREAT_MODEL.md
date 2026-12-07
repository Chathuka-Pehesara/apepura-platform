# Threat Model (`THREAT-001` – `THREAT-012`)

| ID | Threat Scenario (STRIDE) | Impact | Mitigation Controls |
| :--- | :--- | :--- | :--- |
| `THREAT-001` | **Prompt Injection via Citizen Report Text** (*Tampering/Elevation*) | Attacker tries to make `AG-005` email an authority or falsify severity. | `SEC-011`, `SEC-012`, `SEC-013` (HITL gate blocks unapproved `TOOL-017`). |
| `THREAT-002` | **Coordinated Brigading / Fake Reports** (*Tampering*) | Group floods fake reports to manipulate priority. | No upvote-based priority (`BR-002`); rate limits (`SEC-007`); burst detection (`TOOL-012`). |
| `THREAT-003` | **Malicious File Upload (Polyglot/Malware)** (*Elevation*) | Attacker uploads infected file via presigned URL. | `SEC-014` (magic bytes + ClamAV quarantine + private bucket). |
| `THREAT-004` | **Cross-Jurisdiction Authority Snooping** (*Info Disclosure*) | Authority A reads Authority B's internal queue. | `SEC-003` ABAC `organization_id` enforcement + integration tests (`TC-026`). |
| `THREAT-005` | **Reporter PII / Home Location Leakage** (*Info Disclosure*) | Stalker infers reporter identity or home address. | `SEC-004`, EXIF strip (`ADR-010`), sensitive location fuzzing. |
| `THREAT-006` | **SSRF via External Research MCP** (*Info Disclosure*) | Agent tricked into fetching cloud metadata `169.254.169.254`. | `SEC-015` strict domain allowlist + private-IP egress block. |
| `THREAT-007` | **SMS OTP Flooding / Toll Fraud** (*DoS*) | Bot drains SMS credits via `/auth/otp/request`. | `SEC-007` strict per-IP & per-phone rate limits + CAPTCHA on web abuse. |
| `THREAT-008` | **AI Token Exhaustion Attack** (*DoS*) | Long/noisy inputs spike LLM costs. | `NFR-012` input length caps + per-incident token budgets. |
| `THREAT-009` | **Premature Incident Closure by Compromised Rep** (*Repudiation*) | Rep marks broken road `RESOLVED` without repair. | `FR-035` requires post-repair photo + independent verification. |
| `THREAT-010` | **EXIF Metadata GPS Spoofing** (*Tampering*) | Fake repair photo uploaded from another location. | `SK-010` checks scene consistency + moderator review. |
| `THREAT-011` | **Database SQL Injection** (*Tampering*) | Unauthorized data exfiltration. | `SEC-008` parameterized ORM + `SEC-012` no agent DB access. |
| `THREAT-012` | **Audit Log Tampering** (*Repudiation*) | Insider deletes evidence of improper state change. | `SEC-018` append-only DB role (no `UPDATE`/`DELETE` grants on `DB-025`). |
