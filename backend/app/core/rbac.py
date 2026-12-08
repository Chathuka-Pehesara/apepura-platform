"""RBAC and Organization/Jurisdiction ABAC Dependencies (TASK-012, SEC-003, FR-037, THREAT-004)."""

from __future__ import annotations

import uuid
from collections.abc import Callable, Coroutine
from enum import StrEnum
from typing import Any

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, Field

from app.core.config import get_settings
from app.modules.auth.service import InvalidTokenError, JwtService


class RoleCode(StrEnum):
    """Canonical platform roles (USER_ROLES_AND_PERMISSIONS.md)."""

    GUEST = "ROLE-01"
    CITIZEN = "ROLE-02"
    CONTRIBUTOR = "ROLE-03"
    MODERATOR = "ROLE-04"
    VERIFIED_REP = "ROLE-05"
    AUTHORITY_REP = "ROLE-06"
    AUTHORITY_ADMIN = "ROLE-07"
    SUPPORT_ADMIN = "ROLE-08"
    SUPER_ADMIN = "ROLE-09"


_PLATFORM_ADMIN_ROLES = frozenset({RoleCode.SUPPORT_ADMIN, RoleCode.SUPER_ADMIN})
_bearer_scheme = HTTPBearer(auto_error=False)


class Principal(BaseModel):
    """Authenticated caller identity and ABAC attributes."""

    user_id: uuid.UUID | None = None
    roles: frozenset[str] = Field(default_factory=lambda: frozenset({RoleCode.GUEST}))
    organization_id: uuid.UUID | None = None
    jurisdiction_ids: frozenset[str] = Field(default_factory=frozenset)

    def has_any_role(self, *allowed: str) -> bool:
        """Return True if principal holds at least one of the allowed roles."""
        return bool(self.roles.intersection(allowed))


def _jwt_service() -> JwtService:
    cfg = get_settings()
    return JwtService(
        secret_key=cfg.jwt_secret_key,
        algorithm=cfg.jwt_algorithm,
        access_expire_minutes=cfg.access_token_expire_minutes,
        refresh_expire_days=cfg.refresh_token_expire_days,
    )


def decode_principal_from_token(token: str, jwt_svc: JwtService | None = None) -> Principal:
    """Decode an access JWT into a Principal."""
    svc = jwt_svc or _jwt_service()
    payload = svc.decode_token(token, expected_type="access")
    org_raw = payload.get("org_id")
    jurisdictions_raw = payload.get("jurisdiction_ids") or []
    return Principal(
        user_id=uuid.UUID(str(payload["sub"])),
        roles=frozenset(str(r) for r in payload.get("roles", [])),
        organization_id=uuid.UUID(str(org_raw)) if org_raw else None,
        jurisdiction_ids=frozenset(str(j) for j in jurisdictions_raw),
    )


async def get_current_principal(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),  # noqa: B008
) -> Principal:
    """Require a valid Bearer access JWT and return the caller's Principal."""
    if credentials is None or not credentials.credentials:
        raise HTTPException(status_code=401, detail="Authentication required.")
    try:
        return decode_principal_from_token(credentials.credentials)
    except (InvalidTokenError, ValueError) as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired access token.") from exc


async def get_optional_principal(
    request: Request,
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),  # noqa: B008
) -> Principal:
    """Return authenticated Principal or Guest Visitor (ROLE-01) if unauthenticated."""
    if credentials is None or not credentials.credentials:
        return Principal()
    try:
        return decode_principal_from_token(credentials.credentials)
    except (InvalidTokenError, ValueError):
        return Principal()


def require_roles(*allowed_roles: str) -> Callable[..., Coroutine[Any, Any, Principal]]:
    """FastAPI dependency factory enforcing RBAC role membership."""

    async def _guard(
        principal: Principal = Depends(get_current_principal),  # noqa: B008
    ) -> Principal:
        if not principal.has_any_role(*allowed_roles):
            raise HTTPException(
                status_code=403,
                detail="Insufficient role permissions for this operation.",
            )
        return principal

    return _guard


def enforce_organization_access(principal: Principal, target_organization_id: uuid.UUID) -> None:
    """Enforce ABAC organization isolation for Authority users (TC-025, FR-037, THREAT-004)."""
    if principal.has_any_role(*_PLATFORM_ADMIN_ROLES):
        return
    if principal.organization_id is None or principal.organization_id != target_organization_id:
        raise HTTPException(
            status_code=403,
            detail="Cross-organization access is forbidden.",
        )


def enforce_jurisdiction_access(principal: Principal, target_jurisdiction_id: str) -> None:
    """Enforce ABAC jurisdiction isolation when jurisdiction scopes are assigned (FR-037)."""
    if principal.has_any_role(*_PLATFORM_ADMIN_ROLES):
        return
    if principal.jurisdiction_ids and target_jurisdiction_id not in principal.jurisdiction_ids:
        raise HTTPException(
            status_code=403,
            detail="Access outside assigned jurisdiction is forbidden.",
        )
