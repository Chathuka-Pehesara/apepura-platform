"""FastAPI router for Public Incident Map, Nearby & Detail APIs (API-012..015)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.audit import AuditService, InMemoryAuditStore
from app.core.config import get_settings
from app.core.rbac import Principal, RoleCode, require_roles
from app.core.supabase_repo import (
    check_repair_evidence_db,
    find_nearby_open_incidents_db,
    get_incident_detail_db,
    list_public_incidents_db,
    save_dossier_draft_on_incident_db,
    transition_incident_status_db,
)
from app.modules.admin.agents import get_agent_ops_service
from app.modules.incidents.fsm import (
    IncidentStateMachine,
    IncidentStatus,
    InvalidTransitionError,
    MergeIncidentPayload,
    ReopenIncidentPayload,
    ResolutionGateError,
    StatusTransitionPayload,
    TransitionResult,
)
from app.modules.incidents.schemas import (
    IncidentDetailResponse,
    IncidentTimelineEvent,
    NearbyIncidentItem,
    PublicIncidentPin,
)
from app.modules.incidents.service import (
    IncidentNotFoundError,
    IncidentReadService,
    InMemoryIncidentReadRepository,
)

router = APIRouter(prefix="/incidents", tags=["Incidents"])
_default_read_repo = InMemoryIncidentReadRepository()
_default_fsm = IncidentStateMachine(audit=AuditService(store=InMemoryAuditStore()))
_STATUS_GUARD = require_roles(
    RoleCode.MODERATOR,
    RoleCode.AUTHORITY_REP,
    RoleCode.SUPPORT_ADMIN,
    RoleCode.SUPER_ADMIN,
)
_MERGE_GUARD = require_roles(RoleCode.MODERATOR, RoleCode.SUPPORT_ADMIN, RoleCode.SUPER_ADMIN)
_REOPEN_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
    RoleCode.SUPPORT_ADMIN,
)


def get_incident_read_service() -> IncidentReadService:
    """Dependency providing IncidentReadService."""
    return IncidentReadService(repo=_default_read_repo)


@router.get(
    "",
    response_model=list[PublicIncidentPin],
    summary="List Public Incidents by BBox (API-012)",
)
async def list_incidents(
    min_lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    min_lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    max_lat: float | None = Query(default=None, ge=-90.0, le=90.0),
    max_lng: float | None = Query(default=None, ge=-180.0, le=180.0),
    status: str | None = Query(default=None),
    category_code: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=100),
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[PublicIncidentPin]:
    """Return anonymized incident pins for map viewport (zero PII)."""
    if get_settings().environment != "test":
        return await list_public_incidents_db(limit=limit)
    return service.list_incidents(
        min_lat=min_lat,
        min_lng=min_lng,
        max_lat=max_lat,
        max_lng=max_lng,
        status=status,
        category_code=category_code,
        limit=limit,
    )


@router.get(
    "/nearby",
    response_model=list[NearbyIncidentItem],
    summary="Find Nearby Open Incidents (API-013)",
)
async def get_nearby_incidents(
    lat: float = Query(ge=-90.0, le=90.0),
    lng: float = Query(ge=-180.0, le=180.0),
    radius_m: int = Query(default=100, ge=10, le=5000),
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[NearbyIncidentItem]:
    """Return open incidents within radius_m for pre-submission duplicate check."""
    if get_settings().environment != "test":
        rows = await find_nearby_open_incidents_db(lat=lat, lng=lng, radius_m=radius_m)
        return [NearbyIncidentItem.model_validate(row) for row in rows]
    return service.find_nearby(lat=lat, lng=lng, radius_m=radius_m)


@router.get(
    "/{incident_id}/repair-check",
    summary="Check Repair Evidence Readiness (AG-006 Advisory)",
)
async def get_incident_repair_check(
    incident_id: uuid.UUID,
) -> dict[str, object]:
    """Evaluate pre- and post-repair evidence as advisory only (never auto-closes)."""
    if get_settings().environment != "test":
        if not get_agent_ops_service().is_enabled("AG-006"):
            return {
                "recommendation": "AGENT_DISABLED",
                "visual_repair_score": 0.0,
                "community_resolved_confirmations": 0,
                "community_disputed_count": 0,
                "auto_closed": False,
                "requires_moderator_decision": True,
                "rationale": "Repair verification assistant is currently paused by admin.",
            }
        return await check_repair_evidence_db(incident_id=incident_id)
    return {
        "recommendation": "INSUFFICIENT_EVIDENCE",
        "visual_repair_score": 0.0,
        "community_resolved_confirmations": 0,
        "community_disputed_count": 0,
        "auto_closed": False,
        "requires_moderator_decision": True,
        "rationale": "Both pre-repair and post-repair photos are required for verification.",
    }


@router.get(
    "/{incident_id}",
    response_model=IncidentDetailResponse,
    summary="Get Public Incident Detail (API-014)",
)
async def get_incident_detail(
    incident_id: uuid.UUID,
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> IncidentDetailResponse:
    """Return anonymized incident detail (zero reporter PII)."""
    if get_settings().environment != "test":
        detail = await get_incident_detail_db(incident_id)
        if detail is None:
            raise HTTPException(status_code=404, detail="Incident not found.")
        return detail  # type: ignore[return-value]
    try:
        return service.get_detail(incident_id)
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get(
    "/{incident_id}/timeline",
    response_model=list[IncidentTimelineEvent],
    summary="Get Incident Timeline (API-015)",
)
async def get_incident_timeline(
    incident_id: uuid.UUID,
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> list[IncidentTimelineEvent]:
    """Return chronological status/audit timeline for an incident."""
    try:
        return service.get_timeline(incident_id)
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.patch(
    "/{incident_id}/status",
    response_model=TransitionResult,
    summary="Transition Incident Status (API-016)",
)
async def transition_incident_status(
    incident_id: uuid.UUID,
    payload: StatusTransitionPayload,
    principal: Principal = Depends(_STATUS_GUARD),  # noqa: B008
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> TransitionResult:
    """Enforce state machine and RESOLVED verification gate (FR-032, FR-035)."""
    if get_settings().environment != "test":
        try:
            updated = await transition_incident_status_db(
                incident_id=incident_id,
                target_status=str(payload.target_status),
            )
            if str(updated["status"]) == "VERIFIED" and get_agent_ops_service().is_enabled(
                "AG-005"
            ):
                await save_dossier_draft_on_incident_db(incident_id=incident_id)
            return TransitionResult(
                incident_id=incident_id,
                from_status=IncidentStatus(str(updated["previous_status"])),
                to_status=IncidentStatus(str(updated["status"])),
            )
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
        except ValueError as exc:
            raise HTTPException(status_code=409, detail=str(exc)) from exc
    try:
        detail = service.get_detail(incident_id)
        return _default_fsm.transition(
            incident_id=incident_id,
            current_status=IncidentStatus(detail.status),
            target_status=payload.target_status,
            actor_id=str(principal.user_id),
            has_post_repair_evidence=payload.has_post_repair_evidence,
            has_human_verification=payload.has_human_verification,
            reason=payload.reason,
        )
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except (InvalidTransitionError, ResolutionGateError) as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/{incident_id}/merge",
    response_model=TransitionResult,
    summary="Merge Duplicate Incident (API-017)",
)
async def merge_incident(
    incident_id: uuid.UUID,
    payload: MergeIncidentPayload,
    principal: Principal = Depends(_MERGE_GUARD),  # noqa: B008
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> TransitionResult:
    """Mark incident as DUPLICATE of parent_incident_id."""
    try:
        detail = service.get_detail(incident_id)
        return _default_fsm.merge_into_parent(
            incident_id=incident_id,
            current_status=IncidentStatus(detail.status),
            parent_incident_id=payload.parent_incident_id,
            actor_id=str(principal.user_id),
            reason=payload.reason,
        )
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidTransitionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.post(
    "/{incident_id}/reopen",
    response_model=TransitionResult,
    summary="Reopen Resolved Incident (API-018)",
)
async def reopen_incident(
    incident_id: uuid.UUID,
    payload: ReopenIncidentPayload,
    principal: Principal = Depends(_REOPEN_GUARD),  # noqa: B008
    service: IncidentReadService = Depends(get_incident_read_service),  # noqa: B008
) -> TransitionResult:
    """Reopen a RESOLVED incident with reason (FR-036)."""
    try:
        detail = service.get_detail(incident_id)
        return _default_fsm.reopen(
            incident_id=incident_id,
            current_status=IncidentStatus(detail.status),
            actor_id=str(principal.user_id),
            reason=payload.reason,
        )
    except IncidentNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidTransitionError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
