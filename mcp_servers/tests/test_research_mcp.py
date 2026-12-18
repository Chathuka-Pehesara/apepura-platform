"""TC-022: Tests for MCP-008 External Research MCP SSRF allowlist & private-IP block."""

from __future__ import annotations

import pytest
from mcp_servers.common.auth import McpServiceAuth
from mcp_servers.research_mcp import ResearchMcpServer, SsrfBlockedError


def _make_server() -> tuple[ResearchMcpServer, str]:
    auth = McpServiceAuth(secret_key="test-secret-key-for-research-mcp")
    token = auth.issue_agent_token(agent_id="AG-004", scopes=["research:read"])
    server = ResearchMcpServer(
        auth=auth,
        dns_resolver=lambda host: ["203.94.66.10"] if host == "rda.gov.lk" else ["93.184.216.34"],
        http_fetcher=lambda url: {"url": url, "status": 200, "title": "RDA Sri Lanka"},
    )
    return server, token


def test_tc022_blocks_private_and_metadata_ips() -> None:
    server, token = _make_server()

    for blocked_url in [
        "http://169.254.169.254/latest/meta-data/",
        "http://127.0.0.1:8080/admin",
        "http://10.0.0.5/internal",
        "http://192.168.1.1/",
        "https://evil.example.com/phish",
        "file:///etc/passwd",
    ]:
        with pytest.raises(SsrfBlockedError):
            server.tool_029_fetch_official_page(token=token, url=blocked_url)

    assert len(server.blocked_audit_log) == 6


def test_tc022_allows_allowlisted_public_domain() -> None:
    server, token = _make_server()
    res = server.tool_029_fetch_official_page(token=token, url="https://rda.gov.lk/roads")
    assert res["status"] == 200
    assert res["title"] == "RDA Sri Lanka"

    check = server.tool_032_check_domain_allowlist(token=token, url="https://rda.gov.lk/roads")
    assert check["allowed"] is True
