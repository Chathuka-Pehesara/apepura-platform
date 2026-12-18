"""Contract tests for MCP-004 & MCP-005 HITL Gate (TASK-044, TC-019)."""

import sys
import uuid
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.append(str(ROOT_DIR))

from mcp_servers.authority_mcp.server import AuthorityMcpServer  # noqa: E402
from mcp_servers.common.auth import McpServiceAuth  # noqa: E402
from mcp_servers.notify_mcp.server import HitlApprovalRequiredError, NotifyMcpServer  # noqa: E402


def test_mcp005_blocks_unapproved_dispatch_and_allows_signed_hitl() -> None:
    """Verify TC-019: TOOL-017 rejects missing/invalid human_approval_id with 403."""
    auth = McpServiceAuth(secret_key="mcp-hitl-test-secret-32-bytes-ok")
    approval_id = uuid.uuid4()
    auth_mcp = AuthorityMcpServer(auth=auth)
    notify_mcp = NotifyMcpServer(auth=auth, valid_approvals={approval_id})

    tok = auth.issue_agent_token(
        agent_id="AG-005",
        scopes=["authority:read", "dossier:draft", "notify:dispatch_hitl", "notify:draft"],
    )

    draft = auth_mcp.create_dossier_draft(
        token=tok,
        incident_id=uuid.uuid4(),
        authority_id="LK-RDA",
        summary_md="Pothole dossier",
        evidence_ids=["ev-1"],
    )
    assert draft["status"] == "DRAFT_PENDING_APPROVAL"

    with pytest.raises(HitlApprovalRequiredError) as exc_info:
        notify_mcp.send_approved_dossier(
            token=tok,
            dossier_id=uuid.UUID(draft["dossier_id"]),
            human_approval_id=None,
        )
    assert exc_info.value.status_code == 403

    sent = notify_mcp.send_approved_dossier(
        token=tok,
        dossier_id=uuid.UUID(draft["dossier_id"]),
        human_approval_id=approval_id,
    )
    assert sent["status"] == "SENT"
