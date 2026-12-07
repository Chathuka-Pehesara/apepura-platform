# Reality to Resolution (Working Name) — Master Documentation Hub

> **Working Project Name:** Reality to Resolution *(Configurable via `PLATFORM_NAME` environment/tenant configuration)*  
> **Repository:** `apepura-platform`  
> **Primary Launch Market:** Sri Lanka (Sinhala, Tamil, English) — Architected for Global Multi-Region Expansion  
> **Initial Domain:** Road Infrastructure (Potholes, Damaged Roads, Bridges, Drainage, Flooding, Signage, Pedestrian Pathways)  
> **Architecture Style:** Modular Monolith (Core Platform) + Isolated LangGraph Agent Workers + Permission-Aware MCP Servers  

---

## 1. Platform Vision & Core Transformation

**Reality to Resolution** is an independent, public-interest civic intelligence and problem-resolution platform. It transforms fragmented citizen reports into verified, evidence-backed incidents and coordinates resolution with responsible authorities:

```text
Individual Reports → Community Evidence → Incident Intelligence → Responsible Authority → Resolution Coordination → Verified Outcome
```

### Key Architectural Guarantees
1. **AI-Independent MVP Resilience (`BR-007`):** The core reporting, mapping, community confirmation, and manual administration workflows operate 100% deterministically even when LLM/AI services are unavailable.
2. **Agentic AI First, Not Chatbot-Wrapped CRUD (`BR-003`):** Specialized LangGraph agents, reusable Agent Skills (`SK-001`–`SK-012`), and permission-scoped MCP servers (`MCP-001`–`MCP-008`) handle multimodal intake, deduplication, geospatial correlation, jurisdiction mapping, and resolution verification.
3. **Human-in-the-Loop Governance (`BR-012`):** AI never autonomously sends official government correspondence, assigns legal blame, or closes incidents without verified evidence and human approval.
4. **Privacy-by-Design (`BR-008`):** Compliant with Sri Lanka's **Personal Data Protection Act, No. 9 of 2022 (PDPA)**; citizen PII and exact home/reporter coordinates are never exposed publicly.

---

## 2. Documentation Navigation

| Section | Directory | Description |
| :--- | :--- | :--- |
| **00. Project Overview** | [00-project-overview/](00-project-overview/PROJECT_CHARTER.md) | Charter, Vision, Problem Statement, Stakeholders, Business Model, Glossary |
| **01. Requirements** | [01-requirements/](01-requirements/SRS.md) | SRS, Functional (`FR-*`), Non-Functional (`NFR-*`), RBAC, Use Cases (`UC-*`), User Stories (`US-*`), Acceptance Criteria |
| **02. Product Design** | [02-product-design/](02-product-design/PRODUCT_MODULES.md) | 8 Core Modules, User Journeys, Incident Lifecycle, Community Workflows, Dashboards |
| **03. System Architecture** | [03-system-architecture/](03-system-architecture/SYSTEM_ARCHITECTURE.md) | System Architecture, ADRs (`ADR-*`), Components, Backend, Frontend, Mobile, Data, Integration, Deployment |
| **04. Agentic AI** | [04-agentic-ai/](04-agentic-ai/AGENTIC_AI_OVERVIEW.md) | LangGraph, Agents (`AG-*`), Skills (`SK-*`), MCP Servers (`MCP-*`), Tools (`TOOL-*`), Memory, HITL, Evaluation, Safety |
| **05. Database** | [05-database/](05-database/DATABASE_DESIGN.md) | PostgreSQL/PostGIS/pgvector Design, ERD, Data Dictionary (`DB-*`), Knowledge Graph, Retention |
| **06. API & Integrations** | [06-api-and-integrations/](06-api-and-integrations/API_STANDARDS.md) | REST API Standards, Endpoint Specs (`API-*`), Auth, Incident, Community, Authority, Agent, Notification, External |
| **07. Security & Governance** | [07-security-and-governance/](07-security-and-governance/SECURITY_ARCHITECTURE.md) | Security (`SEC-*`), Threat Model (`THREAT-*`), Privacy/PDPA, Data Governance, Moderation, AI Governance, Audit |
| **08. Testing & Quality** | [08-testing-and-quality/](08-testing-and-quality/TEST_STRATEGY.md) | Test Strategy, Test Cases (`TC-*`), API, Agent, MCP, Security, and Performance Testing |
| **09. Development** | [09-development/](09-development/DEVELOPMENT_GUIDELINES.md) | Guidelines, Repo Structure, Coding Standards, Environment Setup, CI/CD, Contributing |
| **10. Project Management** | [10-project-management/](10-project-management/IMPLEMENTATION_ROADMAP.md) | Roadmap (Phases 0–5), Epics (`EPIC-*`), Tasks (`TASK-*`), Backlog, Dependencies, Traceability, Risks (`RISK-*`), DoD |
| **11. Future Expansion** | [11-future-expansion/](11-future-expansion/EXPANSION_ARCHITECTURE.md) | Extensible Category Model, Waste, Water, Streetlights, Environment, Public Facilities, Internationalization |
| **Diagrams** | [diagrams/](diagrams/SYSTEM_CONTEXT.mmd) | 18 Mermaid Architecture & Workflow Diagrams (`DIA-001`–`DIA-018`) |
| **Audit & Status** | [DOCUMENTATION_AUDIT.md](DOCUMENTATION_AUDIT.md) | Cross-document consistency audit, counts, gaps, and [PROJECT_STATUS.md](PROJECT_STATUS.md) |

---

## 3. Strict ID Prefix Registry

All artifacts across this documentation ecosystem use stable, globally unique identifiers:

| Prefix | Artifact Type | Range | Primary Definition Document |
| :--- | :--- | :--- | :--- |
| `BR` | Business Requirement | `BR-001` – `BR-014` | [PROJECT_CHARTER.md](00-project-overview/PROJECT_CHARTER.md) |
| `FR` | Functional Requirement | `FR-001` – `FR-045` | [FUNCTIONAL_REQUIREMENTS.md](01-requirements/FUNCTIONAL_REQUIREMENTS.md) |
| `NFR` | Non-Functional Requirement | `NFR-001` – `NFR-022` | [NON_FUNCTIONAL_REQUIREMENTS.md](01-requirements/NON_FUNCTIONAL_REQUIREMENTS.md) |
| `US` | User Story | `US-001` – `US-030` | [USER_STORIES.md](01-requirements/USER_STORIES.md) |
| `UC` | Use Case | `UC-001` – `UC-018` | [USE_CASES.md](01-requirements/USE_CASES.md) |
| `AG` | AI Agent | `AG-001` – `AG-007` | [AGENT_CATALOG.md](04-agentic-ai/AGENT_CATALOG.md) |
| `SK` | Agent Skill | `SK-001` – `SK-012` | [AGENT_SKILLS_REGISTRY.md](04-agentic-ai/AGENT_SKILLS_REGISTRY.md) |
| `MCP` | MCP Server | `MCP-001` – `MCP-008` | [MCP_ARCHITECTURE.md](04-agentic-ai/MCP_ARCHITECTURE.md) |
| `TOOL` | MCP Tool | `TOOL-001` – `TOOL-032` | [TOOL_CATALOG.md](04-agentic-ai/TOOL_CATALOG.md) |
| `DB` | Database Entity | `DB-001` – `DB-026` | [DATA_DICTIONARY.md](05-database/DATA_DICTIONARY.md) |
| `API` | API Endpoint | `API-001` – `API-042` | [API_SPECIFICATION.md](06-api-and-integrations/API_SPECIFICATION.md) |
| `SEC` | Security Requirement | `SEC-001` – `SEC-020` | [SECURITY_ARCHITECTURE.md](07-security-and-governance/SECURITY_ARCHITECTURE.md) |
| `THREAT` | Threat Scenario | `THREAT-001` – `THREAT-012` | [THREAT_MODEL.md](07-security-and-governance/THREAT_MODEL.md) |
| `TC` | Test Case | `TC-001` – `TC-040` | [TEST_CASES.md](08-testing-and-quality/TEST_CASES.md) |
| `EPIC` | Implementation Epic | `EPIC-001` – `EPIC-012` | [EPICS_AND_TASKS.md](10-project-management/EPICS_AND_TASKS.md) |
| `TASK` | Development Task | `TASK-001` – `TASK-060` | [DEVELOPMENT_BACKLOG.md](10-project-management/DEVELOPMENT_BACKLOG.md) |
| `RISK` | Project / Tech Risk | `RISK-001` – `RISK-015` | [RISK_REGISTER.md](10-project-management/RISK_REGISTER.md) |
| `ADR` | Architecture Decision | `ADR-001` – `ADR-012` | [ARCHITECTURAL_DECISIONS.md](03-system-architecture/ARCHITECTURAL_DECISIONS.md) |
| `DIA` | Mermaid Diagram | `DIA-001` – `DIA-018` | [diagrams/](diagrams/SYSTEM_CONTEXT.mmd) |
