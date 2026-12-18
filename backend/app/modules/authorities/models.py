"""ORM models for DB-013..019 (Authorities, Jurisdictions, Communications, Resolutions)."""

import uuid
from datetime import UTC, datetime
from typing import Any

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Index, Integer, String, Text, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, generate_uuid7
from app.core.models import JsonPayload


class Authority(Base):
    """DB-013: Verified Authority Directory (RDA, PRDAs, MCs, UCs, Pradeshiya Sabhas)."""

    __tablename__ = "authorities"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    name_i18n: Mapped[dict[str, Any]] = mapped_column(JsonPayload, default=dict, nullable=False)
    authority_type: Mapped[str] = mapped_column(String(24), nullable=False)
    country_code: Mapped[str] = mapped_column(String(2), default="LK", nullable=False)
    official_email: Mapped[str | None] = mapped_column(String(255), nullable=True)
    portal_url: Mapped[str | None] = mapped_column(String(512), nullable=True)
    submission_channel: Mapped[str] = mapped_column(String(32), default="EMAIL", nullable=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class JurisdictionMapping(Base):
    """DB-014: Mapping from ADM P-code + road_class + category to Authority."""

    __tablename__ = "jurisdiction_mappings"
    __table_args__ = (Index("ix_jurisdiction_lookup", "adm_pcode", "road_class"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    authority_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("authorities.id", ondelete="CASCADE"), nullable=False
    )
    adm_pcode: Mapped[str] = mapped_column(String(32), nullable=False)
    road_class: Mapped[str | None] = mapped_column(String(16), nullable=True)
    category_code: Mapped[str] = mapped_column(String(64), nullable=False)
    priority_rank: Mapped[int] = mapped_column(Integer, default=1, nullable=False)


class AuthorityAssignment(Base):
    """DB-015: Proposed or confirmed authority assignment for an incident."""

    __tablename__ = "authority_assignments"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    authority_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("authorities.id", ondelete="RESTRICT"), nullable=False
    )
    assignment_status: Mapped[str] = mapped_column(String(24), default="PROPOSED", nullable=False)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    assigned_by_type: Mapped[str] = mapped_column(String(16), default="AGENT", nullable=False)
    approved_by: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class FollowupTask(Base):
    """DB-016: SLA follow-up reminder task."""

    __tablename__ = "followup_tasks"
    __table_args__ = (Index("ix_followup_due", "status", "due_at"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    authority_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("authorities.id", ondelete="RESTRICT"), nullable=False
    )
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PENDING", nullable=False)
    assigned_to: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )


class Communication(Base):
    """DB-017: Outbound/inbound official authority communication log (HITL-gated)."""

    __tablename__ = "communications"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    authority_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("authorities.id", ondelete="RESTRICT"), nullable=False
    )
    direction: Mapped[str] = mapped_column(String(16), default="OUTBOUND", nullable=False)
    channel: Mapped[str] = mapped_column(String(24), default="EMAIL", nullable=False)
    dossier_storage_key: Mapped[str | None] = mapped_column(String(512), nullable=True)
    hitl_approval_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class Resolution(Base):
    """DB-018: Proposed repair/resolution record."""

    __tablename__ = "resolutions"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    submitted_by: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
    )
    repair_summary: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="PENDING_VERIFICATION", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class VerificationRecord(Base):
    """DB-019: Independent verification verdict for a Resolution."""

    __tablename__ = "verification_records"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    resolution_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("resolutions.id", ondelete="CASCADE"), nullable=False
    )
    verifier_type: Mapped[str] = mapped_column(String(24), nullable=False)
    verifier_id: Mapped[uuid.UUID | None] = mapped_column(Uuid, nullable=True)
    verdict: Mapped[str] = mapped_column(String(24), nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
