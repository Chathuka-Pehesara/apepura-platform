"""Contract tests for pluggable authority API adapters (TASK-060)."""

from __future__ import annotations

import pytest

from app.modules.authorities.adapters import (
    AuthorityDispatchPayload,
    MockGovPortalAdapter,
)


def test_mock_gov_adapter_enforces_hitl_and_accepts_approved() -> None:
    adapter = MockGovPortalAdapter()

    unapproved = AuthorityDispatchPayload(
        dossier_id="dos-1",
        reference_code="AP-2026-0101",
        authority_code="RDA-HQ",
        subject="Unapproved draft",
        body_markdown="# Draft",
        approved_by_human=False,
    )
    with pytest.raises(PermissionError, match="HITL approval is required"):
        adapter.submit_dossier(unapproved)

    approved = unapproved.model_copy(update={"approved_by_human": True})
    result = adapter.submit_dossier(approved)
    assert result.accepted is True
    assert result.external_ticket_id == "GOV-AP-2026-0101"
    assert result.adapter_name == "mock-gov-portal"
    assert len(adapter.received_payloads) == 1
