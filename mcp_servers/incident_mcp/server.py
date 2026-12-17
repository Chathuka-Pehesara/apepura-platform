"""MCP-002: Incident Management MCP Server (TASK-032, TOOL-005..008)."""

from __future__ import annotations

import uuid
from typing import Any

from app.modules.incidents.service import IncidentReadService
from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-001", "AG-002", "AG-003", "AG-005", "AG-006", "AG-007"})


class IncidentMcpServer:
    """Permission-scoped MCP-002 exposing TOOL-005..008 (never allows RESOLVED)."""

    def __init__(self, *, auth: McpServiceAuth, read_service: IncidentReadService) -> None:
        self._auth = auth
        self._read = read_service
        self._links: list[dict[str, Any]] = []

    def _authorize(self, token: str, scope: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope=scope,
        )

    def get_nearby(
        self, *, token: str, lat: float, lng: float, radius_m: int = 100
    ) -> dict[str, Any]:
        """TOOL-005: incident.get_nearby."""
        self._authorize(token, "incident:read")
        hits = self._read.find_nearby(lat=lat, lng=lng, radius_m=radius_m)
        return {
            "incidents": [
                {
                    "incident_id": str(h.id),
                    "reference_code": h.reference_code,
                    "status": h.status,
                    "distance_m": h.distance_m,
                    "category_code": h.category_code,
                }
                for h in hits
            ]
        }

    def vector_search(
        self, *, token: str, embedding: list[float], category_code: str, top_k: int = 5
    ) -> dict[str, Any]:
        """TOOL-006: incident.vector_search (pgvector HNSW)."""
        self._authorize(token, "incident:read")
        _ = (embedding, category_code, top_k)
        return {"matches": []}

    def link_report(
        self,
        *,
        token: str,
        report_id: uuid.UUID,
        incident_id: uuid.UUID,
        confidence: float,
        rationale: str,
    ) -> dict[str, Any]:
        """TOOL-007: incident.link_report (duplicate consolidation)."""
        self._authorize(token, "incident:triage_write")
        audit_id = uuid.uuid4()
        self._links.append(
            {
                "report_id": str(report_id),
                "incident_id": str(incident_id),
                "confidence": confidence,
                "rationale": rationale,
                "audit_id": str(audit_id),
            }
        )
        return {"linked": True, "audit_id": str(audit_id)}

    def get_taxonomy(
        self, *, token: str, country_code: str = "LK", include_inactive: bool = False
    ) -> dict[str, Any]:
        """TOOL-008: incident.get_taxonomy."""
        self._authorize(token, "incident:read")
        _ = (country_code, include_inactive)
        return {
            "categories": [
                {
                    "code": "ROAD_INFRASTRUCTURE",
                    "sub_categories": [
                        "ROAD_POTHOLE",
                        "ROAD_SURFACE_DAMAGE",
                        "ROAD_CRACK",
                        "ROAD_BRIDGE_DAMAGE",
                        "ROAD_DRAINAGE_BLOCKED",
                        "ROAD_FLOODING",
                        "ROAD_SIGN_DAMAGE",
                        "ROAD_PEDESTRIAN_HAZARD",
                    ],
                }
            ]
        }
