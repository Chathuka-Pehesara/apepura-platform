"""Unit tests for MCP Service Auth & Agent Allowlist (TASK-030, SEC-010)."""

import sys
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from mcp_servers.common.auth import (  # noqa: E402
    McpAuthError,
    McpServiceAuth,
    hash_tool_input,
)


def test_mcp_service_auth_allows_authorized_agent_and_blocks_unauthorized() -> None:
    """Verify authorized agent passes and unauthorized agent JWT is rejected 403."""
    auth = McpServiceAuth(secret_key="mcp-internal-test-secret-32-bytes")
    allowed = frozenset({"AG-003", "AG-004"})

    valid_token = auth.issue_agent_token(agent_id="AG-003", scopes=["geo:read"])
    caller = auth.verify_caller(
        token=valid_token,
        allowed_agents=allowed,
        required_scope="geo:read",
    )
    assert caller.agent_id == "AG-003"

    # AG-002 is not in MCP-001 allowlist -> 403
    wrong_agent_token = auth.issue_agent_token(agent_id="AG-002", scopes=["geo:read"])
    with pytest.raises(McpAuthError) as exc_info:
        auth.verify_caller(
            token=wrong_agent_token,
            allowed_agents=allowed,
            required_scope="geo:read",
        )
    assert exc_info.value.status_code == 403

    # Deterministic input hashing for audit logs
    assert len(hash_tool_input({"lat": 6.92, "lng": 79.86})) == 64
