"""HITL Dossier Approval APIs (TASK-047, API-030..032, FR-029, FR-030, BR-012, SEC-013)."""

from __future__ import annotations

import uuid
from dataclasses import dataclass, field
from datetime import UTC, datetime

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.core.audit import ActorType, AuditService, InMemoryAuditStore
from app.core.config import get_settings
from app.core.rbac import Principal, RoleCode, require_roles
from app.core.supabase_repo import (
    decide_dossier_db,
    list_pending_dossiers_db,
    save_dossier_draft_on_incident_db,
)


class DossierDraft(BaseModel):
    """Structured authority dossier awaiting human approval."""

    id: uuid.UUID
    incident_id: uuid.UUID
    reference_code: str
    recipient_authority: str
    subject: str
    body_markdown: str
    status: str = "DRAFT_PENDING_APPROVAL"
    is_ai_generated: bool = True
    approved_by: str | None = None
    rejection_reason: str | None = None
    created_at: datetime


class DossierCreateRequest(BaseModel):
    """Request body for API-030 (create draft dossier)."""

    incident_id: uuid.UUID
    reference_code: str
    recipient_authority: str
    subject: str
    body_markdown: str


class DossierDecisionRequest(BaseModel):
    """Request body for API-031 (approve) / API-032 (reject)."""

    reason: str | None = None


@dataclass
class HitlDossierService:
    """Enforces human approval before any official correspondence is dispatched (BR-012)."""

    audit: AuditService
    _drafts: dict[uuid.UUID, DossierDraft] = field(default_factory=dict)

    def create_draft(self, req: DossierCreateRequest, actor_id: str) -> DossierDraft:
        draft = DossierDraft(
            id=uuid.uuid4(),
            incident_id=req.incident_id,
            reference_code=req.reference_code,
            recipient_authority=req.recipient_authority,
            subject=req.subject,
            body_markdown=req.body_markdown,
            status="DRAFT_PENDING_APPROVAL",
            created_at=datetime.now(UTC),
        )
        self._drafts[draft.id] = draft
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.AGENT,
            action="DOSSIER_DRAFT_CREATED",
            entity_type="dossiers",
            entity_id=draft.id,
            diff={"status": draft.status, "recipient": draft.recipient_authority},
        )
        return draft

    def list_pending(self) -> list[DossierDraft]:
        return [d for d in self._drafts.values() if d.status == "DRAFT_PENDING_APPROVAL"]

    def approve(self, dossier_id: uuid.UUID, actor_id: str) -> DossierDraft:
        draft = self._drafts.get(dossier_id)
        if draft is None:
            raise LookupError(f"Dossier {dossier_id} not found")
        if draft.status != "DRAFT_PENDING_APPROVAL":
            raise ValueError(f"Dossier {dossier_id} is already {draft.status}")
        updated = draft.model_copy(
            update={"status": "APPROVED_READY_TO_SEND", "approved_by": actor_id}
        )
        self._drafts[dossier_id] = updated
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.HUMAN,
            action="DOSSIER_APPROVED",
            entity_type="dossiers",
            entity_id=dossier_id,
            diff={"status": updated.status},
        )
        return updated

    def reject(self, dossier_id: uuid.UUID, actor_id: str, reason: str | None) -> DossierDraft:
        draft = self._drafts.get(dossier_id)
        if draft is None:
            raise LookupError(f"Dossier {dossier_id} not found")
        if draft.status != "DRAFT_PENDING_APPROVAL":
            raise ValueError(f"Dossier {dossier_id} is already {draft.status}")
        updated = draft.model_copy(
            update={"status": "REJECTED", "approved_by": actor_id, "rejection_reason": reason}
        )
        self._drafts[dossier_id] = updated
        self.audit.record(
            actor_id=actor_id,
            actor_type=ActorType.HUMAN,
            action="DOSSIER_REJECTED",
            entity_type="dossiers",
            entity_id=dossier_id,
            diff={"status": updated.status, "reason": reason},
        )
        return updated


router = APIRouter(prefix="/dossiers", tags=["HITL Dossiers"])
_default_service = HitlDossierService(audit=AuditService(store=InMemoryAuditStore()))
_APPROVER_GUARD = require_roles(RoleCode.MODERATOR, RoleCode.SUPPORT_ADMIN, RoleCode.SUPER_ADMIN)


def get_hitl_service() -> HitlDossierService:
    """Dependency providing HitlDossierService."""
    return _default_service


def _dossier_dict_to_model(raw: dict[str, object]) -> DossierDraft:
    inc_id = uuid.UUID(str(raw["incident_id"]))
    generated_raw = raw.get("generated_at")
    created_at = (
        datetime.fromisoformat(str(generated_raw))
        if generated_raw
        else datetime.now(UTC)
    )
    return DossierDraft(
        id=inc_id,
        incident_id=inc_id,
        reference_code=str(raw.get("reference_code", "")),
        recipient_authority=str(raw.get("recipient_authority", "Pending Authority")),
        subject=str(raw.get("subject", "Incident Dossier")),
        body_markdown=str(raw.get("body_markdown", "")),
        status=str(raw.get("status", "DRAFT_PENDING_APPROVAL")),
        is_ai_generated=True,
        approved_by=str(raw["decided_by"]) if raw.get("decided_by") else None,
        created_at=created_at,
    )


@router.get(
    "/pending", response_model=list[DossierDraft], summary="List Pending Dossiers (API-030)"
)
async def list_pending_dossiers(
    principal: Principal = Depends(_APPROVER_GUARD),  # noqa: B008
    service: HitlDossierService = Depends(get_hitl_service),  # noqa: B008
) -> list[DossierDraft]:
    _ = principal
    if get_settings().environment != "test":
        rows = await list_pending_dossiers_db()
        return [_dossier_dict_to_model(r) for r in rows]
    return service.list_pending()


@router.post(
    "/{dossier_id}/approve",
    response_model=DossierDraft,
    summary="Approve Dossier for Dispatch (API-031)",
)
async def approve_dossier(
    dossier_id: uuid.UUID,
    principal: Principal = Depends(_APPROVER_GUARD),  # noqa: B008
    service: HitlDossierService = Depends(get_hitl_service),  # noqa: B008
) -> DossierDraft:
    if get_settings().environment != "test":
        try:
            updated = await decide_dossier_db(
                incident_id=dossier_id,
                decision="APPROVED_READY_TO_SEND",
                actor_id=str(principal.user_id),
            )
            return _dossier_dict_to_model(updated)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        return service.approve(dossier_id, actor_id=str(principal.user_id))
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post(
    "/{dossier_id}/reject",
    response_model=DossierDraft,
    summary="Reject Dossier Draft (API-032)",
)
async def reject_dossier(
    dossier_id: uuid.UUID,
    payload: DossierDecisionRequest,
    principal: Principal = Depends(_APPROVER_GUARD),  # noqa: B008
    service: HitlDossierService = Depends(get_hitl_service),  # noqa: B008
) -> DossierDraft:
    if get_settings().environment != "test":
        try:
            updated = await decide_dossier_db(
                incident_id=dossier_id,
                decision="REJECTED",
                actor_id=str(principal.user_id),
            )
            return _dossier_dict_to_model(updated)
        except LookupError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc
    try:
        return service.reject(dossier_id, actor_id=str(principal.user_id), reason=payload.reason)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc


@router.post(
    "/{dossier_id}/redraft",
    response_model=DossierDraft,
    summary="Re-draft Outgoing Letter (AG-005)",
)
async def redraft_dossier(
    dossier_id: uuid.UUID,
    principal: Principal = Depends(_APPROVER_GUARD),  # noqa: B008
) -> DossierDraft:
    _ = principal
    if get_settings().environment != "test":
        draft = await save_dossier_draft_on_incident_db(incident_id=dossier_id)
        if draft is None:
            raise HTTPException(status_code=404, detail="Incident not found.")
        return _dossier_dict_to_model(draft)
    raise HTTPException(status_code=501, detail="Re-draft requires hosted database mode.")
