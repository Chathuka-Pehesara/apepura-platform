# Project Glossary

| Term | Definition |
| :--- | :--- |
| **Citizen Report (`DB-005`)** | A single raw submission from a citizen (text, photo, video, voice, GPS) describing an observed infrastructure issue. Multiple reports may map to one Incident. |
| **Consolidated Incident (`DB-006`)** | The canonical, deduplicated real-world problem record created by merging one or more related Citizen Reports, enriched with community evidence and AI intelligence. |
| **Evidence Record (`DB-008`)** | A verifiable artifact (photo, video, voice note, official document, or post-repair image) attached to a Report, Incident, or Resolution. |
| **Agent (`AG-*`)** | An autonomous or semi-autonomous LangGraph execution unit with a defined state, role, and bounded set of Skills and MCP Tools. |
| **Agent Skill (`SK-*`)** | A reusable, domain-specific capability specification (instructions, validation rules, input/output contracts, metrics) invoked by an Agent. |
| **MCP Server (`MCP-*`)** | A Model Context Protocol server exposing controlled, permission-aware tools (`TOOL-*`) to Agents without granting raw database access. |
| **Deterministic Service** | Standard, non-LLM backend business logic (e.g., PostGIS spatial containment, CRUD, RBAC enforcement, checksum validation). |
| **Human-in-the-Loop (HITL)** | A mandatory human approval gate required before executing high-impact actions (e.g., sending official correspondence, closing incidents without clear evidence). |
| **RDA** | Road Development Authority — Sri Lanka's national highway authority managing Class E, A, and B roads. |
| **PRDA** | Provincial Road Development Authority — Provincial-level road bodies managing Class C and D roads. |
| **Local Authority** | Sri Lankan Municipal Councils (MC), Urban Councils (UC), and Pradeshiya Sabhas (PS) managing local/Class R roads. |
| **DSD / GND** | Divisional Secretariat Division (ADM3, 339 units) and Grama Niladhari Division (ADM4, 14,043 units) in Sri Lanka. |
| **PDPA** | Personal Data Protection Act, No. 9 of 2022 of Sri Lanka. |
