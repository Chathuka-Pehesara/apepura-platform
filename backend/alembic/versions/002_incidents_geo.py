"""002_incidents_geo: Create Geo, Incident, Report, Media, and Confirmation tables (DB-005..012).

Revision ID: 002_incidents_geo
Revises: 001_core
Create Date: 2026-12-07
"""

import geoalchemy2
import pgvector.sqlalchemy
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision: str = "002_incidents_geo"
down_revision: str | None = "001_core"
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None

_JSONB = sa.JSON().with_variant(postgresql.JSONB(), "postgresql")


def upgrade() -> None:
    """Create DB-005..012 tables, PostGIS GIST indexes, and pgvector HNSW index."""
    op.create_table(
        "administrative_regions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        sa.Column("adm_level", sa.Integer(), nullable=False),
        sa.Column("pcode", sa.String(length=32), nullable=False),
        sa.Column("parent_pcode", sa.String(length=32), nullable=True),
        sa.Column("name_en", sa.String(length=200), nullable=False),
        sa.Column("name_si", sa.String(length=200), nullable=True),
        sa.Column("name_ta", sa.String(length=200), nullable=True),
        sa.Column(
            "geom",
            geoalchemy2.Geography(
                geometry_type="MULTIPOLYGON",
                srid=4326,
                from_text="ST_GeogFromText",
                name="geography",
            ),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("pcode"),
    )
    op.create_index(
        "ix_admin_regions_level_parent",
        "administrative_regions",
        ["adm_level", "parent_pcode"],
    )

    op.create_table(
        "road_segments",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("osm_way_id", sa.BigInteger(), nullable=False),
        sa.Column("road_name", sa.String(length=255), nullable=True),
        sa.Column("road_code", sa.String(length=32), nullable=True),
        sa.Column("osm_highway", sa.String(length=64), nullable=False),
        sa.Column("inferred_road_class", sa.String(length=16), nullable=False),
        sa.Column("verified_road_class", sa.String(length=16), nullable=True),
        sa.Column(
            "geom",
            geoalchemy2.Geography(
                geometry_type="LINESTRING", srid=4326, from_text="ST_GeogFromText", name="geography"
            ),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_road_segments_osm_way_id", "road_segments", ["osm_way_id"])
    op.create_index("ix_road_segments_road_code", "road_segments", ["road_code"])

    op.create_table(
        "incident_categories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column("name_i18n", _JSONB, nullable=False),
        sa.Column("attribute_schema", _JSONB, nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("code"),
    )

    op.create_table(
        "incidents",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("reference_code", sa.String(length=32), nullable=False),
        sa.Column("category_id", sa.Uuid(), nullable=False),
        sa.Column("sub_category_code", sa.String(length=64), nullable=True),
        sa.Column("status", sa.String(length=32), nullable=False),
        sa.Column("severity", sa.String(length=16), nullable=False),
        sa.Column("severity_score", sa.Integer(), nullable=False),
        sa.Column("reliability_score", sa.Integer(), nullable=False),
        sa.Column(
            "public_geom",
            geoalchemy2.Geography(
                geometry_type="POINT", srid=4326, from_text="ST_GeogFromText", name="geography"
            ),
            nullable=False,
        ),
        sa.Column("adm1_pcode", sa.String(length=32), nullable=True),
        sa.Column("adm2_pcode", sa.String(length=32), nullable=True),
        sa.Column("adm3_pcode", sa.String(length=32), nullable=True),
        sa.Column("adm4_pcode", sa.String(length=32), nullable=True),
        sa.Column("road_segment_id", sa.Uuid(), nullable=True),
        sa.Column("parent_incident_id", sa.Uuid(), nullable=True),
        sa.Column("category_attributes", _JSONB, nullable=False),
        sa.Column("is_ai_triaged", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["incident_categories.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["parent_incident_id"], ["incidents.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["road_segment_id"], ["road_segments.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("reference_code"),
    )
    op.create_index(
        "ix_incidents_queue",
        "incidents",
        ["status", "severity", "adm3_pcode", "created_at"],
    )

    op.create_table(
        "citizen_reports",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("idempotency_key", sa.Uuid(), nullable=False),
        sa.Column("reporter_id", sa.Uuid(), nullable=False),
        sa.Column("incident_id", sa.Uuid(), nullable=True),
        sa.Column("category_id", sa.Uuid(), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("language", sa.String(length=8), nullable=False),
        sa.Column(
            "raw_geom",
            geoalchemy2.Geography(
                geometry_type="POINT", srid=4326, from_text="ST_GeogFromText", name="geography"
            ),
            nullable=False,
        ),
        sa.Column("category_attributes", _JSONB, nullable=False),
        sa.Column("description_embedding", pgvector.sqlalchemy.Vector(dim=768), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["category_id"], ["incident_categories.id"], ondelete="RESTRICT"),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["reporter_id"], ["users.id"], ondelete="RESTRICT"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("idempotency_key"),
    )
    op.create_index("ix_citizen_reports_reporter_id", "citizen_reports", ["reporter_id"])
    op.create_index("ix_citizen_reports_incident_id", "citizen_reports", ["incident_id"])
    op.execute(
        "CREATE INDEX ix_citizen_reports_embedding_hnsw "
        "ON citizen_reports USING hnsw (description_embedding vector_cosine_ops);"
    )

    op.create_table(
        "evidence",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("report_id", sa.Uuid(), nullable=True),
        sa.Column("incident_id", sa.Uuid(), nullable=False),
        sa.Column("media_type", sa.String(length=16), nullable=False),
        sa.Column("storage_key", sa.String(length=512), nullable=False),
        sa.Column("scan_status", sa.String(length=16), nullable=False),
        sa.Column("is_post_repair", sa.Boolean(), nullable=False),
        sa.Column("vision_metadata", _JSONB, nullable=True),
        sa.Column("transcript", sa.Text(), nullable=True),
        sa.Column("sha256_hash", sa.String(length=64), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["report_id"], ["citizen_reports.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_evidence_incident_scan", "evidence", ["incident_id", "scan_status"])

    op.create_table(
        "incident_confirmations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("incident_id", sa.Uuid(), nullable=False),
        sa.Column("user_id", sa.Uuid(), nullable=False),
        sa.Column("confirmation_type", sa.String(length=24), nullable=False),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("incident_id", "user_id", name="uq_incident_confirmations_inc_user"),
    )

    op.create_table(
        "geographic_locations",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("incident_id", sa.Uuid(), nullable=False),
        sa.Column("gps_accuracy_m", sa.Float(), nullable=True),
        sa.Column("location_source", sa.String(length=24), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("sensitive_location", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["incident_id"], ["incidents.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("incident_id"),
    )


def downgrade() -> None:
    """Drop DB-005..012 tables."""
    op.drop_table("geographic_locations")
    op.drop_table("incident_confirmations")
    op.drop_index("ix_evidence_incident_scan", table_name="evidence")
    op.drop_table("evidence")
    op.execute("DROP INDEX IF EXISTS ix_citizen_reports_embedding_hnsw;")
    op.drop_index("ix_citizen_reports_incident_id", table_name="citizen_reports")
    op.drop_index("ix_citizen_reports_reporter_id", table_name="citizen_reports")
    op.drop_table("citizen_reports")
    op.drop_index("ix_incidents_queue", table_name="incidents")
    op.drop_table("incidents")
    op.drop_table("incident_categories")
    op.drop_index("ix_road_segments_road_code", table_name="road_segments")
    op.drop_index("ix_road_segments_osm_way_id", table_name="road_segments")
    op.drop_table("road_segments")
    op.drop_index("ix_admin_regions_level_parent", table_name="administrative_regions")
    op.drop_table("administrative_regions")
