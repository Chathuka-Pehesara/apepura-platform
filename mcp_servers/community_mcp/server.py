"""MCP-003: Community Intelligence MCP Server (TASK-033, TOOL-009..012)."""

from __future__ import annotations

import uuid
from typing import Any

from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-002", "AG-003", "AG-006", "AG-007"})


class CommunityMcpServer:
    """Permission-scoped MCP-003 exposing TOOL-009..012 (anonymized + HITL drafts)."""

    def __init__(self, *, auth: McpServiceAuth) -> None:
        self._auth = auth
        self._draft_warnings: dict[uuid.UUID, dict[str, Any]] = {}

    def _authorize(self, token: str, scope: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope=scope,
        )

    def get_confirmations(self, *, token: str, incident_id: uuid.UUID) -> dict[str, Any]:
        """TOOL-009: community.get_confirmations (returns reporter_hash only, zero PII)."""
        self._authorize(token, "community:read")
        _ = incident_id
        return {"count": 0, "confirmations": []}

    def get_resolution_votes(self, *, token: str, incident_id: uuid.UUID) -> dict[str, Any]:
        """TOOL-010: community.get_resolution_votes."""
        self._authorize(token, "community:read")
        _ = incident_id
        return {"resolved_count": 0, "unresolved_count": 0}

    def draft_safety_warning(
        self,
        *,
        token: str,
        incident_id: uuid.UUID,
        messages: dict[str, str],
        hazard_type: str,
    ) -> dict[str, Any]:
        """TOOL-011: community.draft_safety_warning (always PENDING_APPROVAL per FR-014)."""
        self._authorize(token, "warning:draft")
        warning_id = uuid.uuid4()
        self._draft_warnings[warning_id] = {
            "warning_id": str(warning_id),
            "incident_id": str(incident_id),
            "hazard_type": hazard_type,
            "messages": messages,
            "status": "PENDING_APPROVAL",
        }
        return {"warning_id": str(warning_id), "status": "PENDING_APPROVAL"}

    def flag_suspicious_burst(
        self, *, token: str, incident_id: uuid.UUID, reason: str
    ) -> dict[str, Any]:
        """TOOL-012: community.flag_suspicious_burst."""
        self._authorize(token, "community:read")
        _ = (incident_id, reason)
        return {"moderation_ticket_id": str(uuid.uuid4())}
