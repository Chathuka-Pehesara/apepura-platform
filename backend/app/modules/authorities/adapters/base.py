"""Abstract contract and mock adapter for future MOU-backed authority APIs."""

from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import UTC, datetime

from pydantic import BaseModel


class AuthorityDispatchPayload(BaseModel):
    """Approved incident dossier payload ready for external authority handoff."""

    dossier_id: str
    reference_code: str
    authority_code: str
    subject: str
    body_markdown: str
    approved_by_human: bool


class AuthorityDispatchResult(BaseModel):
    """Result returned by an authority integration adapter."""

    accepted: bool
    external_ticket_id: str | None = None
    adapter_name: str
    dispatched_at: datetime
    message: str


class AuthorityIntegrationAdapter(ABC):
    """Abstract interface for future government portal / webhook integrations."""

    @property
    @abstractmethod
    def adapter_name(self) -> str:
        """Unique identifier for this adapter."""

    @abstractmethod
    def submit_dossier(self, payload: AuthorityDispatchPayload) -> AuthorityDispatchResult:
        """Submit a human-approved dossier to the external authority."""


class MockGovPortalAdapter(AuthorityIntegrationAdapter):
    """Contract-test adapter simulating an MOU-backed government portal."""

    def __init__(self) -> None:
        self.received_payloads: list[AuthorityDispatchPayload] = []

    @property
    def adapter_name(self) -> str:
        return "mock-gov-portal"

    def submit_dossier(self, payload: AuthorityDispatchPayload) -> AuthorityDispatchResult:
        if not payload.approved_by_human:
            raise PermissionError("HITL approval is required before external dispatch (BR-012)")
        self.received_payloads.append(payload)
        return AuthorityDispatchResult(
            accepted=True,
            external_ticket_id=f"GOV-{payload.reference_code}",
            adapter_name=self.adapter_name,
            dispatched_at=datetime.now(UTC),
            message="Accepted by mock government portal adapter",
        )
