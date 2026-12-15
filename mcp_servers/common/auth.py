"""Internal Service JWT & Agent Allowlist Enforcement for MCP Servers (TASK-030, SEC-010)."""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import dataclass
from typing import Any

import jwt


class McpAuthError(PermissionError):
    """Raised when an agent service JWT is missing, invalid, or lacks server scope (403)."""

    def __init__(self, detail: str, status_code: int = 403) -> None:
        super().__init__(detail)
        self.detail = detail
        self.status_code = status_code


@dataclass(frozen=True)
class AgentCaller:
    """Verified AI agent identity decoded from internal service JWT."""

    agent_id: str
    scopes: frozenset[str]


class McpServiceAuth:
    """Issues and verifies short-lived internal service JWTs for MCP-001..008."""

    def __init__(self, *, secret_key: str, algorithm: str = "HS256") -> None:
        self._secret = secret_key
        self._algorithm = algorithm

    def issue_agent_token(self, *, agent_id: str, scopes: list[str], ttl_seconds: int = 300) -> str:
        """Issue a short-lived scoped service JWT for an agent."""
        now = int(time.time())
        payload: dict[str, Any] = {
            "sub": f"agent:{agent_id}",
            "agent_id": agent_id,
            "scopes": scopes,
            "iat": now,
            "exp": now + ttl_seconds,
        }
        return jwt.encode(payload, self._secret, algorithm=self._algorithm)

    def verify_caller(
        self,
        *,
        token: str,
        allowed_agents: frozenset[str],
        required_scope: str,
    ) -> AgentCaller:
        """Verify JWT, agent allowlist, and required scope (SEC-010, SEC-012)."""
        try:
            payload: dict[str, Any] = jwt.decode(token, self._secret, algorithms=[self._algorithm])
        except jwt.PyJWTError as exc:
            raise McpAuthError("Invalid or expired MCP service token.", status_code=401) from exc

        agent_id = str(payload.get("agent_id", ""))
        if agent_id not in allowed_agents:
            raise McpAuthError(
                f"Agent {agent_id} is not authorized for this MCP server.",
                status_code=403,
            )

        scopes = frozenset(str(s) for s in payload.get("scopes", []))
        if required_scope not in scopes:
            raise McpAuthError(
                f"Agent {agent_id} lacks required scope '{required_scope}'.",
                status_code=403,
            )

        return AgentCaller(agent_id=agent_id, scopes=scopes)


def hash_tool_input(payload: dict[str, Any]) -> str:
    """Return deterministic SHA-256 hash of MCP tool input for audit logging."""
    canonical = json.dumps(payload, sort_keys=True, default=str).encode("utf-8")
    return hashlib.sha256(canonical).hexdigest()
