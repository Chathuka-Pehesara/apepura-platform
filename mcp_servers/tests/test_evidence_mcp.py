"""Contract tests for MCP-006 Evidence Management MCP (TASK-034, TC-023)."""

import sys
import uuid
from pathlib import Path

import pytest

ROOT_DIR = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT_DIR / "backend"
for p in (str(ROOT_DIR), str(BACKEND_DIR)):
    if p not in sys.path:
        sys.path.append(p)

from mcp_servers.common.auth import McpServiceAuth  # noqa: E402
from mcp_servers.evidence_mcp.server import EvidenceMcpServer, MediaQuarantinedError  # noqa: E402

from app.modules.reports.media import EvidenceRecord, InMemoryEvidenceRepository  # noqa: E402


def test_evidence_mcp_blocks_quarantined_media_and_allows_clean() -> None:
    """Verify TC-023: MCP-006 refuses QUARANTINED media and serves CLEAN media."""
    auth = McpServiceAuth(secret_key="mcp-ev-test-secret-32-bytes-long!")
    repo = InMemoryEvidenceRepository()
    clean_id = uuid.uuid4()
    bad_id = uuid.uuid4()

    repo.save(
        EvidenceRecord(
            id=clean_id,
            report_id=uuid.uuid4(),
            media_type="IMAGE",
            mime_type="image/jpeg",
            file_size_bytes=12000,
            storage_key="reports/1/clean.jpeg",
            scan_status="CLEAN",
        )
    )
    repo.save(
        EvidenceRecord(
            id=bad_id,
            report_id=uuid.uuid4(),
            media_type="IMAGE",
            mime_type="image/jpeg",
            file_size_bytes=12000,
            storage_key="reports/1/bad.jpeg",
            scan_status="QUARANTINED",
        )
    )

    server = EvidenceMcpServer(auth=auth, repo=repo)
    tok = auth.issue_agent_token(agent_id="AG-002", scopes=["evidence:read", "evidence:enrich"])

    res = server.get_signed_view_url(token=tok, evidence_id=clean_id)
    assert res["scan_status"] == "CLEAN"

    with pytest.raises(MediaQuarantinedError):
        server.get_signed_view_url(token=tok, evidence_id=bad_id)
