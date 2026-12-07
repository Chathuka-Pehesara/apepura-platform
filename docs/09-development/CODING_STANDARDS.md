# Coding Standards

- **Python (`backend/`, `agents/`, `mcp_servers/`):** Python 3.12+, `ruff` (lint + format), `mypy --strict`, Pydantic v2, async SQLAlchemy 2.0, docstrings on all public services/tools.
- **TypeScript (`web/`, `mobile/`):** Strict `tsconfig.json`, ESLint + Prettier, generated OpenAPI types (`openapi-typescript`), zero `any` in domain models.
- **SQL / PostGIS:** All queries parameterized via SQLAlchemy/GeoAlchemy2; Alembic migrations reviewed for index locking.
