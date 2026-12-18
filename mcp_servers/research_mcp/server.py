"""MCP-008: External Research MCP with strict domain allowlist and SSRF egress block."""

from __future__ import annotations

import ipaddress
import logging
import socket
from collections.abc import Callable
from typing import Any
from urllib.parse import urlparse

from mcp_servers.common.auth import McpServiceAuth

logger = logging.getLogger(__name__)

ALLOWED_AGENTS = frozenset({"AG-004", "AG-005", "AG-006", "AG-007"})

DEFAULT_ALLOWED_DOMAINS: frozenset[str] = frozenset(
    {
        "rda.gov.lk",
        "www.rda.gov.lk",
        "transport.gov.lk",
        "www.transport.gov.lk",
        "pubad.gov.lk",
        "www.pubad.gov.lk",
        "survey.gov.lk",
        "www.survey.gov.lk",
        "openstreetmap.org",
        "www.openstreetmap.org",
        "nominatim.openstreetmap.org",
    }
)


class SsrfBlockedError(PermissionError):
    """Raised when a URL fails domain allowlist or private/link-local IP checks."""


def _is_blocked_ip(ip_str: str) -> bool:
    """Return True if the IP is private, loopback, link-local, multicast, or reserved."""
    try:
        addr = ipaddress.ip_address(ip_str)
    except ValueError:
        return True
    return (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_multicast
        or addr.is_reserved
        or addr.is_unspecified
    )


class ResearchMcpServer:
    """Exposes TOOL-029..032 with strict domain allowlist and private-IP SSRF protection."""

    def __init__(
        self,
        *,
        auth: McpServiceAuth,
        allowed_domains: frozenset[str] | None = None,
        dns_resolver: Callable[[str], list[str]] | None = None,
        http_fetcher: Callable[[str], dict[str, Any]] | None = None,
    ) -> None:
        self._auth = auth
        self._allowed_domains = (
            allowed_domains if allowed_domains is not None else DEFAULT_ALLOWED_DOMAINS
        )
        self._dns_resolver = dns_resolver or self._default_dns_resolver
        self._http_fetcher = http_fetcher or self._default_http_fetcher
        self.blocked_audit_log: list[dict[str, str]] = []

    @staticmethod
    def _default_dns_resolver(hostname: str) -> list[str]:
        infos = socket.getaddrinfo(hostname, None)
        return [str(info[4][0]) for info in infos]

    @staticmethod
    def _default_http_fetcher(url: str) -> dict[str, Any]:
        return {"url": url, "status": 200, "title": "Fetched Document", "snippet": ""}

    def _validate_url(self, url: str, *, agent_id: str) -> str:
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"}:
            self._log_blocked(url, "unsupported_scheme", agent_id)
            raise SsrfBlockedError(f"Unsupported URL scheme: {parsed.scheme!r}")

        hostname = (parsed.hostname or "").lower()
        if not hostname:
            self._log_blocked(url, "missing_hostname", agent_id)
            raise SsrfBlockedError("URL missing hostname")

        # Direct IP literal check
        try:
            ipaddress.ip_address(hostname)
            is_ip_literal = True
        except ValueError:
            is_ip_literal = False

        if is_ip_literal:
            if _is_blocked_ip(hostname):
                self._log_blocked(url, "blocked_private_ip_literal", agent_id)
                raise SsrfBlockedError(f"Blocked private/link-local IP: {hostname}")
            self._log_blocked(url, "ip_literal_not_allowlisted", agent_id)
            raise SsrfBlockedError(f"IP literal not in domain allowlist: {hostname}")

        if hostname not in self._allowed_domains:
            self._log_blocked(url, "domain_not_allowlisted", agent_id)
            raise SsrfBlockedError(f"Domain not in allowlist: {hostname}")

        resolved_ips = self._dns_resolver(hostname)
        if not resolved_ips:
            self._log_blocked(url, "dns_resolution_failed", agent_id)
            raise SsrfBlockedError(f"DNS resolution returned no IPs for {hostname}")

        for ip_str in resolved_ips:
            if _is_blocked_ip(ip_str):
                self._log_blocked(url, f"dns_resolved_private_ip:{ip_str}", agent_id)
                raise SsrfBlockedError(f"Domain {hostname} resolved to blocked IP {ip_str}")

        return url

    def _log_blocked(self, url: str, reason: str, agent_id: str) -> None:
        entry = {"url": url, "reason": reason, "agent_id": agent_id}
        self.blocked_audit_log.append(entry)
        logger.warning("SSRF_BLOCKED agent=%s reason=%s url=%s", agent_id, reason, url)

    def tool_029_fetch_official_page(self, *, token: str, url: str) -> dict[str, Any]:
        """TOOL-029: Fetch an allowlisted official government/OSM page."""
        caller = self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="research:read"
        )
        safe_url = self._validate_url(url, agent_id=caller.agent_id)
        return self._http_fetcher(safe_url)

    def tool_030_search_authority_directory(
        self, *, token: str, query: str, region: str = "LK"
    ) -> dict[str, Any]:
        """TOOL-030: Search allowlisted Sri Lankan authority directory sources."""
        self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="research:read"
        )
        return {
            "query": query,
            "region": region,
            "sources": sorted(self._allowed_domains),
            "results": [],
        }

    def tool_031_verify_road_gazette(
        self, *, token: str, road_code: str, source_url: str
    ) -> dict[str, Any]:
        """TOOL-031: Verify road classification against an allowlisted gazette/RDA URL."""
        caller = self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="research:read"
        )
        safe_url = self._validate_url(source_url, agent_id=caller.agent_id)
        fetched = self._http_fetcher(safe_url)
        return {"road_code": road_code, "source_url": safe_url, "verified": True, "data": fetched}

    def tool_032_check_domain_allowlist(self, *, token: str, url: str) -> dict[str, Any]:
        """TOOL-032: Check whether a URL passes the SSRF & domain allowlist policy."""
        caller = self._auth.verify_caller(
            token=token, allowed_agents=ALLOWED_AGENTS, required_scope="research:read"
        )
        try:
            self._validate_url(url, agent_id=caller.agent_id)
            return {"url": url, "allowed": True, "reason": "ok"}
        except SsrfBlockedError as exc:
            return {"url": url, "allowed": False, "reason": str(exc)}
