"""Pluggable Authority Webhook / Gov API Adapters (TASK-060, FR-031, BR-005)."""

from app.modules.authorities.adapters.base import (
    AuthorityDispatchPayload,
    AuthorityDispatchResult,
    AuthorityIntegrationAdapter,
    MockGovPortalAdapter,
)

__all__ = [
    "AuthorityDispatchPayload",
    "AuthorityDispatchResult",
    "AuthorityIntegrationAdapter",
    "MockGovPortalAdapter",
]
