# Agentic AI Overview

> **Framework:** LangGraph (Orchestration) + LangChain (Model/Tool Abstractions) + MCP Python SDK (Tool Interfaces)  
> **Diagram References:** `DIA-005` (Agent Ecosystem), `DIA-006` (`AGENT_WORKFLOW.mmd`), `DIA-008` (Agent Skills Lifecycle)

---

## 1. Conceptual Distinction: Agent vs. Skill vs. MCP Tool vs. Deterministic Service

To prevent "chatbot-wrapped CRUD" and maintain strict engineering boundaries:

| Concept | Definition | Example in Platform |
| :--- | :--- | :--- |
| **Deterministic Service** | Non-LLM code with 100% predictable logic and ACID guarantees. | PostGIS `ST_Contains` ADM1–ADM4 lookup; Incident state machine guard; JWT auth. |
| **MCP Tool (`TOOL-*`)** | A single, schema-validated, permission-scoped capability exposed over MCP (`MCP-001`–`MCP-008`). | `TOOL-001` (`geo.reverse_geocode`), `TOOL-005` (`incident.get_nearby`). |
| **Agent Skill (`SK-*`)** | A reusable domain playbook: instructions, required tools, validation rules, and metrics. | `SK-002` (Road Damage Analysis Skill), `SK-005` (Authority Identification Skill). |
| **AI Agent (`AG-*`)** | A stateful LangGraph node/subgraph that reasons, selects Skills, invokes MCP Tools, and handles uncertainty. | `AG-002` (Multimodal Evidence & Classification Agent). |

---

## 2. Why Only 7 Agents? (Avoiding Unnecessary Agents)

We deliberately avoid creating an agent for every CRUD operation. Deterministic tasks (saving a report, calculating Evidence Reliability Score, sending OTPs, updating user profiles) stay in FastAPI services. Agents (`AG-001`–`AG-007`) are used **only** where multimodal reasoning, multilingual normalization, ambiguous deduplication, jurisdiction disambiguation, dossier synthesis, or cross-incident pattern discovery is required.
