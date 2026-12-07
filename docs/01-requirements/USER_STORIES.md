# User Stories (`US-001` – `US-030`)

| ID | Role | User Story | Priority | Linked FRs |
| :--- | :--- | :--- | :--- | :--- |
| `US-001` | Citizen | As a citizen, I want to switch the app to Sinhala, Tamil, or English so I can report issues in my native language. | P0 | `FR-002` |
| `US-002` | Citizen | As a citizen, I want to register quickly using my mobile phone OTP so I don't have to remember complex passwords. | P0 | `FR-001` |
| `US-003` | Citizen | As a citizen, I want to report a pothole in under 60 seconds with a photo and automatic GPS pin so I can submit safely on the go. | P0 | `FR-003` |
| `US-004` | Citizen | As a citizen, I want to drag the map pin manually if my GPS is inaccurate so the authority gets the exact location. | P0 | `FR-003` |
| `US-005` | Citizen | As a citizen, I want to record a 30-second voice note instead of typing so reporting is easy even if I struggle with text input. | P1 | `FR-004` |
| `US-006` | Citizen | As a commuter in a low-signal area, I want to save a report offline and have it upload automatically later. | P1 | `FR-005` |
| `US-007` | Guest | As a guest visitor, I want to view a map of reported road hazards near me so I can avoid dangerous routes. | P0 | `FR-006` |
| `US-008` | Citizen | As a citizen, I want to see if someone already reported the same pothole before I submit, so I can just add my confirmation. | P0 | `FR-010`, `FR-009` |
| `US-009` | Citizen | As a citizen, I want to upload a new photo to an existing incident showing it has worsened after rain. | P0 | `FR-011` |
| `US-010` | Citizen | As a citizen, I want to receive notifications when my reported incident changes status or is verified as fixed. | P0 | `FR-007` |
| `US-011` | Citizen | As a privacy-conscious citizen, I want my phone number and exact home location hidden from the public map. | P0 | `FR-008` |
| `US-012` | Citizen | As a citizen, I want to request deletion of my personal data under Sri Lanka's PDPA. | P0 | `FR-008` |
| `US-013` | Contributor | As a community contributor, I want to flag a report as a duplicate of an existing incident so the map stays clean. | P1 | `FR-015`, `FR-018` |
| `US-014` | Moderator | As a moderator, I want to review flagged comments and hide hate speech or spam while keeping an audit trail. | P0 | `FR-012`, `FR-045` |
| `US-015` | Moderator | As a moderator, I want to see AI-suggested duplicate merges with confidence scores so I can approve or reject them quickly. | P1 | `FR-018` |
| `US-016` | Ver. Rep | As a verified community representative, I want to post a safety warning on a collapsed culvert so local residents stay alert. | P1 | `FR-014` |
| `US-017` | Citizen | As a citizen, I want to see an objective evidence reliability indicator instead of upvote counts so critical hazards aren't buried. | P1 | `FR-013` |
| `US-018` | Authority Rep | As an authority representative, I want to see only incidents within my Municipal Council or RDA division so I'm not overwhelmed. | P1 | `FR-037` |
| `US-019` | Authority Rep | As an authority representative, I want to filter incidents by severity, road class, and age so my crew can prioritize repairs. | P1 | `FR-038` |
| `US-020` | Authority Rep | As an authority representative, I want to upload a post-repair photo and mark an issue as `PENDING_VERIFICATION`. | P1 | `FR-039`, `FR-034` |
| `US-021` | Authority Admin | As an authority administrator, I want to add or deactivate staff accounts for my organization without contacting platform support. | P1 | `FR-040` |
| `US-022` | Support Admin | As a support admin, I want to review AI-generated incident dossiers and approve them before sending to an authority's official email. | P0 | `FR-030` |
| `US-023` | Support Admin | As a support admin, I want to update an authority's contact email or jurisdiction boundary when local officials change. | P0 | `FR-043` |
| `US-024` | Citizen | As a citizen, I want to reopen an incident if it was marked resolved but the road is still broken. | P0 | `FR-036` |
| `US-025` | Super Admin | As a super admin, I want to disable an AI agent or switch to fallback mode during an LLM outage without breaking citizen reporting. | P0 | `FR-044` |
| `US-026` | Super Admin | As a super admin, I want to inspect LangGraph execution traces and token costs for any agent run. | P1 | `FR-044` |
| `US-027` | Super Admin | As a super admin, I want to add a new incident category (e.g., Streetlights) via configuration without redeploying the backend. | P1 | `FR-042` |
| `US-028` | Authority Admin | As an authority admin, I want to view resolution time analytics and recurring hotspots in my jurisdiction. | P2 | `FR-040` |
| `US-029` | Citizen | As a citizen, I want to see if flooding on my street is linked to a blocked drain nearby. | P2 | `FR-020` |
| `US-030` | Support Admin | As a support admin, I want to track follow-up reminders for incidents that have had no authority response for 14 days. | P1 | `FR-033` |
