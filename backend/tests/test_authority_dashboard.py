"""TC-025: Tests for Authority Dashboard Backend APIs (SEC-003, SEC-004)."""

from __future__ import annotations

import uuid
from datetime import UTC, datetime

import pytest

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.authorities.dashboard import (
    AuthorityDashboardService,
    AuthorityIncidentItem,
    ProgressUpdateRequest,
)


def test_tc025_zero_cross_org_leakage_and_sla_summary() -> None:
    svc = AuthorityDashboardService(audit=AuditService(store=InMemoryAuditStore()))
    rda_inc = AuthorityIncidentItem(
        id=uuid.uuid4(),
        reference_code="AP-RDA-001",
        authority_org_id="RDA-HQ",
        adm3_pcode="LK1101",
        road_name="Galle Road (A2)",
        severity="HIGH",
        status="OPEN",
        updated_at=datetime.now(UTC),
    )
    prda_inc = AuthorityIncidentItem(
        id=uuid.uuid4(),
        reference_code="AP-PRDA-001",
        authority_org_id="PRDA-WP",
        adm3_pcode="LK1204",
        road_name="Minor Road (C12)",
        severity="MEDIUM",
        status="OPEN",
        updated_at=datetime.now(UTC),
    )
    svc.seed_item(rda_inc)
    svc.seed_item(prda_inc)

    assert len(svc.list_queue(authority_org_id="RDA-HQ")) == 1
    assert svc.list_queue(authority_org_id="RDA-HQ")[0].reference_code == "AP-RDA-001"

    with pytest.raises(PermissionError, match="Cross-organization"):
        svc.update_progress(
            incident_id=prda_inc.id,
            authority_org_id="RDA-HQ",
            actor_id="rep-rda",
            req=ProgressUpdateRequest(status="RESOLVED", official_note="Attempted"),
        )

    updated = svc.update_progress(
        incident_id=rda_inc.id,
        authority_org_id="RDA-HQ",
        actor_id="rep-rda",
        req=ProgressUpdateRequest(status="RESOLVED", official_note="Patched road surface"),
    )
    assert updated.status == "RESOLVED"

    sla = svc.get_sla_analytics(authority_org_id="RDA-HQ")
    assert sla.total_assigned == 1
    assert sla.resolved_count == 1
