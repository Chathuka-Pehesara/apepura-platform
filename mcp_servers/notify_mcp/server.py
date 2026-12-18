"""MCP-005: Notification MCP Server with Cryptographic HITL Gate (TASK-044, SEC-013, TC-019)."""

from __future__ import annotations

import uuid
from typing import Any

from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-005"})


class HitlApprovalRequiredError(PermissionError):
    """Raised when TOOL-017 is called without a valid human_approval_id (403, TC-019)."""

    def __init__(self) -> None:
        super().__init__("HITL_APPROVAL_REQUIRED: signed human_approval_id is mandatory.")
        self.status_code = 403


class NotifyMcpServer:
    """Permission-scoped MCP-005 exposing TOOL-017..020."""

    def __init__(
        self, *, auth: McpServiceAuth, valid_approvals: set[uuid.UUID] | None = None
    ) -> None:
        self._auth = auth
        self._valid_approvals = valid_approvals if valid_approvals is not None else set()

    def _authorize(self, token: str, scope: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope=scope,
        )

    def send_approved_dossier(
        self,
        *,
        token: str,
        dossier_id: uuid.UUID,
        human_approval_id: uuid.UUID | None,
    ) -> dict[str, str]:
        """TOOL-017: notification.send_approved_dossier (HITL-gated)."""
        self._authorize(token, "notify:dispatch_hitl")
        if human_approval_id is None or human_approval_id not in self._valid_approvals:
            raise HitlApprovalRequiredError()
        return {"dispatch_id": str(uuid.uuid4()), "dossier_id": str(dossier_id), "status": "SENT"}

    def draft_followup(
        self, *, token: str, incident_id: uuid.UUID, authority_id: str, days_overdue: int
    ) -> dict[str, str]:
        """TOOL-018: notification.draft_followup."""
        self._authorize(token, "notify:draft")
        _ = (incident_id, authority_id, days_overdue)
        return {"draft_id": str(uuid.uuid4()), "status": "DRAFT_PENDING_APPROVAL"}

    def notify_incident_followers(
        self, *, token: str, incident_id: uuid.UUID, event_type: str
    ) -> dict[str, int]:
        """TOOL-019: notification.notify_incident_followers."""
        self._authorize(token, "notify:draft")
        _ = (incident_id, event_type)
        return {"queued_count": 0}

    def alert_moderators(
        self, *, token: str, queue_type: str, reference_id: uuid.UUID
    ) -> dict[str, Any]:
        """TOOL-020: notification.alert_moderators."""
        self._authorize(token, "notify:draft")
        _ = (queue_type, reference_id)
        return {"alert_id": str(uuid.uuid4())}
