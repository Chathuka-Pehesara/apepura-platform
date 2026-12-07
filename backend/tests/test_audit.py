"""Unit tests for immutable append-only AuditService (TASK-005, TC-032)."""

import uuid

from app.core.audit import (
    AUDIT_IMMUTABILITY_SQL,
    ActorType,
    AuditService,
    InMemoryAuditStore,
)
from app.core.telemetry import correlation_id_ctx


def test_audit_service_records_event_with_correlation_id_and_redacts_pii() -> None:
    """Verify AuditService captures correlation_id and scrubs PII from diff_json."""
    store = InMemoryAuditStore()
    service = AuditService(store=store)
    entity_id = uuid.uuid4()

    token = correlation_id_ctx.set("cid-audit-001")
    try:
        event = service.record(
            actor_id="user-123",
            actor_type=ActorType.HUMAN,
            action="INCIDENT_STATUS_CHANGED",
            entity_type="incidents",
            entity_id=entity_id,
            diff={
                "from_status": "TRIAGED",
                "to_status": "VERIFIED",
                "phone_e164": "+94771234567",
                "notes": "Confirmed by caller +94719876543",
            },
        )
    finally:
        correlation_id_ctx.reset(token)

    assert event.correlation_id == "cid-audit-001"
    assert event.actor_type == ActorType.HUMAN
    assert event.entity_id == entity_id
    assert event.diff_json["from_status"] == "TRIAGED"
    assert event.diff_json["phone_e164"] == "[REDACTED]"
    assert "+94719876543" not in event.diff_json["notes"]
    assert "[REDACTED_PHONE]" in event.diff_json["notes"]
    assert len(store.list_all()) == 1


def test_audit_store_exposes_no_mutation_methods_and_has_immutability_ddl() -> None:
    """Verify store is append-only and Postgres DDL blocks UPDATE/DELETE (TC-032)."""
    store = InMemoryAuditStore()
    assert not hasattr(store, "update")
    assert not hasattr(store, "delete")
    assert "REVOKE UPDATE, DELETE" in AUDIT_IMMUTABILITY_SQL
    assert "prevent_audit_log_mutation" in AUDIT_IMMUTABILITY_SQL
