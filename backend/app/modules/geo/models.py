"""Geospatial ORM models for DB-011 (administrative_regions) and DB-012 (road_segments)."""

import uuid

from geoalchemy2 import Geography
from sqlalchemy import BigInteger, Index, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base, generate_uuid7


class AdministrativeRegion(Base):
    """DB-011: Multi-level administrative boundaries (ADM0..ADM4)."""

    __tablename__ = "administrative_regions"
    __table_args__ = (
        Index("ix_admin_regions_level_parent", "adm_level", "parent_pcode"),
    )

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=generate_uuid7)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False)
    adm_level: Mapped[int] = mapped_column(Integer, nullable=False)
    pcode: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    parent_pcode: Mapped[str | None] = mapped_column(String(32), nullable=True)
    name_en: Mapped[str] = mapped_column(String(200), nullable=False)
    name_si: Mapped[str | None] = mapped_column(String(200), nullable=True)
    name_ta: Mapped[str | None] = mapped_column(String(200), nullable=True)
    geom: Mapped[object] = mapped_column(
        Geography(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=True),
        nullable=False,
    )


class RoadSegment(Base):
    """DB-012: OpenStreetMap & verified road segments."""

    __tablename__ = "road_segments"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=generate_uuid7)
    osm_way_id: Mapped[int] = mapped_column(BigInteger, nullable=False, index=True)
    road_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    road_code: Mapped[str | None] = mapped_column(String(32), nullable=True, index=True)
    osm_highway: Mapped[str] = mapped_column(String(64), nullable=False)
    inferred_road_class: Mapped[str] = mapped_column(String(16), default="UNKNOWN", nullable=False)
    verified_road_class: Mapped[str | None] = mapped_column(String(16), nullable=True)
    geom: Mapped[object] = mapped_column(
        Geography(geometry_type="LINESTRING", srid=4326, spatial_index=True),
        nullable=False,
    )
