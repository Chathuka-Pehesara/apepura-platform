"""Unit tests for RBAC and Organization/Jurisdiction ABAC (TASK-012, TC-025)."""

import uuid

import pytest
from fastapi import HTTPException

from app.core.rbac import (
    Principal,
    RoleCode,
    decode_principal_from_token,
    enforce_jurisdiction_access,
    enforce_organization_access,
)
from app.modules.auth.schemas import AuthUserSummary
from app.modules.auth.service import JwtService


def test_decode_principal_from_access_jwt() -> None:
    """Verify JWT claims map cleanly to Principal RBAC/ABAC attributes."""
    org_id = uuid.uuid4()
    user = AuthUserSummary(
        id=uuid.uuid4(),
        preferred_lang="en",
        roles=[RoleCode.AUTHORITY_REP],
        organization_id=org_id,
    )
    jwt_svc = JwtService(secret_key="test-secret-key-at-least-32-bytes-long")
    token = jwt_svc.create_access_token(user)

    principal = decode_principal_from_token(token, jwt_svc=jwt_svc)
    assert principal.user_id == user.id
    assert principal.has_any_role(RoleCode.AUTHORITY_REP)
    assert not principal.has_any_role(RoleCode.SUPER_ADMIN)
    assert principal.organization_id == org_id


def test_cross_organization_access_returns_403_for_authority_rep() -> None:
    """Verify TC-025: ORG-A Authority Rep requesting ORG-B incident receives 403 Forbidden."""
    org_a = uuid.uuid4()
    org_b = uuid.uuid4()
    rep_a = Principal(
        user_id=uuid.uuid4(),
        roles=frozenset({RoleCode.AUTHORITY_REP}),
        organization_id=org_a,
        jurisdiction_ids=frozenset({"LK1103"}),
    )

    # Same org & jurisdiction succeeds
    enforce_organization_access(rep_a, org_a)
    enforce_jurisdiction_access(rep_a, "LK1103")

    # Cross-org returns 403
    with pytest.raises(HTTPException) as exc_org:
        enforce_organization_access(rep_a, org_b)
    assert exc_org.value.status_code == 403

    # Outside assigned jurisdiction returns 403
    with pytest.raises(HTTPException) as exc_jur:
        enforce_jurisdiction_access(rep_a, "LK2101")
    assert exc_jur.value.status_code == 403


def test_platform_super_admin_bypasses_org_restriction() -> None:
    """Verify ROLE-09 Super Admin can access any organization for platform ops."""
    super_admin = Principal(
        user_id=uuid.uuid4(),
        roles=frozenset({RoleCode.SUPER_ADMIN}),
    )
    enforce_organization_access(super_admin, uuid.uuid4())
    enforce_jurisdiction_access(super_admin, "LK1103")
