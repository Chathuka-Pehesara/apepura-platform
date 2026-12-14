"""Incident State Machine & Resolution Verification Gate (TASK-020, FR-032, FR-035, FR-036)."""

from __future__ import annotations

import uuid
from enum import StrEnum

from pydantic import BaseModel, Field

from app.core.audit import ActorType, AuditService


class IncidentStatus(StrEnum):
    """Canonical incident lifecycle states (INCIDENT_LIFECYCLE.md)."""

    REPORTED = "REPORTED"
    TRIAGED = "TRIAGED"
    VERIFIED = "VERIFIED"
    ASSIGNED_TO_AUTHORITY = "ASSIGNED_TO_AUTHORITY"
    IN_PROGRESS = "IN_PROGRESS"
    PENDING_VERIFICATION = "PENDING_VERIFICATION"
    RESOLVED = "RESOLVED"
    REOPENED = "REOPENED"
    ESCALATED = "ESCALATED"
    DUPLICATE = "DUPLICATE"
    REJECTED = "REJECTED"


ALLOWED_TRANSITIONS: dict[IncidentStatus, frozenset[IncidentStatus]] = {
    IncidentStatus.REPORTED: frozenset(
        {IncidentStatus.TRIAGED, IncidentStatus.DUPLICATE, IncidentStatus.REJECTED}
    ),
    IncidentStatus.TRIAGED: frozenset(
        {IncidentStatus.VERIFIED, IncidentStatus.DUPLICATE, IncidentStatus.REJECTED}
    ),
    IncidentStatus.VERIFIED: frozenset(
        {IncidentStatus.ASSIGNED_TO_AUTHORITY, IncidentStatus.DUPLICATE}
    ),
    IncidentStatus.ASSIGNED_TO_AUTHORITY: frozenset(
        {IncidentStatus.IN_PROGRESS, IncidentStatus.ESCALATED}
    ),
    IncidentStatus.IN_PROGRESS: frozenset(
        {IncidentStatus.PENDING_VERIFICATION, IncidentStatus.ESCALATED}
    ),
    IncidentStatus.PENDING_VERIFICATION: frozenset(
        {IncidentStatus.RESOLVED, IncidentStatus.REOPENED}
    ),
    IncidentStatus.RESOLVED: frozenset({IncidentStatus.REOPENED}),
    IncidentStatus.REOPENED: frozenset(
        {IncidentStatus.ASSIGNED_TO_AUTHORITY, IncidentStatus.IN_PROGRESS}
    ),
    IncidentStatus.ESCALATED: frozenset(
        {IncidentStatus.ASSIGNED_TO_AUTHORITY, IncidentStatus.IN_PROGRESS}
    ),
    IncidentStatus.DUPLICATE: frozenset(),
    IncidentStatus.REJECTED: frozenset(),
}


class InvalidTransitionError(ValueError):
    """Raised when a requested status transition violates the state machine (TC-010)."""


class ResolutionGateError(ValueError):
    """Raised when RESOLVED lacks post-repair evidence and human verification (TC-011)."""


class StatusTransitionPayload(BaseModel):
    """Request body for API-016 (PATCH /api/v1/incidents/{id}/status)."""

    target_status: IncidentStatus
    reason: str = Field(default="", max_length=500)
    has_post_repair_evidence: bool = False
    has_human_verification: bool = False


class MergeIncidentPayload(BaseModel):
    """Request body for API-017 (POST /api/v1/incidents/{id}/merge)."""

    parent_incident_id: uuid.UUID
    reason: str = Field(default="Duplicate incident", max_length=500)


class ReopenIncidentPayload(BaseModel):
    """Request body for API-018 (POST /api/v1/incidents/{id}/reopen)."""

    reason: str = Field(min_length=5, max_length=500)


class TransitionResult(BaseModel):
    """Response body for incident state transitions."""

    incident_id: uuid.UUID
    from_status: IncidentStatus
    to_status: IncidentStatus
    parent_incident_id: uuid.UUID | None = None


class IncidentStateMachine:
    """Deterministic state machine enforcing lifecycle invariants and audit logging."""

    def __init__(self, audit: AuditService) -> None:
        self._audit = audit

    def transition(
        self,
        *,
        incident_id: uuid.UUID,
        current_status: IncidentStatus,
        target_status: IncidentStatus,
        actor_id: str,
        actor_type: ActorType = ActorType.HUMAN,
        has_post_repair_evidence: bool = False,
        has_human_verification: bool = False,
        reason: str = "",
    ) -> TransitionResult:
        """Validate and execute an incident status transition."""
        allowed = ALLOWED_TRANSITIONS.get(current_status, frozenset())
        if target_status not in allowed:
            raise InvalidTransitionError(
                f"Transition {current_status} -> {target_status} is not allowed."
            )

        if target_status == IncidentStatus.RESOLVED and not (
            has_post_repair_evidence and has_human_verification
        ):
            raise ResolutionGateError(
                "Cannot mark RESOLVED without post-repair evidence and human verification (FR-035)."
            )

        self._audit.record(
            actor_id=actor_id,
            actor_type=actor_type,
            action="INCIDENT_STATUS_CHANGED",
            entity_type="incidents",
            entity_id=incident_id,
            diff={
                "from_status": current_status.value,
                "to_status": target_status.value,
                "reason": reason,
            },
        )
        return TransitionResult(
            incident_id=incident_id,
            from_status=current_status,
            to_status=target_status,
        )

    def merge_into_parent(
        self,
        *,
        incident_id: uuid.UUID,
        current_status: IncidentStatus,
        parent_incident_id: uuid.UUID,
        actor_id: str,
        reason: str = "Duplicate incident",
    ) -> TransitionResult:
        """Merge an incident into a canonical parent incident (API-017)."""
        if incident_id == parent_incident_id:
            raise InvalidTransitionError("Cannot merge an incident into itself.")
        res = self.transition(
            incident_id=incident_id,
            current_status=current_status,
            target_status=IncidentStatus.DUPLICATE,
            actor_id=actor_id,
            reason=f"Merged into {parent_incident_id}: {reason}",
        )
        return res.model_copy(update={"parent_incident_id": parent_incident_id})

    def reopen(
        self,
        *,
        incident_id: uuid.UUID,
        current_status: IncidentStatus,
        actor_id: str,
        reason: str,
    ) -> TransitionResult:
        """Reopen a RESOLVED or PENDING_VERIFICATION incident (API-018, TC-012)."""
        return self.transition(
            incident_id=incident_id,
            current_status=current_status,
            target_status=IncidentStatus.REOPENED,
            actor_id=actor_id,
            reason=reason,
        )
