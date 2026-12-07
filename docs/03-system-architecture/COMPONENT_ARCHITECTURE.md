# Component Architecture

> **Diagram Reference:** `DIA-002` ([SYSTEM_COMPONENTS.mmd](../diagrams/SYSTEM_COMPONENTS.mmd))

---

## 1. Core Components

| Component | Technology | Responsibilities |
| :--- | :--- | :--- |
| **Mobile Client** | React Native + Expo | Offline drafting, camera/audio capture, client compression, MapLibre map, SI/TA/EN UI. |
| **Web Portal** | Next.js + TypeScript | Public map, Citizen web reporting, Authority Dashboard (`Module 07`), Admin Console (`Module 08`). |
| **API Gateway / Reverse Proxy** | Nginx / Cloudflare / Traefik | TLS 1.3 termination, DDoS/rate limiting, request ID injection. |
| **Core Backend** | FastAPI Modular Monolith | Auth/RBAC, Report/Incident/Community/Authority/Resolution modules, deterministic PostGIS geo, Audit service. |
| **Media Security Worker** | Python Worker + ClamAV | Validates magic bytes, strips residual EXIF PII, scans uploads for malware (`SEC-014`). |
| **Agent Orchestrator** | LangGraph Worker Pool | Runs `AG-001`–`AG-007` workflows, manages checkpoints, enforces token budgets and HITL interrupts. |
| **MCP Server Fleet** | FastMCP / MCP Python SDK | Hosts `MCP-001`–`MCP-008` with JWT/mTLS service auth and per-tool RBAC. |
| **Relational + Geo + Vector DB** | PostgreSQL + PostGIS + pgvector | Stores `DB-001`–`DB-026`, spatial boundaries, and report embeddings. |
| **Cache & Message Broker** | Redis | OTP/rate-limit store, ARQ/Celery job queues, pub/sub for real-time status updates. |
| **Object Storage** | S3-Compatible (MinIO / R2 / S3) | Stores compressed photos, videos, voice notes, and generated PDF dossiers. |
