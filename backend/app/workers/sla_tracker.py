"""Follow-Up SLA Tracker Worker & SK-009 (TASK-050, FR-033, SK-009, TC-039)."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime, timedelta


@dataclass(frozen=True)
class DispatchedIncident:
    """Minimal snapshot of an incident awaiting authority response."""

    incident_id: str
    reference_code: str
    authority_name: str
    dispatched_at: datetime
    has_response: bool = False


@dataclass(frozen=True)
class FollowUpDraft:
    """Follow-up task draft (DB-016) always requiring human approval before send."""

    incident_id: str
    reference_code: str
    authority_name: str
    days_overdue: int
    status: str = "PENDING"
    requires_human_approval: bool = True
    draft_message: str = ""


def build_followup_draft(item: DispatchedIncident, *, days_elapsed: int) -> FollowUpDraft:
    """SK-009: Draft a polite follow-up reminder for an overdue authority dispatch."""
    return FollowUpDraft(
        incident_id=item.incident_id,
        reference_code=item.reference_code,
        authority_name=item.authority_name,
        days_overdue=days_elapsed,
        status="PENDING",
        requires_human_approval=True,
        draft_message=(
            f"Kind reminder regarding incident {item.reference_code} dispatched to "
            f"{item.authority_name} {days_elapsed} days ago. Please share any progress update."
        ),
    )


def scan_overdue_dispatches(
    items: list[DispatchedIncident],
    *,
    sla_days: int = 14,
    now: datetime | None = None,
) -> list[FollowUpDraft]:
    """Identify unanswered dispatched incidents exceeding sla_days and create PENDING drafts."""
    ref_now = now or datetime.now(UTC)
    threshold = timedelta(days=sla_days)
    drafts: list[FollowUpDraft] = []
    for item in items:
        if item.has_response:
            continue
        elapsed = ref_now - item.dispatched_at
        if elapsed > threshold:
            drafts.append(build_followup_draft(item, days_elapsed=elapsed.days))
    return drafts
