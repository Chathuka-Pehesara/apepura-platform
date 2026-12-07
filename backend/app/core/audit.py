"""Immutable append-only audit logging service for DB-025 (NFR-017, SEC-018, THREAT-012)."""

import re
import uuid
from datetime import UTC, datetime
from enum import StrEnum
from typing import Any, Protocol

from pydantic import BaseModel, Field

from app.core.telemetry import get_correlation_id

_PII_KEYS = frozenset({"phone", "phone_e164", "email", "password", "otp", "token", "nic"})
_SL_PHONE_RE = re.compile(r"(?:\+94|0)7\d{8}")


class ActorType(StrEnum):
    """Supported actor types recorded in DB-025 audit_logs."""

    HUMAN = "HUMAN"
    AGENT = "AGENT"
    SYSTEM = "SYSTEM"


class AuditEvent(BaseModel):
    """Canonical immutable audit log record matching DB-025 schema."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4)
    correlation_id: str
    actor_id: str
    actor_type: ActorType
    action: str
    entity_type: str
    entity_id: uuid.UUID
    diff_json: dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class AuditLogStore(Protocol):
    """Append-only persistence protocol (no update or delete methods by design)."""

    def append(self, event: AuditEvent) -> AuditEvent:
        """Persist a single immutable audit event."""
        ...


class InMemoryAuditStore:
    """Thread-safe in-memory append-only store for unit testing without DB/Docker."""

    def __init__(self) -> None:
        self._events: list[AuditEvent] = []

    def append(self, event: AuditEvent) -> AuditEvent:
        self._events.append(event.model_copy(deep=True))
        return event

    def list_all(self) -> tuple[AuditEvent, ...]:
        """Return a read-only snapshot of recorded events."""
        return tuple(self._events)


def sanitize_diff(data: dict[str, Any]) -> dict[str, Any]:
    """Redact sensitive PII keys and Sri Lankan mobile numbers from audit diffs (SEC-004)."""
    cleaned: dict[str, Any] = {}
    for key, value in data.items():
        if key.lower() in _PII_KEYS:
            cleaned[key] = "[REDACTED]"
        elif isinstance(value, dict):
            cleaned[key] = sanitize_diff(value)
        elif isinstance(value, str):
            cleaned[key] = _SL_PHONE_RE.sub("[REDACTED_PHONE]", value)
        else:
            cleaned[key] = value
    return cleaned


class AuditService:
    """Append-only audit writer enforcing correlation IDs and PII redaction."""

    def __init__(self, store: AuditLogStore) -> None:
        self._store = store

    def record(
        self,
        *,
        actor_id: str,
        actor_type: ActorType,
        action: str,
        entity_type: str,
        entity_id: uuid.UUID,
        diff: dict[str, Any] | None = None,
        correlation_id: str | None = None,
    ) -> AuditEvent:
        """Create and append an immutable AuditEvent."""
        cid = correlation_id or get_correlation_id() or str(uuid.uuid4())
        event = AuditEvent(
            correlation_id=cid,
            actor_id=actor_id,
            actor_type=actor_type,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            diff_json=sanitize_diff(diff or {}),
        )
        return self._store.append(event)


# PostgreSQL DDL helper applied in TASK-006 Alembic migration to enforce THREAT-012 immutability
AUDIT_IMMUTABILITY_SQL = """
REVOKE UPDATE, DELETE, TRUNCATE ON TABLE audit_logs FROM PUBLIC;

CREATE OR REPLACE FUNCTION prevent_audit_log_mutation()
RETURNS trigger AS $$
BEGIN
    RAISE EXCEPTION 'audit_logs is append-only; UPDATE and DELETE are prohibited (SEC-018)';
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trg_audit_logs_immutable ON audit_logs;
CREATE TRIGGER trg_audit_logs_immutable
BEFORE UPDATE OR DELETE ON audit_logs
FOR EACH ROW EXECUTE FUNCTION prevent_audit_log_mutation();
""".strip()
