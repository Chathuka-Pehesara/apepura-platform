"""PDPA Data Export & Erasure Service (TASK-014, API-007, API-008, FR-008, NFR-022)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any, Protocol

from fastapi import APIRouter, Depends
from pydantic import BaseModel

from app.core.audit import ActorType, AuditService, InMemoryAuditStore
from app.core.rbac import Principal, get_current_principal


class PdpaExportResponse(BaseModel):
    """Response schema for API-007 (POST /api/v1/users/me/pdpa-export)."""

    request_id: uuid.UUID
    user_id: uuid.UUID
    exported_at: datetime
    profile: dict[str, Any]
    report_ids: list[uuid.UUID]
    status: str = "COMPLETED"


class PdpaErasureResponse(BaseModel):
    """Response schema for API-008 (POST /api/v1/users/me/pdpa-erasure)."""

    request_id: uuid.UUID
    user_id: uuid.UUID
    erased_at: datetime
    pii_wiped: bool
    preserved_report_count: int
    status: str = "ERASED"


@dataclass
class PdpaUserRecord:
    """Internal representation of user PII and linked civic report IDs."""

    user_id: uuid.UUID
    phone_e164: str | None = None
    email: str | None = None
    display_name: str | None = None
    is_active: bool = True
    report_ids: list[uuid.UUID] = field(default_factory=list)


class PdpaStore(Protocol):
    """Persistence protocol for PDPA export and PII erasure."""

    def get_or_create_record(self, user_id: uuid.UUID) -> PdpaUserRecord:
        """Return user record."""
        ...

    def erase_pii(self, user_id: uuid.UUID) -> PdpaUserRecord:
        """Wipe PII fields while preserving anonymized report_ids."""
        ...


@dataclass
class InMemoryPdpaStore:
    """In-memory PDPA store for unit testing without PostgreSQL."""

    _records: dict[uuid.UUID, PdpaUserRecord] = field(default_factory=dict)

    def seed_record(self, record: PdpaUserRecord) -> None:
        self._records[record.user_id] = record

    def get_or_create_record(self, user_id: uuid.UUID) -> PdpaUserRecord:
        existing = self._records.get(user_id)
        if existing is not None:
            return existing
        rec = PdpaUserRecord(user_id=user_id)
        self._records[user_id] = rec
        return rec

    def erase_pii(self, user_id: uuid.UUID) -> PdpaUserRecord:
        rec = self.get_or_create_record(user_id)
        rec.phone_e164 = None
        rec.email = None
        rec.display_name = "[ERASED_USER]"
        rec.is_active = False
        return rec


class PdpaService:
    """Orchestrates PDPA export and erasure with immutable audit logging."""

    def __init__(self, store: PdpaStore, audit: AuditService) -> None:
        self._store = store
        self._audit = audit

    def export_user_data(self, user_id: uuid.UUID) -> PdpaExportResponse:
        """Generate PDPA data export bundle for the authenticated user."""
        rec = self._store.get_or_create_record(user_id)
        req_id = uuid.uuid4()
        self._audit.record(
            actor_id=str(user_id),
            actor_type=ActorType.HUMAN,
            action="PDPA_EXPORT_REQUESTED",
            entity_type="users",
            entity_id=user_id,
            diff={"request_id": str(req_id)},
        )
        return PdpaExportResponse(
            request_id=req_id,
            user_id=user_id,
            exported_at=datetime.now(UTC),
            profile={
                "phone_e164": rec.phone_e164,
                "email": rec.email,
                "display_name": rec.display_name,
                "is_active": rec.is_active,
            },
            report_ids=list(rec.report_ids),
        )

    def erase_user_data(self, user_id: uuid.UUID) -> PdpaErasureResponse:
        """Wipe user PII while preserving anonymized civic report history (TC-009)."""
        rec = self._store.erase_pii(user_id)
        req_id = uuid.uuid4()
        self._audit.record(
            actor_id=str(user_id),
            actor_type=ActorType.HUMAN,
            action="PDPA_ERASURE_EXECUTED",
            entity_type="users",
            entity_id=user_id,
            diff={
                "request_id": str(req_id),
                "preserved_report_count": len(rec.report_ids),
            },
        )
        return PdpaErasureResponse(
            request_id=req_id,
            user_id=user_id,
            erased_at=datetime.now(UTC),
            pii_wiped=True,
            preserved_report_count=len(rec.report_ids),
        )


router = APIRouter(prefix="/users", tags=["Users", "PDPA"])
_default_pdpa_store = InMemoryPdpaStore()
_default_audit_service = AuditService(store=InMemoryAuditStore())


def get_pdpa_service() -> PdpaService:
    """Dependency providing PdpaService."""
    return PdpaService(store=_default_pdpa_store, audit=_default_audit_service)


@router.post(
    "/me/pdpa-export",
    response_model=PdpaExportResponse,
    summary="Request PDPA Data Export (API-007)",
)
async def request_pdpa_export(
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    service: PdpaService = Depends(get_pdpa_service),  # noqa: B008
) -> PdpaExportResponse:
    """Export personal data and report references under Sri Lanka PDPA."""
    assert principal.user_id is not None
    return service.export_user_data(principal.user_id)


@router.post(
    "/me/pdpa-erasure",
    response_model=PdpaErasureResponse,
    summary="Request PDPA Account Erasure (API-008)",
)
async def request_pdpa_erasure(
    principal: Principal = Depends(get_current_principal),  # noqa: B008
    service: PdpaService = Depends(get_pdpa_service),  # noqa: B008
) -> PdpaErasureResponse:
    """Anonymize user PII while preserving anonymized civic incident history."""
    assert principal.user_id is not None
    return service.erase_user_data(principal.user_id)
