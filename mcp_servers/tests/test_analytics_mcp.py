"""TC-028: Tests for MCP-007 Analytics MCP & k-anonymity enforcement."""

from __future__ import annotations

from mcp_servers.analytics_mcp import AnalyticsMcpServer
from mcp_servers.common.auth import McpServiceAuth


def test_tc028_edges_and_k_anonymity() -> None:
    auth = McpServiceAuth(secret_key="test-secret-analytics-mcp")
    token = auth.issue_agent_token(agent_id="AG-007", scopes=["analytics:read", "analytics:write"])
    server = AnalyticsMcpServer(auth=auth, min_k=3)

    edge = server.tool_025_record_relationship_edge(
        token=token,
        source_incident_id="drain-1",
        target_incident_id="flood-1",
        relationship_type="POSSIBLE_CAUSE",
        confidence=0.86,
    )
    assert edge["relationship_type"] == "POSSIBLE_CAUSE"
    assert len(server.tool_026_list_corridor_edges(token=token, incident_id="drain-1")) == 1

    agg = server.tool_027_aggregate_by_adm3(
        token=token,
        counts_by_adm3={"LK1101": 5, "LK1102": 2, "LK2101": 3},
    )
    assert agg == {"LK1101": 5, "LK2101": 3}

    suppressed = server.tool_028_get_corridor_hotspot_summary(
        token=token, road_code="A1", incident_count=2
    )
    assert suppressed["suppressed"] is True
    assert suppressed["incident_count"] is None
