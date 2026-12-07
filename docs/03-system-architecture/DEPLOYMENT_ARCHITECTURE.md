# Deployment Architecture

> **Diagram Reference:** `DIA-016` ([DEPLOYMENT.mmd](../diagrams/DEPLOYMENT.mmd))

---

## 1. Environment Strategy
- **Local Development:** Docker Compose (`api`, `worker-ai`, `mcp-fleet`, `postgres-postgis-pgvector`, `redis`, `minio`, `web`).
- **Staging & Production:** Containerized deployment (Docker/Kubernetes or managed container platform such as AWS ECS / Cloud Run / DigitalOcean App Platform) with managed PostgreSQL (PostGIS + pgvector) and managed Redis.

---

## 2. Network & Trust Zones
1. **Public Edge:** CDN + WAF + TLS 1.3 Reverse Proxy.
2. **Application Zone (Private Subnet):** FastAPI Monolith + Next.js SSR.
3. **AI & MCP Zone (Isolated Private Subnet):** LangGraph Workers + MCP Servers (`MCP-001`–`MCP-008`). Outbound internet restricted strictly to approved LLM API endpoints and LangSmith.
4. **Data Zone (Isolated Subnet, No Public IP):** PostgreSQL + Redis + Object Storage.
