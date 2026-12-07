# MCP Testing

- **Schema Fuzzing:** Validate all 32 `TOOL-*` endpoints reject malformed types, oversized payloads, and missing required fields.
- **Authorization & Boundary Tests:** Verify `AG-002` JWT cannot call `MCP-005` (`TOOL-017`), `MCP-006` rejects `QUARANTINED` media, and `MCP-008` blocks private IPs (`TC-022`).
