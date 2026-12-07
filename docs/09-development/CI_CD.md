# CI/CD Pipeline

> **Diagram Reference:** `DIA-017` (CI/CD Workflow)

1. **On Pull Request:** Lint (`ruff`, `eslint`) → Typecheck (`mypy`, `tsc`) → Unit + PostGIS/Redis Integration Tests → Mocked LangGraph + MCP Contract Tests → Security Scans (`bandit`, `pip-audit`, `npm audit`).
2. **On Merge to `main`:** Build & scan Docker images (`Trivy`) → Push to registry → Run Alembic migrations → Deploy to Staging → Run Playwright smoke + OWASP ZAP baseline.
3. **Production Release:** Manual approval gate → Blue/Green or Rolling deploy → Post-deploy `/api/v1/health` verification.
