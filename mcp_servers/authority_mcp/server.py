"""MCP-004: Authority Directory MCP Server (TASK-044, TOOL-013..016)."""

from __future__ import annotations

import uuid
from typing import Any

from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-004", "AG-005"})


class AuthorityMcpServer:
    """Permission-scoped MCP-004 exposing TOOL-013..016."""

    def __init__(self, *, auth: McpServiceAuth) -> None:
        self._auth = auth
        self._dossiers: dict[uuid.UUID, dict[str, Any]] = {}

    def _authorize(self, token: str, scope: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope=scope,
        )

    def lookup_by_jurisdiction(
        self, *, token: str, adm3_pcode: str, road_class: str, category_code: str = "ROAD"
    ) -> dict[str, Any]:
        """TOOL-013: authority.lookup_by_jurisdiction."""
        self._authorize(token, "authority:read")
        _ = category_code
        if road_class in ("E", "A", "B"):
            return {
                "candidates": [
                    {
                        "authority_id": "LK-RDA",
                        "name": "Road Development Authority (RDA)",
                        "priority_rank": 1,
                    }
                ]
            }
        if road_class in ("C", "D"):
            return {
                "candidates": [
                    {
                        "authority_id": f"{adm3_pcode[:3]}-PRDA",
                        "name": "Provincial Road Development Authority (PRDA)",
                        "priority_rank": 1,
                    }
                ]
            }
        return {
            "candidates": [
                {
                    "authority_id": f"{adm3_pcode}-LA",
                    "name": f"Local Authority ({adm3_pcode})",
                    "priority_rank": 1,
                }
            ]
        }

    def search_directory(self, *, token: str, query: str) -> dict[str, Any]:
        """TOOL-014: authority.search_directory."""
        self._authorize(token, "authority:read")
        _ = query
        return {"authorities": []}

    def create_dossier_draft(
        self,
        *,
        token: str,
        incident_id: uuid.UUID,
        authority_id: str,
        summary_md: str,
        evidence_ids: list[str],
    ) -> dict[str, Any]:
        """TOOL-015: authority.create_dossier_draft (always DRAFT_PENDING_APPROVAL)."""
        self._authorize(token, "dossier:draft")
        dossier_id = uuid.uuid4()
        self._dossiers[dossier_id] = {
            "dossier_id": str(dossier_id),
            "incident_id": str(incident_id),
            "authority_id": authority_id,
            "summary_md": summary_md,
            "evidence_ids": evidence_ids,
            "status": "DRAFT_PENDING_APPROVAL",
        }
        return {"dossier_id": str(dossier_id), "status": "DRAFT_PENDING_APPROVAL"}

    def get_communications(self, *, token: str, incident_id: uuid.UUID) -> dict[str, Any]:
        """TOOL-016: authority.get_communications."""
        self._authorize(token, "authority:read")
        _ = incident_id
        return {"communications": []}
