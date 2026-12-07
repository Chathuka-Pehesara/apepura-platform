# Development Guidelines

- **Task-Driven Workflow:** Every PR must reference a `TASK-ID` from [DEVELOPMENT_BACKLOG.md](../10-project-management/DEVELOPMENT_BACKLOG.md).
- **AI-Optional Invariant:** Never add an LLM call inside a synchronous FastAPI request handler (`ADR-002`).
- **Configurability:** Keep `PLATFORM_NAME`, country codes, languages, and categories configurable via environment/DB rather than hardcoded strings.
