"""Contract tests for MCP-002 Incident Management MCP (TASK-032)."""

import sys
import uuid
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.append(p)

from mcp_servers.common.auth import McpServiceAuth  # noqa: E402
from mcp_servers.incident_mcp.server import IncidentMcpServer  # noqa: E402

from app.modules.incidents.service import (  # noqa: E402
    IncidentReadService,
    InMemoryIncidentReadRepository,
)


def test_incident_mcp_taxonomy_and_link_report() -> None:
    """Verify TOOL-005..008 work with scoped JWTs."""
    auth = McpServiceAuth(secret_key="mcp-inc-test-secret-32-bytes-long")
    server = IncidentMcpServer(
        auth=auth,
        read_service=IncidentReadService(repo=InMemoryIncidentReadRepository()),
    )
    tok = auth.issue_agent_token(
        agent_id="AG-003",
        scopes=["incident:read", "incident:triage_write"],
    )

    tax = server.get_taxonomy(token=tok)
    assert tax["categories"][0]["code"] == "ROAD_INFRASTRUCTURE"

    linked = server.link_report(
        token=tok,
        report_id=uuid.uuid4(),
        incident_id=uuid.uuid4(),
        confidence=0.92,
        rationale="Same pothole within 18m",
    )
    assert linked["linked"] is True
