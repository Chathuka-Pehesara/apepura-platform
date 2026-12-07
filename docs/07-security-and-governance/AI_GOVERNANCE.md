# AI Governance

- **Distinguish AI vs. Fact (`BR-012`):** UI and dossiers explicitly label AI-generated severity, classification, and proposed authority as *"AI-Assisted Estimate"*.
- **No Self-Modifying Agents:** Production prompts, Skills (`DB-022`), and MCP tool registries (`DB-023`) are version-controlled in Git and deployed only after CI evaluation (`AGENT_EVALUATION.md`).
- **Kill Switch (`API-035`):** Super Admins (`ROLE-09`) can disable any agent (`AG-001`–`AG-007`) instantly, falling back to deterministic manual workflows (`BR-007`).
