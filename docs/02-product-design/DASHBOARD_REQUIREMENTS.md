# Dashboard Requirements

---

## 1. Authority Dashboard (`Module 07`, `ROLE-06` & `ROLE-07`)

- **Jurisdiction-Scoped Map & Queue:** Displays only incidents mapped to the user's `organization_id` / `jurisdiction_ids` (`FR-037`).
- **Priority Queue Filters:** Filter by Severity (`Critical`, `High`, `Medium`, `Low`), Road Class (`E`, `A`, `B`, `C`, `D`, `R`), Administrative Unit (DSD/GND), Status, and Days Open (`FR-038`).
- **Incident Dossier View:** Displays consolidated timeline, original + community photos, road segment name, coordinates, and Evidence Reliability Score. **Zero citizen PII is displayed.**
- **Action Panel:** Acknowledge (`IN_PROGRESS`), post public status update, upload post-repair evidence (`PENDING_VERIFICATION`), or flag "Not Our Jurisdiction" (routes back to Support Admin for re-triage).
- **Operational Analytics (`ROLE-07`):** Mean Time to Acknowledge (MTTA), Mean Time to Repair (MTTR), recurring hotspot map, and backlog aging.

---

## 2. Administration & Governance Console (`Module 08`, `ROLE-04`, `ROLE-08`, `ROLE-09`)

- **Moderation Queue:** Flagged comments/media, borderline AI duplicate merge suggestions, and resolution verification requests.
- **HITL Approval Queue:** Pending AI-generated Authority Dossiers (`AG-005`) awaiting human sign-off before dispatch (`FR-030`).
- **Authority & Geo Management:** CRUD for Authority Directory (`DB-013`), jurisdiction rules (`DB-014`), and OSM/ADM boundary sync status.
- **AI & MCP Operations (`ROLE-09`):** Toggle individual agents/skills, inspect LangGraph run logs, view token spend/latency, and check MCP server health.
- **Audit & PDPA Center (`ROLE-08`, `ROLE-09`):** Search immutable audit logs and execute PDPA export/erasure workflows (`FR-045`).
