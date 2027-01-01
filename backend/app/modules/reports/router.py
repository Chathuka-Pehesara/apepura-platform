"""FastAPI router for Citizen Report Submission & History (API-009, API-011)."""

import uuid

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile

from app.core.audit import AuditService, InMemoryAuditStore
from app.core.config import get_settings
from app.core.rate_limit import RateLimitRule, rate_limit_dependency
from app.core.rbac import Principal, RoleCode, require_roles
from app.core.supabase_repo import (
    create_report_and_incident_db,
    delete_my_resolved_report_db,
    find_nearby_open_incidents_db,
    list_my_reports_db,
    upload_report_photo_db,
)
from app.modules.admin.agent_runner import run_live_triage
from app.modules.admin.agents import get_agent_ops_service
from app.modules.geo.service import (
    AdminBoundaryHit,
    GeoOutOfBoundsError,
    GeoService,
    InMemoryGeoRepository,
)
from app.modules.incidents.router import _default_read_repo as _incident_read_repo
from app.modules.incidents.schemas import IncidentDetailResponse, IncidentTimelineEvent
from app.modules.reports.schemas import (
    MyReportSummary,
    ReportCreatedResponse,
    ReportCreatePayload,
)
from app.modules.reports.service import (
    InMemoryEventPublisher,
    InMemoryReportRepository,
    ReportService,
)

router = APIRouter(prefix="/reports", tags=["Reports"])

_REPORT_RATE_LIMIT = RateLimitRule(name="report_submit", capacity=10, refill_per_second=0.2)
_REPORTER_GUARD = require_roles(
    RoleCode.CITIZEN,
    RoleCode.CONTRIBUTOR,
    RoleCode.MODERATOR,
    RoleCode.VERIFIED_REP,
    RoleCode.SUPPORT_ADMIN,
    RoleCode.SUPER_ADMIN,
)
_default_repo = InMemoryReportRepository()
_default_audit = AuditService(store=InMemoryAuditStore())
_default_publisher = InMemoryEventPublisher()
_default_geo_repo = InMemoryGeoRepository(
    regions=[
        (
            (5.85, 9.90, 79.50, 81.95),
            AdminBoundaryHit(adm_level=1, pcode="LK1", name_en="Western"),
        )
    ]
)


def get_report_service() -> ReportService:
    """Dependency providing ReportService configured from Settings."""
    cfg = get_settings()
    return ReportService(
        repo=_default_repo,
        geo_service=GeoService(repo=_default_geo_repo, country_code=cfg.country_code),
        audit_service=_default_audit,
        event_publisher=_default_publisher,
        ai_enabled=cfg.ai_enabled,
    )


@router.post(
    "",
    response_model=ReportCreatedResponse,
    status_code=201,
    summary="Submit Citizen Report (API-009)",
    dependencies=[Depends(rate_limit_dependency(_REPORT_RATE_LIMIT))],
)
async def submit_report(
    payload: ReportCreatePayload,
    principal: Principal = Depends(_REPORTER_GUARD),  # noqa: B008
    service: ReportService = Depends(get_report_service),  # noqa: B008
) -> ReportCreatedResponse:
    """Persist DB-005 + initial DB-006 idempotently with deterministic geo."""
    assert principal.user_id is not None
    cfg = get_settings()
    if cfg.environment != "test":
        road_class = str(payload.category_attributes.get("road_class", "R"))
        nearby_dups: list[dict[str, object]] = []
        if get_agent_ops_service().is_enabled("AG-003"):
            try:
                nearby = await find_nearby_open_incidents_db(
                    lat=payload.lat, lng=payload.lng, radius_m=100, limit=5
                )
                nearby_dups = [
                    {
                        "id": str(item["id"]),
                        "reference_code": str(item["reference_code"]),
                        "distance_m": float(str(item["distance_m"])),
                    }
                    for item in nearby
                ]
            except Exception:
                nearby_dups = []

        triage: dict[str, object] | None = None
        if cfg.ai_enabled and get_agent_ops_service().is_enabled("AG-002"):
            from agents.llm_client import resolve_llm_config
            from agents.nodes.ag002_multimodal import scrub_pii
            from agents.tool_agent import run_tool_calling_agent

            llm_cfg = resolve_llm_config(cfg)
            if llm_cfg is not None:
                triage = run_tool_calling_agent(
                    config=llm_cfg,
                    scrubbed_text=scrub_pii(payload.raw_text),
                    road_class=road_class,
                    language=payload.language,
                    nearby_lookup=lambda: nearby_dups,
                )

        if triage is None:
            triage = run_live_triage(raw_text=payload.raw_text, road_class=road_class)
            triage["possible_duplicates"] = nearby_dups
        return await create_report_and_incident_db(
            reporter_id=principal.user_id,
            payload=payload,
            ai_enabled=cfg.ai_enabled,
            triage_result=triage,
        )
    try:
        created = service.submit_report(reporter_id=principal.user_id, payload=payload)
    except GeoOutOfBoundsError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    _incident_read_repo.seed_incident(
        IncidentDetailResponse(
            id=created.incident_id,
            reference_code=created.reference_code,
            category_code=payload.category_code,
            status=created.status,
            severity="MEDIUM",
            lat=payload.lat,
            lng=payload.lng,
            adm3_pcode=created.adm3_pcode,
            road_name=created.road_name or f"{payload.lat:.4f}, {payload.lng:.4f}",
            reliability_score=50,
            created_at=created.created_at,
            evidence_count=0,
            confirmation_count=0,
            is_ai_triaged=False,
        ),
        timeline=[
            IncidentTimelineEvent(
                id=uuid.uuid4(),
                action="REPORTED",
                from_status=None,
                to_status=created.status,
                actor_type="HUMAN",
                notes="Citizen report submitted.",
                created_at=created.created_at,
            )
        ],
    )
    return created


@router.get(
    "/mine",
    response_model=list[MyReportSummary],
    summary="List My Submitted Reports (API-011)",
)
async def list_my_reports(
    principal: Principal = Depends(_REPORTER_GUARD),  # noqa: B008
    service: ReportService = Depends(get_report_service),  # noqa: B008
) -> list[MyReportSummary]:
    """Return reports submitted by the authenticated citizen."""
    assert principal.user_id is not None
    if get_settings().environment != "test":
        return await list_my_reports_db(principal.user_id)
    return service.list_my_reports(principal.user_id)


_ALLOWED_IMAGE_TYPES = frozenset({"image/jpeg", "image/png", "image/webp"})
_MAX_UPLOAD_BYTES = 5 * 1024 * 1024


@router.post(
    "/{report_id}/photos",
    summary="Upload Photo to Your Own Report (Supabase Storage)",
)
async def upload_report_photo(
    report_id: uuid.UUID,
    file: UploadFile = File(...),  # noqa: B008
    principal: Principal = Depends(_REPORTER_GUARD),  # noqa: B008
) -> dict[str, object]:
    """Attach a photo to a report owned by the signed-in user and persist in Supabase Storage."""
    assert principal.user_id is not None
    content_type = (file.content_type or "image/jpeg").lower()
    if content_type not in _ALLOWED_IMAGE_TYPES:
        raise HTTPException(
            status_code=415, detail="Only JPEG, PNG, and WebP images are supported."
        )
    data = await file.read()
    if not data or len(data) > _MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail="Image must be between 1 byte and 5 MB.")
    try:
        uploaded = await upload_report_photo_db(
            report_id=report_id,
            owner_id=principal.user_id,
            file_bytes=data,
            content_type=content_type,
            filename=file.filename or "photo.jpg",
        )
        cfg = get_settings()
        if cfg.ai_enabled and get_agent_ops_service().is_enabled("AG-002"):
            from agents.llm_client import analyze_image_with_llm, resolve_llm_config

            llm_cfg = resolve_llm_config(cfg)
            if llm_cfg is not None:
                vision = analyze_image_with_llm(
                    config=llm_cfg, image_bytes=data, content_type=content_type
                )
                if vision is not None:
                    uploaded["vision_analysis"] = vision
        return uploaded
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc


@router.delete(
    "/{report_id}",
    status_code=204,
    summary="Delete Your Own Resolved Report",
)
async def delete_my_resolved_report(
    report_id: uuid.UUID,
    principal: Principal = Depends(_REPORTER_GUARD),  # noqa: B008
) -> None:
    """Allow citizens to permanently delete their own reports once RESOLVED."""
    assert principal.user_id is not None
    if get_settings().environment == "test":
        raise HTTPException(status_code=501, detail="Delete requires hosted database mode.")
    try:
        await delete_my_resolved_report_db(report_id=report_id, owner_id=principal.user_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except PermissionError as exc:
        raise HTTPException(status_code=403, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
