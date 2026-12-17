"""Contract tests for MCP-003 Community Intelligence MCP (TASK-033, TC-027)."""

import sys
import uuid
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from mcp_servers.common.auth import McpServiceAuth  # noqa: E402
from mcp_servers.community_mcp.server import CommunityMcpServer  # noqa: E402


def test_community_mcp_draft_warning_stays_pending_approval() -> None:
    """Verify TC-027: AI safety warning draft stays PENDING_APPROVAL."""
    auth = McpServiceAuth(secret_key="mcp-comm-test-secret-32-bytes-long")
    server = CommunityMcpServer(auth=auth)
    tok = auth.issue_agent_token(
        agent_id="AG-002",
        scopes=["community:read", "warning:draft"],
    )

    draft = server.draft_safety_warning(
        token=tok,
        incident_id=uuid.uuid4(),
        messages={"en": "Bridge washed out", "si": "පාලම කැඩී ඇත", "ta": "பாலம் உடைந்துள்ளது"},
        hazard_type="BRIDGE_COLLAPSE",
    )
    assert draft["status"] == "PENDING_APPROVAL"
