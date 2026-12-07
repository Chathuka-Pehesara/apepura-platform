# Repository Structure

```text
apepura-platform/
├── docs/                  # Complete product & technical documentation
├── backend/               # FastAPI modular monolith + Alembic migrations + tests
├── agents/                # LangGraph orchestrator, AG-001..007, SK-001..012
├── mcp_servers/           # MCP-001..008 FastMCP services + contract tests
├── web/                   # Next.js (Citizen Web, Authority Dashboard, Admin Console)
├── mobile/                # React Native + Expo (Citizen Mobile App)
├── infra/                 # Docker Compose, Terraform/Helm, GIS seed scripts
└── .github/workflows/     # CI/CD pipelines (DIA-017)
```
