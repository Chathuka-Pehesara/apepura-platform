# Test Strategy

- **Test Pyramid:**
  1. **Unit Tests (60%):** Pure domain logic, Pydantic schemas, state machine guards, Reliability Score formula, Skill input/output validators (`pytest`, `vitest`).
  2. **Integration Tests (25%):** FastAPI + real PostGIS/pgvector + Redis containers via Testcontainers; MCP server contract tests.
  3. **Agent & AI Eval Tests (10%):** Deterministic mocked-LLM graph tests + live LangSmith golden dataset evaluations (`AGENT_EVALUATION.md`).
  4. **E2E & Security/Load Tests (5%):** Playwright (Web), Maestro/Detox (Mobile), OWASP ZAP, Locust/k6.
- **AI-Outage Chaos Test:** CI runs an automated suite with LLM providers disabled (`AI_ENABLED=false`) verifying all P0 reporting and manual triage pass (`BR-007`).
