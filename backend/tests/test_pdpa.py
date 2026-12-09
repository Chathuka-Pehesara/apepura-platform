"""Unit tests for PDPA Data Export & Erasure (TASK-014, TC-009)."""

import uuid

from app.core.audit import AuditService, InMemoryAuditStore
from app.modules.auth.pdpa import InMemoryPdpaStore, PdpaService, PdpaUserRecord


def test_pdpa_export_and_erasure_wipes_pii_while_preserving_reports() -> None:
    """Verify TC-009: PII is wiped on erasure while anonymized report_ids remain intact."""
    store = InMemoryPdpaStore()
    audit_store = InMemoryAuditStore()
    service = PdpaService(store=store, audit=AuditService(store=audit_store))

    user_id = uuid.uuid4()
    report_1 = uuid.uuid4()
    report_2 = uuid.uuid4()
    store.seed_record(
        PdpaUserRecord(
            user_id=user_id,
            phone_e164="+94771234567",
            email="citizen@example.lk",
            display_name="Nimali",
            report_ids=[report_1, report_2],
        )
    )

    exported = service.export_user_data(user_id)
    assert exported.profile["phone_e164"] == "+94771234567"
    assert exported.report_ids == [report_1, report_2]

    erased = service.erase_user_data(user_id)
    assert erased.pii_wiped is True
    assert erased.preserved_report_count == 2
    assert erased.status == "ERASED"

    after = store.get_or_create_record(user_id)
    assert after.phone_e164 is None
    assert after.email is None
    assert after.display_name == "[ERASED_USER]"
    assert after.is_active is False
    assert after.report_ids == [report_1, report_2]
    assert len(audit_store.list_all()) == 2
