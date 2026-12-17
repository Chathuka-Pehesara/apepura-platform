"""Contract tests for MCP-001 Geographic Intelligence MCP (TASK-031)."""

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.append(p)

from mcp_servers.common.auth import McpAuthError, McpServiceAuth  # noqa: E402
from mcp_servers.geo_mcp.server import GeoMcpServer  # noqa: E402

from app.modules.geo.service import AdminBoundaryHit, GeoService, InMemoryGeoRepository  # noqa: E402


def test_geo_mcp_tools_enforce_auth_and_return_adm_pcodes() -> None:
    """Verify TOOL-001..004 work for AG-003 and reject unauthorized agents."""
    auth = McpServiceAuth(secret_key="mcp-geo-test-secret-32-bytes-long")
    geo_repo = InMemoryGeoRepository(
        regions=[
            (
                (6.85, 6.98, 79.80, 79.92),
                AdminBoundaryHit(adm_level=3, pcode="LK1103", name_en="Colombo"),
            )
        ]
    )
    server = GeoMcpServer(auth=auth, geo_service=GeoService(repo=geo_repo, country_code="LK"))

    token_ok = auth.issue_agent_token(agent_id="AG-003", scopes=["geo:read"])
    res = server.reverse_geocode(token=token_ok, lat=6.9271, lng=79.8612)
    assert res["adm3_pcode"] == "LK1103"

    token_bad = auth.issue_agent_token(agent_id="AG-002", scopes=["geo:read"])
    with pytest.raises(McpAuthError):
        server.reverse_geocode(token=token_bad, lat=6.9271, lng=79.8612)
