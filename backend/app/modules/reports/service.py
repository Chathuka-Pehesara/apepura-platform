"""Citizen Report Submission & Idempotency Service (TASK-016, FR-003, FR-015, BR-007)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol

from app.core.audit import ActorType, AuditService
from app.core.database import generate_uuid7
from app.core.telemetry import inject_trace_context
from app.modules.geo.service import GeoService
from app.modules.reports.schemas import (
    MyReportSummary,
    ReportCreatedResponse,
    ReportCreatePayload,
)


class ReportRepository(Protocol):
    """Persistence interface for Citizen Reports (DB-005) and initial Incidents (DB-006)."""

    def get_by_idempotency_key(self, key: uuid.UUID) -> ReportCreatedResponse | None:
        """Return previously created report response if idempotency_key exists."""
        ...

    def save_report_and_incident(
        self,
        *,
        reporter_id: uuid.UUID,
        payload: ReportCreatePayload,
        response: ReportCreatedResponse,
    ) -> None:
        """Persist DB-005 and initial DB-006 atomically."""
        ...

    def list_by_reporter(self, reporter_id: uuid.UUID) -> list[MyReportSummary]:
        """Return reports submitted by reporter_id."""
        ...


class EventPublisher(Protocol):
    """Async domain event publisher interface (Redis Streams / ARQ)."""

    def publish(self, event_name: str, payload: dict[str, Any]) -> None:
        """Publish a domain event."""
        ...


@dataclass
class InMemoryEventPublisher:
    """In-memory event publisher for testing without Redis/Docker."""

    events: list[tuple[str, dict[str, Any]]] = field(default_factory=list)

    def publish(self, event_name: str, payload: dict[str, Any]) -> None:
        self.events.append((event_name, payload))


@dataclass
class InMemoryReportRepository:
    """In-memory report & incident store for unit testing without PostgreSQL."""

    _by_idempotency: dict[uuid.UUID, ReportCreatedResponse] = field(default_factory=dict)
    _by_reporter: dict[uuid.UUID, list[MyReportSummary]] = field(default_factory=dict)

    def get_by_idempotency_key(self, key: uuid.UUID) -> ReportCreatedResponse | None:
        return self._by_idempotency.get(key)

    def save_report_and_incident(
        self,
        *,
        reporter_id: uuid.UUID,
        payload: ReportCreatePayload,
        response: ReportCreatedResponse,
    ) -> None:
        self._by_idempotency[payload.idempotency_key] = response
        summary = MyReportSummary(
            report_id=response.report_id,
            incident_id=response.incident_id,
            reference_code=response.reference_code,
            category_code=payload.category_code,
            status=response.status,
            created_at=response.created_at,
        )
        self._by_reporter.setdefault(reporter_id, []).append(summary)

    def list_by_reporter(self, reporter_id: uuid.UUID) -> list[MyReportSummary]:
        return list(self._by_reporter.get(reporter_id, []))


class ReportService:
    """Handles report intake, idempotency, deterministic geo, and optional AI eventing."""

    def __init__(
        self,
        *,
        repo: ReportRepository,
        geo_service: GeoService,
        audit_service: AuditService,
        event_publisher: EventPublisher,
        ai_enabled: bool = False,
    ) -> None:
        self._repo = repo
        self._geo = geo_service
        self._audit = audit_service
        self._publisher = event_publisher
        self._ai_enabled = ai_enabled

    def submit_report(
        self, *, reporter_id: uuid.UUID, payload: ReportCreatePayload
    ) -> ReportCreatedResponse:
        """Persist DB-005 + DB-006 idempotently and work 100% with AI off (TC-002, TC-003)."""
        existing = self._repo.get_by_idempotency_key(payload.idempotency_key)
        if existing is not None:
            return existing

        geo = self._geo.reverse_geocode_and_snap(
            lat=payload.lat,
            lng=payload.lng,
            gps_accuracy_m=payload.gps_accuracy_m,
            location_source=payload.location_source,
        )

        report_id = generate_uuid7()
        incident_id = generate_uuid7()
        ref_code = f"R2R-{str(incident_id).split('-')[0].upper()}"

        response = ReportCreatedResponse(
            report_id=report_id,
            incident_id=incident_id,
            reference_code=ref_code,
            status="REPORTED",
            adm1_pcode=geo.adm1_pcode,
            adm2_pcode=geo.adm2_pcode,
            adm3_pcode=geo.adm3_pcode,
            adm4_pcode=geo.adm4_pcode,
            road_name=geo.road_name,
            ai_queued=self._ai_enabled,
            created_at=datetime.now(UTC),
        )

        self._repo.save_report_and_incident(
            reporter_id=reporter_id,
            payload=payload,
            response=response,
        )

        self._audit.record(
            actor_id=str(reporter_id),
            actor_type=ActorType.HUMAN,
            action="REPORT_SUBMITTED",
            entity_type="citizen_reports",
            entity_id=report_id,
            diff={"incident_id": str(incident_id), "adm3_pcode": geo.adm3_pcode},
        )

        if self._ai_enabled:
            self._publisher.publish(
                "report.submitted",
                inject_trace_context(
                    {
                        "report_id": str(report_id),
                        "incident_id": str(incident_id),
                        "category_code": payload.category_code,
                    }
                ),
            )

        return response

    def list_my_reports(self, reporter_id: uuid.UUID) -> list[MyReportSummary]:
        """Return all reports submitted by the authenticated citizen (API-011)."""
        return self._repo.list_by_reporter(reporter_id)
