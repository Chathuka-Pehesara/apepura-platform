"""AG-005 & SK-008: Structured Incident Dossier Generator with HITL pause."""

from __future__ import annotations

from datetime import UTC, datetime
from typing import Any

from agents.graphs.intake_graph import IncidentGraphState


def generate_dossier_payload(
    *,
    incident_id: str,
    reference_code: str,
    proposed_authority: dict[str, Any],
    summary_text: str,
    severity: str,
    evidence_count: int = 0,
    confirmation_count: int = 0,
) -> dict[str, Any]:
    """SK-008: Build structured evidence-backed dossier always marked DRAFT_PENDING_APPROVAL."""
    return {
        "incident_id": incident_id,
        "reference_code": reference_code,
        "status": "DRAFT_PENDING_APPROVAL",
        "requires_human_approval": True,
        "recipient_authority": proposed_authority.get("authority_name", "Unknown Authority"),
        "recipient_type": proposed_authority.get("authority_type", "LOCAL_AUTHORITY"),
        "authority_is_confirmed": False,  # BR-012
        "severity": severity,
        "evidence_count": evidence_count,
        "confirmation_count": confirmation_count,
        "subject": f"[{reference_code}] Road Infrastructure Report — {severity} Priority",
        "body_markdown": (
            f"# Incident Dossier: {reference_code}\n\n"
            f"- **Severity (AI-assisted estimate):** {severity}\n"
            f"- **Proposed Authority (unconfirmed):** "
            f"{proposed_authority.get('authority_name', 'Unknown')}\n"
            f"- **Evidence items:** {evidence_count}\n"
            f"- **Community confirmations:** {confirmation_count}\n\n"
            f"## Verified Summary\n{summary_text}\n"
        ),
        "generated_at": datetime.now(UTC).isoformat(),
    }


def ag005_node(state: IncidentGraphState) -> dict[str, Any]:
    """AG-005 LangGraph node: prepare dossier draft and pause for HITL approval."""
    proposed = state.get("proposed_authority") or {}
    dossier = generate_dossier_payload(
        incident_id=str(state.get("incident_id", "unknown")),
        reference_code=str(state.get("reference_code", "AP-DRAFT")),
        proposed_authority=proposed,
        summary_text=str(state.get("normalized_text", "")),
        severity=str(state.get("severity", "MEDIUM")),
    )
    return {
        "dossier_draft": dossier,
        "hitl_status": "AWAITING_HUMAN_APPROVAL",
    }
