"""Incident, Report, Category, Evidence, Confirmation, and Location models (DB-005..010)."""

import uuid
from datetime import UTC, datetime
from typing import Any

from geoalchemy2 import Geography
from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, generate_uuid7
from app.core.models import JsonPayload


class IncidentCategory(Base):
    """DB-007: Configurable incident taxonomy and JSON Schema extensions (ADR-009)."""

    __tablename__ = "incident_categories"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    code: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    name_i18n: Mapped[dict[str, Any]] = mapped_column(JsonPayload, default=dict, nullable=False)
    attribute_schema: Mapped[dict[str, Any]] = mapped_column(
        JsonPayload, default=dict, nullable=False
    )
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)


class Incident(Base):
    """DB-006: Consolidated real-world infrastructure incident (PUBLIC)."""

    __tablename__ = "incidents"
    __table_args__ = (
        Index("ix_incidents_queue", "status", "severity", "adm3_pcode", "created_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    reference_code: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incident_categories.id", ondelete="RESTRICT"), nullable=False
    )
    sub_category_code: Mapped[str | None] = mapped_column(String(64), nullable=True)
    status: Mapped[str] = mapped_column(String(32), default="REPORTED", nullable=False)
    severity: Mapped[str] = mapped_column(String(16), default="MEDIUM", nullable=False)
    severity_score: Mapped[int] = mapped_column(Integer, default=50, nullable=False)
    reliability_score: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    public_geom: Mapped[object] = mapped_column(
        Geography(geometry_type="POINT", srid=4326, spatial_index=True),
        nullable=False,
    )
    adm1_pcode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    adm2_pcode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    adm3_pcode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    adm4_pcode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    road_segment_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("road_segments.id", ondelete="SET NULL"), nullable=True
    )
    parent_incident_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True
    )
    category_attributes: Mapped[dict[str, Any]] = mapped_column(
        JsonPayload, default=dict, nullable=False
    )
    is_ai_triaged: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class CitizenReport(Base):
    """DB-005: Individual citizen submission (RESTRICTED_PII for reporter_id/raw_geom)."""

    __tablename__ = "citizen_reports"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    idempotency_key: Mapped[uuid.UUID] = mapped_column(Uuid, unique=True, nullable=False)
    reporter_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="RESTRICT"), nullable=False, index=True
    )
    incident_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="SET NULL"), nullable=True, index=True
    )
    category_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incident_categories.id", ondelete="RESTRICT"), nullable=False
    )
    raw_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    language: Mapped[str] = mapped_column(String(8), default="en", nullable=False)
    raw_geom: Mapped[object] = mapped_column(
        Geography(geometry_type="POINT", srid=4326, spatial_index=True),
        nullable=False,
    )
    category_attributes: Mapped[dict[str, Any]] = mapped_column(
        JsonPayload, default=dict, nullable=False
    )
    description_embedding: Mapped[list[float] | None] = mapped_column(Vector(768), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class Evidence(Base):
    """DB-008: Media or document artifact attached to a Report or Incident."""

    __tablename__ = "evidence"
    __table_args__ = (Index("ix_evidence_incident_scan", "incident_id", "scan_status"),)

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    report_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid, ForeignKey("citizen_reports.id", ondelete="SET NULL"), nullable=True
    )
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    media_type: Mapped[str] = mapped_column(String(16), nullable=False)
    storage_key: Mapped[str] = mapped_column(String(512), nullable=False)
    scan_status: Mapped[str] = mapped_column(String(16), default="PENDING", nullable=False)
    is_post_repair: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    vision_metadata: Mapped[dict[str, Any] | None] = mapped_column(JsonPayload, nullable=True)
    transcript: Mapped[str | None] = mapped_column(Text, nullable=True)
    sha256_hash: Mapped[str | None] = mapped_column(String(64), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class IncidentConfirmation(Base):
    """DB-009: Single-per-user community confirmation of an incident."""

    __tablename__ = "incident_confirmations"
    __table_args__ = (
        UniqueConstraint("incident_id", "user_id", name="uq_incident_confirmations_inc_user"),
    )

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), nullable=False
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    confirmation_type: Mapped[str] = mapped_column(String(24), nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )


class GeographicLocation(Base):
    """DB-010: Location metadata, accuracy, and privacy sensitivity flag."""

    __tablename__ = "geographic_locations"

    id: Mapped[uuid.UUID] = mapped_column(Uuid, primary_key=True, default=generate_uuid7)
    incident_id: Mapped[uuid.UUID] = mapped_column(
        Uuid, ForeignKey("incidents.id", ondelete="CASCADE"), unique=True, nullable=False
    )
    gps_accuracy_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    location_source: Mapped[str] = mapped_column(String(24), default="GPS", nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, default=1.0, nullable=False)
    sensitive_location: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(UTC), nullable=False
    )
