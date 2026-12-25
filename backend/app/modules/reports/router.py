"""FastAPI router for Citizen Report Submission & History (API-009, API-011)."""

import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.core.audit import AuditService, InMemoryAuditStore
from app.core.config import get_settings
from app.core.rate_limit import RateLimitRule, rate_limit_dependency
from app.core.rbac import Principal, RoleCode, require_roles
from app.core.supabase_repo import create_report_and_incident_db, list_my_reports_db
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
        return await create_report_and_incident_db(
            reporter_id=principal.user_id,
            payload=payload,
            ai_enabled=cfg.ai_enabled,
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
