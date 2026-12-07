# API Testing

- **Contract Testing:** OpenAPI schema snapshot diffing in CI to prevent accidental breaking changes.
- **Integration Suite:** `httpx.AsyncClient` against FastAPI + Testcontainers (`postgis/postgis` + `pgvector` + `redis`).
- **RBAC Matrix Tests:** Automated parameterized tests verifying every endpoint (`API-001`–`API-042`) against all 9 roles (`ROLE-01`–`ROLE-09`).
