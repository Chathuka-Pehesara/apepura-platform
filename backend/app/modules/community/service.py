"""Community Intelligence Service (TASK-021, FR-009, FR-011..014, BR-002)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from app.core.audit import ActorType, AuditService
from app.core.database import generate_uuid7
from app.modules.community.schemas import (
    AbuseFlagPayload,
    AbuseFlagResponse,
    AdditionalEvidencePayload,
    CommentPayload,
    CommentResponse,
    ConfirmationPayload,
    ConfirmationResponse,
    SafetyWarningPayload,
    SafetyWarningResponse,
)


class DuplicateConfirmationError(ValueError):
    """Raised when a user confirms the same incident more than once (TC-007 -> 409)."""


def compute_reliability_score(
    *,
    unique_reporters: int,
    validated_media_count: int,
    persisted_over_24h: bool,
    human_verified: bool,
) -> int:
    """Compute objective Evidence Reliability Score 0..100 (COMMUNITY_WORKFLOWS.md, TC-026)."""
    reporter_pts = min(35, unique_reporters * 7)
    media_pts = min(30, validated_media_count * 10)
    persistence_pts = 15 if persisted_over_24h else 0
    mod_pts = 20 if human_verified else 0
    return min(100, reporter_pts + media_pts + persistence_pts + mod_pts)


@dataclass
class CommunityService:
    """Handles confirmations, evidence links, moderated comments, flags, and warnings."""

    audit: AuditService
    _confirmations: dict[tuple[uuid.UUID, uuid.UUID], ConfirmationResponse] = field(
        default_factory=dict
    )
    _comments: dict[uuid.UUID, list[CommentResponse]] = field(default_factory=dict)
    _flags: dict[uuid.UUID, AbuseFlagResponse] = field(default_factory=dict)
    _warnings: dict[uuid.UUID, list[SafetyWarningResponse]] = field(default_factory=dict)

    def confirm_incident(
        self,
        *,
        incident_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: ConfirmationPayload,
    ) -> ConfirmationResponse:
        """Record single-per-user confirmation (409 on duplicate, TC-007)."""
        key = (incident_id, user_id)
        if key in self._confirmations:
            raise DuplicateConfirmationError("User has already confirmed this incident.")

        unique_count = sum(1 for (inc, _) in self._confirmations if inc == incident_id) + 1
        score = compute_reliability_score(
            unique_reporters=unique_count,
            validated_media_count=1,
            persisted_over_24h=False,
            human_verified=False,
        )
        res = ConfirmationResponse(
            confirmation_id=generate_uuid7(),
            incident_id=incident_id,
            confirmation_type=payload.confirmation_type,
            reliability_score=score,
            created_at=datetime.now(UTC),
        )
        self._confirmations[key] = res
        return res

    def attach_evidence(
        self,
        *,
        incident_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: AdditionalEvidencePayload,
    ) -> dict[str, str]:
        """Link additional citizen or repair evidence to an incident (API-020)."""
        self.audit.record(
            actor_id=str(user_id),
            actor_type=ActorType.HUMAN,
            action="EVIDENCE_ATTACHED",
            entity_type="incidents",
            entity_id=incident_id,
            diff={
                "evidence_id": str(payload.evidence_id),
                "is_post_repair": payload.is_post_repair,
            },
        )
        return {"status": "attached", "evidence_id": str(payload.evidence_id)}

    def add_comment(
        self,
        *,
        incident_id: uuid.UUID,
        user_id: uuid.UUID,
        payload: CommentPayload,
    ) -> CommentResponse:
        """Add a community comment (API-022)."""
        comment = CommentResponse(
            id=generate_uuid7(),
            incident_id=incident_id,
            author_badge=f"Citizen-{str(user_id)[:4]}",
            body=payload.body,
            created_at=datetime.now(UTC),
        )
        self._comments.setdefault(incident_id, []).append(comment)
        return comment

    def list_comments(self, incident_id: uuid.UUID) -> list[CommentResponse]:
        """Return visible (non-hidden) comments for an incident (API-021)."""
        return [c for c in self._comments.get(incident_id, []) if not c.is_hidden]

    def hide_comment(self, *, incident_id: uuid.UUID, comment_id: uuid.UUID, mod_id: str) -> bool:
        """Hide a flagged comment without deleting audit history (TC-038)."""
        for c in self._comments.get(incident_id, []):
            if c.id == comment_id:
                c.is_hidden = True
                self.audit.record(
                    actor_id=mod_id,
                    actor_type=ActorType.HUMAN,
                    action="COMMENT_HIDDEN",
                    entity_type="comments",
                    entity_id=comment_id,
                    diff={"incident_id": str(incident_id)},
                )
                return True
        return False

    def flag_abuse(self, *, reporter_id: uuid.UUID, payload: AbuseFlagPayload) -> AbuseFlagResponse:
        """Create an abuse report flag (API-023, DB-026)."""
        flag = AbuseFlagResponse(
            flag_id=generate_uuid7(),
            created_at=datetime.now(UTC),
        )
        self._flags[flag.flag_id] = flag
        self.audit.record(
            actor_id=str(reporter_id),
            actor_type=ActorType.HUMAN,
            action="ABUSE_FLAGGED",
            entity_type=payload.target_type.lower(),
            entity_id=payload.target_id,
            diff={"reason": payload.reason},
        )
        return flag

    def publish_safety_warning(
        self,
        *,
        incident_id: uuid.UUID,
        actor_id: str,
        payload: SafetyWarningPayload,
    ) -> SafetyWarningResponse:
        """Publish a localized Community Safety Warning (API-024, FR-014)."""
        warning = SafetyWarningResponse(
            warning_id=generate_uuid7(),
            incident_id=incident_id,
            hazard_type=payload.hazard_type,
            messages={str(k): v for k, v in payload.messages.items()},
            created_at=datetime.now(UTC),
        )
        self._warnings.setdefault(incident_id, []).append(warning)
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.HUMAN,
            action="SAFETY_WARNING_PUBLISHED",
            entity_type="incidents",
            entity_id=incident_id,
            diff={"hazard_type": payload.hazard_type},
        )
        return warning
