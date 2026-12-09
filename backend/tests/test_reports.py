"""Unit tests for Citizen Report Submission & Idempotency (TASK-016, TC-002, TC-003)."""

import uuid

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.geo.service import AdminBoundaryHit, GeoService, InMemoryGeoRepository
from app.modules.reports.schemas import ReportCreatePayload
from app.modules.reports.service import (
    InMemoryEventPublisher,
    InMemoryReportRepository,
    ReportService,
)


def _build_report_service(
    *, ai_enabled: bool = False
) -> tuple[ReportService, InMemoryEventPublisher]:
    colombo_box = (6.85, 6.98, 79.80, 79.92)
    geo_repo = InMemoryGeoRepository(
        regions=[
            (colombo_box, AdminBoundaryHit(adm_level=1, pcode="LK1", name_en="Western")),
            (colombo_box, AdminBoundaryHit(adm_level=3, pcode="LK1103", name_en="Colombo")),
        ]
    )
    publisher = InMemoryEventPublisher()
    svc = ReportService(
        repo=InMemoryReportRepository(),
        geo_service=GeoService(repo=geo_repo, country_code="LK"),
        audit_service=AuditService(store=InMemoryAuditStore()),
        event_publisher=publisher,
        ai_enabled=ai_enabled,
    )
    return svc, publisher


def test_submit_report_succeeds_with_ai_disabled_and_is_idempotent() -> None:
    """Verify TC-002 (AI off) and TC-003 (idempotent retry returns same record)."""
    svc, publisher = _build_report_service(ai_enabled=False)
    reporter_id = uuid.uuid4()
    idem_key = uuid.uuid4()

    payload = ReportCreatePayload(
        idempotency_key=idem_key,
        lat=6.9271,
        lng=79.8612,
        raw_text="Large pothole near junction",
        language="en",
    )

    first = svc.submit_report(reporter_id=reporter_id, payload=payload)
    second = svc.submit_report(reporter_id=reporter_id, payload=payload)

    assert first.report_id == second.report_id
    assert first.incident_id == second.incident_id
    assert first.status == "REPORTED"
    assert first.adm3_pcode == "LK1103"
    assert first.ai_queued is False
    assert len(publisher.events) == 0
    assert len(svc.list_my_reports(reporter_id)) == 1


def test_submit_report_publishes_event_when_ai_enabled() -> None:
    """Verify report.submitted event is published when AI_ENABLED=true."""
    svc, publisher = _build_report_service(ai_enabled=True)
    reporter_id = uuid.uuid4()
    payload = ReportCreatePayload(
        idempotency_key=uuid.uuid4(),
        lat=6.9271,
        lng=79.8612,
        raw_text="පාරේ වළක්",
        language="si",
    )

    res = svc.submit_report(reporter_id=reporter_id, payload=payload)
    assert res.ai_queued is True
    assert len(publisher.events) == 1
    assert publisher.events[0][0] == "report.submitted"
    assert publisher.events[0][1]["report_id"] == str(res.report_id)
