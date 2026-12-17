"""MCP-006: Evidence Management MCP Server (TASK-034, TOOL-021..024, SEC-014)."""

from __future__ import annotations

import uuid
from typing import Any

from app.modules.reports.media import EvidenceRepository
from mcp_servers.common.auth import McpServiceAuth

ALLOWED_AGENTS = frozenset({"AG-001", "AG-002", "AG-005", "AG-006"})


class MediaQuarantinedError(PermissionError):
    """Raised when an agent requests a signed URL for non-CLEAN media (TC-023)."""


class EvidenceMcpServer:
    """Permission-scoped MCP-006 exposing TOOL-021..024."""

    def __init__(self, *, auth: McpServiceAuth, repo: EvidenceRepository) -> None:
        self._auth = auth
        self._repo = repo
        self._vision_meta: dict[uuid.UUID, dict[str, Any]] = {}
        self._transcripts: dict[uuid.UUID, dict[str, str]] = {}

    def _authorize(self, token: str, scope: str) -> None:
        self._auth.verify_caller(
            token=token,
            allowed_agents=ALLOWED_AGENTS,
            required_scope=scope,
        )

    def get_signed_view_url(
        self, *, token: str, evidence_id: uuid.UUID, ttl_seconds: int = 300
    ) -> dict[str, Any]:
        """TOOL-021: evidence.get_signed_view_url (enforces scan_status == 'CLEAN')."""
        self._authorize(token, "evidence:read")
        rec = self._repo.get(evidence_id)
        if rec is None:
            raise LookupError(f"Evidence {evidence_id} not found.")
        if rec.scan_status != "CLEAN":
            raise MediaQuarantinedError(
                f"Evidence {evidence_id} is {rec.scan_status}; only CLEAN media is accessible."
            )
        return {
            "signed_url": f"http://localhost:9000/apepura-media/{rec.storage_key}?ttl={ttl_seconds}",
            "mime_type": rec.mime_type,
            "scan_status": "CLEAN",
        }

    def save_vision_metadata(
        self,
        *,
        token: str,
        evidence_id: uuid.UUID,
        vision_findings: dict[str, Any],
        model_id: str,
    ) -> dict[str, bool]:
        """TOOL-022: evidence.save_vision_metadata."""
        self._authorize(token, "evidence:enrich")
        self._vision_meta[evidence_id] = {"findings": vision_findings, "model_id": model_id}
        return {"saved": True}

    def list_for_incident(
        self, *, token: str, incident_id: uuid.UUID, include_post_repair: bool = True
    ) -> dict[str, Any]:
        """TOOL-023: evidence.list_for_incident."""
        self._authorize(token, "evidence:read")
        _ = (incident_id, include_post_repair)
        return {"evidence": []}

    def save_transcript(
        self,
        *,
        token: str,
        evidence_id: uuid.UUID,
        detected_lang: str,
        transcript: str,
        summary_en: str,
    ) -> dict[str, bool]:
        """TOOL-024: evidence.save_transcript."""
        self._authorize(token, "evidence:enrich")
        self._transcripts[evidence_id] = {
            "detected_lang": detected_lang,
            "transcript": transcript,
            "summary_en": summary_en,
        }
        return {"saved": True}
