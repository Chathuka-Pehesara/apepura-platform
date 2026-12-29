"""Live MCP Bridge: wraps hosted Supabase operations behind McpServiceAuth JWT checks.

Allows AI agents to invoke read/advisory MCP tools against real PostgreSQL + PostGIS
data without ever bypassing agent allowlists, scope verification, or RESOLVED locks.
"""

from __future__ import annotations

import uuid
from typing import Any

from mcp_servers.common.auth import McpServiceAuth

_INCIDENT_ALLOWED = frozenset({"AG-001", "AG-002", "AG-003", "AG-005", "AG-006", "AG-007"})
_DOSSIER_ALLOWED = frozenset({"AG-005"})


class LiveSupabaseMcpBridge:
    """Zero-trust async bridge exposing scoped MCP tools backed by Supabase."""

    def __init__(self, *, auth: McpServiceAuth) -> None:
        self._auth = auth

    async def incident_get_nearby(
        self,
        *,
        token: str,
        lat: float,
        lng: float,
        radius_m: int = 100,
    ) -> dict[str, Any]:
        """TOOL-005: Query nearby open incidents in Supabase PostGIS."""
        from app.core.supabase_repo import find_nearby_open_incidents_db

        caller = self._auth.verify_caller(
            token=token,
            allowed_agents=_INCIDENT_ALLOWED,
            required_scope="incident:read",
        )
        rows = await find_nearby_open_incidents_db(lat=lat, lng=lng, radius_m=radius_m)
        return {"agent_id": caller.agent_id, "incidents": rows}

    async def incident_repair_check(
        self,
        *,
        token: str,
        incident_id: uuid.UUID,
    ) -> dict[str, Any]:
        """TOOL-024: Advisory repair verification check (never auto-closes)."""
        from app.core.supabase_repo import check_repair_evidence_db

        caller = self._auth.verify_caller(
            token=token,
            allowed_agents=frozenset({"AG-006"}),
            required_scope="evidence:read",
        )
        result = await check_repair_evidence_db(incident_id=incident_id)
        return {"agent_id": caller.agent_id, "advisory": result}

    async def dossier_create_draft(
        self,
        *,
        token: str,
        incident_id: uuid.UUID,
    ) -> dict[str, Any]:
        """TOOL-016: Draft an authority dossier (always DRAFT_PENDING_APPROVAL)."""
        from app.core.supabase_repo import save_dossier_draft_on_incident_db

        caller = self._auth.verify_caller(
            token=token,
            allowed_agents=_DOSSIER_ALLOWED,
            required_scope="dossier:draft",
        )
        draft = await save_dossier_draft_on_incident_db(incident_id=incident_id)
        return {"agent_id": caller.agent_id, "dossier": draft}
