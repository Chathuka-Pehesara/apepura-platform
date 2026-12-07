# Future Domain: Water Supply & Pipe Leak Issues

> **Status:** Future Implementation (Phase 5 — `TASK-058`)

- **Problem Definition:** Burst water mains, street-level pipe leaks, low/no water supply outages, and contaminated tap water complaints.
- **Reporting & Evidence:** Photo/video of leak; `category_attributes`: `{issue_subtype: "BURST_PIPE" | "NO_SUPPLY" | "CONTAMINATION", outage_hours: int}`.
- **Agents & Skills:** `AG-002` + `SK-002-WATER` (estimate flow severity); `AG-003` clusters multiple "No Supply" reports across an entire GND/DSD polygon into a single regional outage Incident.
- **Authority Routing:** National Water Supply & Drainage Board (NWSDB) regional offices or Local Authority water schemes (verified in `DB-013`).
- **Resolution & Verification:** Repair photo + citizen confirmation that water pressure/quality is restored.
- **Future Tasks:** `TASK-057`, `TASK-058`.
