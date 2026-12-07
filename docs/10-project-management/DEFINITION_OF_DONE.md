# Definition of Done (DoD)

A `TASK-*` is considered **DONE** only when:
1. Code is implemented per `CODING_STANDARDS.md` and passes `ruff`, `mypy`, `eslint`, and `tsc`.
2. Unit and integration tests covering the task's acceptance criteria and linked `TC-*` pass in CI.
3. Security checks (`bandit`, `pip-audit`, `npm audit`) introduce zero high/critical vulnerabilities.
4. No citizen PII is exposed in public APIs or agent logs (`SEC-004`).
5. Relevant API, DB, Skill, or Architecture docs are updated if contracts changed.
6. PR is peer-reviewed and merged to `main`.
