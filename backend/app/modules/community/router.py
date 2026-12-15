"""FastAPI router for Community Intelligence Endpoints (API-019..024)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.core.audit import AuditService, InMemoryAuditStore
from app.core.rbac import Principal, RoleCode, require_roles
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
from app.modules.community.service import CommunityService, DuplicateConfirmationError

router = APIRouter(tags=["Community"])
_default_community_service = CommunityService(audit=AuditService(store=InMemoryAuditStore()))

_CITIZEN_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
)
_EVIDENCE_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
    RoleCode.AUTHORITY_REP,
)
_WARNING_GUARD = require_roles(
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
    RoleCode.SUPPORT_ADMIN,
)
_ANY_AUTH_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
    RoleCode.AUTHORITY_REP,
    RoleCode.AUTHORITY_ADMIN,
    RoleCode.SUPPORT_ADMIN,
    RoleCode.SUPER_ADMIN,
)


def get_community_service() -> CommunityService:
    """Dependency providing CommunityService."""
    return _default_community_service


@router.post(
    "/incidents/{incident_id}/confirm",
    response_model=ConfirmationResponse,
    status_code=201,
    summary="Confirm Incident (API-019)",
)
async def confirm_incident(
    incident_id: uuid.UUID,
    payload: ConfirmationPayload,
    principal: Principal = Depends(_CITIZEN_GUARD),  # noqa: B008
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> ConfirmationResponse:
    """Confirm an incident once per user (409 on duplicate)."""
    assert principal.user_id is not None
    try:
        return service.confirm_incident(
            incident_id=incident_id,
            user_id=principal.user_id,
            payload=payload,
        )
    except DuplicateConfirmationError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post(
    "/incidents/{incident_id}/evidence",
    status_code=201,
    summary="Attach Additional Evidence (API-020)",
)
async def attach_evidence(
    incident_id: uuid.UUID,
    payload: AdditionalEvidencePayload,
    principal: Principal = Depends(_EVIDENCE_GUARD),  # noqa: B008
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> dict[str, str]:
    """Attach additional citizen or post-repair evidence."""
    assert principal.user_id is not None
    return service.attach_evidence(
        incident_id=incident_id,
        user_id=principal.user_id,
        payload=payload,
    )


@router.get(
    "/incidents/{incident_id}/comments",
    response_model=list[CommentResponse],
    summary="List Incident Comments (API-021)",
)
async def list_comments(
    incident_id: uuid.UUID,
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> list[CommentResponse]:
    """Return visible community comments."""
    return service.list_comments(incident_id)


@router.post(
    "/incidents/{incident_id}/comments",
    response_model=CommentResponse,
    status_code=201,
    summary="Post Incident Comment (API-022)",
)
async def add_comment(
    incident_id: uuid.UUID,
    payload: CommentPayload,
    principal: Principal = Depends(_EVIDENCE_GUARD),  # noqa: B008
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> CommentResponse:
    """Post a moderated community comment."""
    assert principal.user_id is not None
    return service.add_comment(
        incident_id=incident_id,
        user_id=principal.user_id,
        payload=payload,
    )


@router.post(
    "/moderation/flags",
    response_model=AbuseFlagResponse,
    status_code=201,
    summary="Flag Abusive Content (API-023)",
)
async def flag_abuse(
    payload: AbuseFlagPayload,
    principal: Principal = Depends(_ANY_AUTH_GUARD),  # noqa: B008
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> AbuseFlagResponse:
    """Submit an abuse flag for moderator review."""
    assert principal.user_id is not None
    return service.flag_abuse(reporter_id=principal.user_id, payload=payload)


@router.post(
    "/incidents/{incident_id}/safety-warnings",
    response_model=SafetyWarningResponse,
    status_code=201,
    summary="Publish Community Safety Warning (API-024)",
)
async def publish_safety_warning(
    incident_id: uuid.UUID,
    payload: SafetyWarningPayload,
    principal: Principal = Depends(_WARNING_GUARD),  # noqa: B008
    service: CommunityService = Depends(get_community_service),  # noqa: B008
) -> SafetyWarningResponse:
    """Publish a localized Community Safety Warning."""
    return service.publish_safety_warning(
        incident_id=incident_id,
        actor_id=str(principal.user_id),
        payload=payload,
    )
