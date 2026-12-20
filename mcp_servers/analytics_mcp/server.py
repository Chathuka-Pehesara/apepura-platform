"""MCP-007: Analytics & Corridor Knowledge Graph MCP enforcing k-anonymity (k >= 3)."""

from __future__ import annotations

from typing import Any

from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-007"})


class AnalyticsMcpServer:
    """Exposes TOOL-025..028 for corridor analytics with k-anonymity protection (SEC-004)."""

    def __init__(self, *, auth: McpServiceAuth, min_k: int = 3) -> None:
        self._auth = auth
        self._min_k = min_k
        self._edges: list[dict[str, Any]] = []

    def tool_025_record_relationship_edge(
        self,
        *,
        token: str,
        source_incident_id: str,
        target_incident_id: str,
        relationship_type: str,
        confidence: float,
    ) -> dict[str, Any]:
        """TOOL-025: Record a directed edge in DB-020 incident_relationships."""
        caller = self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="analytics:write"
        )
        edge = {
            "source_incident_id": source_incident_id,
            "target_incident_id": target_incident_id,
            "relationship_type": relationship_type,
            "confidence": round(max(0.0, min(1.0, confidence)), 3),
            "created_by": caller.agent_id,
        }
        self._edges.append(edge)
        return edge

    def tool_026_list_corridor_edges(self, *, token: str, incident_id: str) -> list[dict[str, Any]]:
        """TOOL-026: List knowledge graph edges connected to an incident."""
        self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="analytics:read"
        )
        return [
            e
            for e in self._edges
            if e["source_incident_id"] == incident_id or e["target_incident_id"] == incident_id
        ]

    def tool_027_aggregate_by_adm3(
        self, *, token: str, counts_by_adm3: dict[str, int]
    ) -> dict[str, int]:
        """TOOL-027: Return ADM3 aggregates suppressing buckets with count < k (SEC-004)."""
        self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="analytics:read"
        )
        return {code: cnt for code, cnt in counts_by_adm3.items() if cnt >= self._min_k}

    def tool_028_get_corridor_hotspot_summary(
        self, *, token: str, road_code: str, incident_count: int
    ) -> dict[str, Any]:
        """TOOL-028: Summarize recurring corridor risk respecting k-anonymity."""
        self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="analytics:read"
        )
        suppressed = incident_count < self._min_k
        return {
            "road_code": road_code,
            "suppressed": suppressed,
            "incident_count": None if suppressed else incident_count,
            "k_threshold": self._min_k,
        }
