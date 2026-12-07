# Implementation Roadmap (Phases 0–5)

> **Note:** No arbitrary calendar durations are fabricated; progression is governed by **Exit Criteria** and **Success Metrics** based on team capacity.

---

## Phase 0: Foundation (`EPIC-001`, `EPIC-002`)
- **Scope:** Repo structure, Docker/CI/CD, PostgreSQL+PostGIS+pgvector, Alembic migrations, Auth/OTP + RBAC, Sri Lanka ADM1–ADM4 & OSM seed ETL, security baseline.
- **Exit Criteria:** CI green; `API-001`–`API-004` & `API-042` passing; Sri Lanka GIS layers queryable in < 50ms.

## Phase 1: Community Reporting MVP (`EPIC-003`, `EPIC-004`, `EPIC-005`)
- **Scope:** Citizen Mobile (Expo) & Web (Next.js) in `si`/`ta`/`en`, offline drafts, presigned compressed uploads, nearby duplicate check, confirmations, moderated comments, Admin manual triage. **100% functional without AI (`BR-007`).**
- **Exit Criteria:** `TC-001`–`TC-012`, `TC-033`–`TC-035`, `TC-040` passing; AI-off chaos test passes.

## Phase 2: Agentic Intelligence (`EPIC-006`, `EPIC-007`)
- **Scope:** `MCP-001`–`003`, `MCP-006`; LangGraph orchestrator + `AG-001`–`AG-003`; Skills `SK-001`–`004`, `SK-006`, `SK-007`, `SK-011`, `SK-012`; LangSmith tracing.
- **Exit Criteria:** `TC-013`–`TC-016`, `TC-021`, `TC-023` passing; p95 intake triage < 15s; F1 ≥ 0.85.

## Phase 3: Resolution Intelligence (`EPIC-008`, `EPIC-009`)
- **Scope:** Authority Directory & Jurisdiction Rules; `MCP-004`, `MCP-005`, `MCP-008`; `AG-004`–`AG-006`; HITL Dossier Queue; Authority Dashboard (`Module 07`); before/after repair verification.
- **Exit Criteria:** `TC-017`–`TC-020`, `TC-025`, `TC-039` passing; zero unapproved external dispatches.

## Phase 4: Advanced Community Intelligence (`EPIC-010`)
- **Scope:** `MCP-007`; `AG-007`; Incident Knowledge Graph (`DB-020`); cross-incident drain/flood reasoning; labeled Proactive Risk Advisories; Authority SLA analytics.
- **Exit Criteria:** `TC-028`, `TC-029` passing; k-anonymity enforced on spatial analytics.

## Phase 5: Additional Problem Categories & Expansion (`EPIC-011`, `EPIC-012`)
- **Scope:** Config-driven rollout of Waste Management, Water Supply, Streetlights, Environmental, and Public Facilities categories (`11-future-expansion/`), plus multi-country/region config.
- **Exit Criteria:** `TC-030` passing; new category live with zero core schema migrations.
