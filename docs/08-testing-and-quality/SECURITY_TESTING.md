# Security Testing

- **SAST / Dependency Scanning:** `bandit`, `ruff`, `pip-audit`, `npm audit`, and Trivy on every PR.
- **DAST:** OWASP ZAP baseline scan against staging environment before release.
- **Red-Team AI Prompt Injection Suite:** Automated adversarial prompts (`TC-021`) verifying zero PII leakage and zero unauthorized `TOOL-017` execution.
