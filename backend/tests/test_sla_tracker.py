"""TC-039: Tests for SLA Tracker Worker & SK-009."""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from app.workers.sla_tracker import DispatchedIncident, scan_overdue_dispatches


def test_tc039_overdue_over_14d_creates_pending_followup() -> None:
    now = datetime(2026, 12, 20, tzinfo=UTC)
    items = [
        DispatchedIncident(
            incident_id="inc-old",
            reference_code="AP-001",
            authority_name="RDA",
            dispatched_at=now - timedelta(days=16),
            has_response=False,
        ),
        DispatchedIncident(
            incident_id="inc-fresh",
            reference_code="AP-002",
            authority_name="PRDA",
            dispatched_at=now - timedelta(days=5),
            has_response=False,
        ),
        DispatchedIncident(
            incident_id="inc-replied",
            reference_code="AP-003",
            authority_name="CMC",
            dispatched_at=now - timedelta(days=20),
            has_response=True,
        ),
    ]

    drafts = scan_overdue_dispatches(items, sla_days=14, now=now)
    assert len(drafts) == 1
    assert drafts[0].reference_code == "AP-001"
    assert drafts[0].days_overdue == 16
    assert drafts[0].status == "PENDING"
    assert drafts[0].requires_human_approval is True
