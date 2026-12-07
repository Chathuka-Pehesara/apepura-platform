# System Architecture

> **Diagram References:** `DIA-001` ([SYSTEM_CONTEXT.mmd](../diagrams/SYSTEM_CONTEXT.mmd)), `DIA-002` ([SYSTEM_COMPONENTS.mmd](../diagrams/SYSTEM_COMPONENTS.mmd)), `DIA-016` ([DEPLOYMENT.mmd](../diagrams/DEPLOYMENT.mmd))

---

## 1. Architectural Style: Modular Monolith + Isolated Agent Workers + Scoped MCP

The platform rejects premature microservices (`ADR-001`) in favor of a **three-tier operational separation**:

1. **Core Platform Modular Monolith (FastAPI):** Handles all synchronous citizen/authority/admin REST APIs, RBAC/ABAC, PostGIS spatial queries, media presigned uploads, and deterministic state transitions. Guaranteed 100% functional even if AI services are offline (`BR-007`).
2. **Async Agentic Intelligence Workers (LangGraph + Celery/ARQ):** Consume report/incident events from Redis queues, run LangGraph state machines (`AG-001`–`AG-007`), and invoke `SK-001`–`SK-012`.
3. **Permission-Aware MCP Servers (`MCP-001`–`MCP-008`):** Expose standardized, schema-validated, audit-logged tools (`TOOL-001`–`TOOL-032`) to AI agents. Agents **never** receive direct PostgreSQL credentials (`SEC-012`).

---

## 2. Technology Stack Evaluation

| Layer | Selected Technology | Alternatives Considered | Why Selected | Cost & Scalability Notes |
| :--- | :--- | :--- | :--- | :--- |
| **Backend API** | Python 3.12 + FastAPI + Pydantic v2 | Django, Node.js/NestJS, Go | Shared Python ecosystem with LangGraph, LangChain, and MCP Python SDK; strong typing via Pydantic; async I/O. | Low compute overhead; horizontal scaling via Uvicorn/Gunicorn workers. |
| **Agentic AI** | LangGraph + LangChain + MCP Python SDK | CrewAI, AutoGen, raw OpenAI SDK | Stateful cyclic graphs, built-in checkpointing, native HITL interrupts, and deterministic edge routing. | Orchestration is free/OSS; LLM API tokens are the primary variable cost. |
| **LLMs** | Multi-provider (Google Gemini + OpenAI + optional local/OSS fallback) | Single-vendor lock-in | Tiered routing: fast/cheap multimodal models (`Gemini Flash` / `GPT-4o-mini`) for triage; stronger reasoning models for complex synthesis. | Token caps per incident (`NFR-012`); provider fallback resilience. |
| **Database** | PostgreSQL 16 + PostGIS 3.4 + pgvector | MongoDB, MySQL, separate Pinecone | Unified ACID transactions, gold-standard GIS (`ST_Contains`, `ST_DWithin`), and HNSW vector search in one engine. | Single managed RDS/CloudSQL instance for MVP; read replicas later. |
| **Cache / Queue** | Redis 7 | RabbitMQ + Memcached | Handles rate limiting, session/OTP state, and ARQ/Celery job queues in one lightweight component. | Minimal memory footprint for MVP. |
| **Object Storage** | S3-compatible (MinIO local / AWS S3 or R2 prod) | Local disk, DB BLOBs | Presigned direct uploads keep large media off FastAPI workers; lifecycle tiering. | R2/S3 egress & storage optimization via client compression (`NFR-005`). |
| **Web Frontend** | Next.js (App Router) + TypeScript + MapLibre GL | React SPA, Vue/Nuxt | SSR/SEO for public incident pages, strong TS safety, single codebase for Citizen Web, Authority, and Admin portals. | Static/edge caching for public map views. |
| **Mobile App** | React Native + Expo + TypeScript | Flutter, Native Swift/Kotlin | Shared TypeScript types with web, OTA updates, mature offline storage (`expo-sqlite`), camera/GPS/audio APIs. | Single mobile team maintains iOS + Android. |
| **Maps** | OpenStreetMap + MapLibre GL | Google Maps Platform | Zero per-map-load licensing fees (`BR-011`); full control over custom Sri Lanka road/admin vector overlays. | Tile CDN or self-hosted Protomaps/Martin tile server. |
| **Observability** | LangSmith + OpenTelemetry + Structured JSON Logs | Datadog-only, print logs | End-to-end trace correlation from HTTP request → Redis job → LangGraph node → MCP tool call. | LangSmith free/dev tier for MVP; OTel exports to Grafana/Tempo. |
