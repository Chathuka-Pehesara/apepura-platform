# Project Status

> **Working Project Name:** Reality to Resolution *(Configurable via `PLATFORM_NAME`)*  
> **Current Phase:** Pre-Implementation (Architecture & Documentation Complete)  
> **Code Implementation Status:** `NOT_STARTED` *(Documentation-only milestone)*

---

## 1. What Is Documented & Decided
- **Product & Requirements:** 14 Business Requirements, 45 Functional Requirements across 8 Modules, 22 Non-Functional Requirements, 9 RBAC/ABAC Roles, 30 User Stories, 18 Use Cases, and measurable Acceptance Criteria.
- **Architecture:** Modular Monolith (FastAPI + PostgreSQL/PostGIS/pgvector + Redis + S3) + Async LangGraph Agent Workers (`AG-001`–`AG-007`) + 8 Permission-Scoped MCP Servers (`MCP-001`–`MCP-008`, `TOOL-001`–`TOOL-032`) + 12 Agent Skills (`SK-001`–`SK-012`).
- **Frontend & Mobile:** Next.js Web (Citizen, Authority, Admin) + React Native/Expo Mobile (offline SQLite drafting, client image compression, `si`/`ta`/`en` i18n, OpenStreetMap + MapLibre GL).
- **Governance & Safety:** PDPA No. 9 of 2022 compliance, Sri Lanka CERT\|CC alignment, mandatory HITL gates on official correspondence and incident closure, and AI-independent MVP resilience.
- **Project Management:** 12 Epics and 60 concrete, dependency-ordered Development Tasks (`TASK-001`–`TASK-060`) across Phases 0–5, plus 40 Test Cases (`TC-001`–`TC-040`) and 18 Mermaid Diagrams (`DIA-001`–`DIA-018`).

## 2. What Remains Unresolved (Pre-Sprint Decisions)
1. **Cloud Region & SMS Aggregator:** Confirm hosting region and Sri Lankan SMS OTP provider.
2. **Embedding Dimension:** Lock `pgvector` dimension (`768` vs. `1536`) before running `TASK-007`.
3. **Map Tile Hosting:** Confirm Protomaps/Martin self-hosting vs. managed OSM vector tile provider.
4. **Authority Directory Verification:** Manual verification of contact channels for 341 Local Authorities & PRDAs ahead of Phase 3 (`TASK-043`).

## 3. Recommended First Implementation Tasks (Phase 0 Start)
Start immediately with the **Phase 0 Foundation** critical path:
1. **`TASK-001`** — Initialize Monorepo & Docker Compose Dev Stack (`postgres-postgis-pgvector`, `redis`, `minio`).
2. **`TASK-002`** — Configure CI/CD Pipeline & Linters (`ruff`, `mypy`, `eslint`, `tsc`, `bandit`).
3. **`TASK-003`** — Bootstrap FastAPI Modular Monolith & Health Endpoint (`API-042`).
4. **`TASK-006`** & **`TASK-007`** — Alembic Core, Auth, Geo, Incident & `pgvector` Migrations (`DB-001`–`DB-012`, `DB-025`).
5. **`TASK-008`** & **`TASK-010`** — Sri Lanka ADM1–ADM4 & OSM Road Seed ETL + Deterministic PostGIS Reverse Geocode Service.
