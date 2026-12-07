# Project Charter

> **Working Project Name:** Reality to Resolution *(Configurable via `PLATFORM_NAME`)*  
> **Document Status:** Baseline v1.0  
> **Primary Launch Region:** Sri Lanka  

---

## 1. Executive Summary

**Reality to Resolution** is an independent, public-interest civic intelligence and infrastructure problem-resolution platform. It bridges the gap between everyday citizens observing public infrastructure failures, communities validating local hazards, AI agents synthesizing structured incident intelligence, and responsible government or service authorities.

Unlike generic complaint submission forms or government-owned ticket portals, the platform acts as an **independent civic intelligence layer** that:
1. Consolidates fragmented individual reports into single, evidence-backed **Incidents**.
2. Maps incidents to verified Sri Lankan road classes and administrative boundaries (Province, District, Divisional Secretariat Division, Grama Niladhari Division).
3. Identifies the likely responsible authority without assuming pre-existing government API integrations.
4. Tracks resolution progress transparently and verifies repairs using before/after evidence and human confirmation.

---

## 2. Operating Strategy & Independence

1. **Launch Independently:** Operate without requiring prior government MOUs or official API access.
2. **Community Validation:** Build trust with local communities, civil society groups, and commuters by providing accurate, transparent incident tracking.
3. **Verified Manual Directories First:** Route or prepare structured incident packages using verified authority contact directories, postal/email channels, and public complaint portals.
4. **Progressive Official Integration:** Introduce direct Authority Dashboards and API/webhook integrations only when formal institutional agreements and technical access are established.

---

## 3. Core Business Requirements (`BR-001` – `BR-014`)

| ID | Business Requirement | Rationale | Priority |
| :--- | :--- | :--- | :--- |
| `BR-001` | Support frictionless, low-bandwidth citizen reporting in Sinhala, Tamil, and English via mobile and web. | Ordinary citizens must be able to report issues in under 60 seconds regardless of language or device quality. | P0 |
| `BR-002` | Aggregate community confirmations and multi-source evidence without popularity-based priority voting. | Prevent coordinated brigading while building high-confidence evidence packages. | P0 |
| `BR-003` | Deploy an Agentic AI intelligence layer (LangGraph + Agent Skills + MCP) for classification, deduplication, and reasoning. | Transform unstructured reports into structured, actionable incident intelligence. | P1 |
| `BR-004` | Map all incidents to configurable geospatial boundaries and road classifications (Sri Lanka first). | Accurate jurisdiction determination requires PostGIS spatial joins against verified road and administrative layers. | P0 |
| `BR-005` | Maintain a verified Authority Directory and generate structured correspondence packages. | Authorities need clear, evidence-backed packages rather than raw, noisy citizen complaints. | P1 |
| `BR-006` | Track incident lifecycles end-to-end and verify resolutions with post-repair evidence and human confirmation. | Prevent premature "closed" statuses without physical proof of repair. | P0 |
| `BR-007` | Ensure the core MVP reporting and manual management workflows function without AI availability. | LLM outages, quota limits, or latency spikes must never block public safety reporting. | P0 |
| `BR-008` | Enforce privacy-by-design compliant with Sri Lanka's Personal Data Protection Act, No. 9 of 2022 (PDPA). | Protect citizen phone numbers, identities, and exact reporter coordinates from public exposure. | P0 |
| `BR-009` | Architect an extensible incident category model supporting future non-road civic domains. | Enable future expansion (waste, water, streetlights, environment, facilities) without core rewrites. | P1 |
| `BR-010` | Provide cross-incident reasoning and proactive risk identification based on historical patterns. | Identify systemic infrastructure failures (e.g., blocked drains causing repeated road flooding). | P2 |
| `BR-011` | Maintain free public-interest reporting while enabling institutional/analytics sustainability models. | Public safety reporting must never be paywalled; sustainability comes from institutional services. | P1 |
| `BR-012` | Enforce strict Human-in-the-Loop (HITL) boundaries for official communications and sensitive state changes. | AI recommendations must be distinguishable from verified facts; no autonomous official submissions. | P0 |
| `BR-013` | Support offline report drafting, client-side image compression, and manual map pin fallback. | Sri Lankan mobile networks vary in coverage; GPS can drift in dense urban or rural areas. | P0 |
| `BR-014` | Provide full auditability, RBAC, and AI execution tracing (LangSmith / OpenTelemetry). | Public-interest platforms require verifiable accountability for both human and AI actions. | P0 |

---

## 4. Scope Boundaries

### In Scope (Phase 1–3 Initial Release)
- Citizen Web App (Next.js) and Mobile App (React Native + Expo) in Sinhala, Tamil, and English.
- Road infrastructure incident reporting, community evidence contributions, and map discovery.
- Modular monolith backend (FastAPI + PostgreSQL/PostGIS/pgvector).
- LangGraph multi-agent intelligence, 12 Agent Skills, and 8 permission-scoped MCP servers.
- Verified Sri Lankan Authority Directory (RDA, PRDAs, MCs, UCs, Pradeshiya Sabhas) with HITL-gated correspondence generation.

### Out of Scope (Initial Release)
- Unverified claims of official government endorsement or automated government ERP integration.
- Autonomous AI dispatch of legal notices or official complaints without human approval.
- Paid paywalls blocking citizen incident submission or public map viewing.
- Non-road issue categories in production (architected for Phase 5; see [EXPANSION_ARCHITECTURE.md](../11-future-expansion/EXPANSION_ARCHITECTURE.md)).
