# Software Requirements Specification (SRS)

> **Project:** Reality to Resolution *(Configurable)*  
> **Standard:** IEEE 830 / ISO/IEC/IEEE 29148-aligned  
> **Scope:** Phases 0–4 (Road Infrastructure Focus) with Phase 5 Multi-Category Extensibility

---

## 1. Purpose & System Perspective

This SRS defines the complete functional, non-functional, role-based, and behavioral requirements for the **Reality to Resolution** platform.

The system comprises:
1. **Citizen Mobile Application** (React Native + Expo) and **Public Web Application** (Next.js).
2. **Core Platform Backend** (Python FastAPI modular monolith) with deterministic REST APIs (`API-001`–`API-042`).
3. **Geospatial & Vector Data Layer** (PostgreSQL 16 + PostGIS + pgvector) and **Cache/Queue** (Redis).
4. **Agentic Intelligence Layer** (LangGraph orchestrator + `AG-001`–`AG-007` + `SK-001`–`SK-012`).
5. **MCP Integration Layer** (8 permission-scoped MCP servers `MCP-001`–`MCP-008` exposing `TOOL-001`–`TOOL-032`).
6. **Authority & Administration Portals** (Next.js role-scoped interfaces).

---

## 2. Operating Constraints

1. **AI-Optional MVP (`BR-007`):** All P0 citizen reporting, map viewing, community confirmation, and manual admin triage must operate deterministically when AI workers are disabled or unreachable.
2. **Language Support (`BR-001`):** Full UI localization and report intake in **Sinhala (`si`)**, **Tamil (`ta`)**, and **English (`en`)**.
3. **Privacy-by-Design (`BR-008`):** Exact citizen home/device coordinates and phone numbers are never returned in public API responses (`SEC-004`).
4. **No Popularity Voting (`BR-002`):** Incident priority/severity is never determined by raw upvote counts; it uses structured evidence, safety impact, and verified confirmations.

---

## 3. Document Cross-References

- Functional Requirements (`FR-001`–`FR-045`): [FUNCTIONAL_REQUIREMENTS.md](FUNCTIONAL_REQUIREMENTS.md)
- Non-Functional Requirements (`NFR-001`–`NFR-022`): [NON_FUNCTIONAL_REQUIREMENTS.md](NON_FUNCTIONAL_REQUIREMENTS.md)
- User Roles & RBAC (`ROLE-01`–`ROLE-09`): [USER_ROLES_AND_PERMISSIONS.md](USER_ROLES_AND_PERMISSIONS.md)
- Use Cases (`UC-001`–`UC-018`): [USE_CASES.md](USE_CASES.md)
- User Stories (`US-001`–`US-030`): [USER_STORIES.md](USER_STORIES.md)
- Acceptance Criteria: [ACCEPTANCE_CRITERIA.md](ACCEPTANCE_CRITERIA.md)
