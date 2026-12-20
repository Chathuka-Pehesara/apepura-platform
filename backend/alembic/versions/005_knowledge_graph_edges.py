"""DB-020: Incident Knowledge Graph Relationships migration (TASK-053).

Revision ID: 005_knowledge_graph_edges
Revises: 004_authorities_resolutions
"""

from __future__ import annotations

import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from alembic import op

revision = "005_knowledge_graph_edges"
down_revision = "004_authorities_resolutions"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "incident_relationships",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("source_incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("target_incident_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("relationship_type", sa.String(length=64), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False, server_default="0.5"),
        sa.Column("created_by", sa.String(length=64), nullable=False, server_default="AG-007"),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            nullable=False,
            server_default=sa.func.now(),
        ),
    )
    op.create_index(
        "ix_incident_relationships_source",
        "incident_relationships",
        ["source_incident_id"],
    )
    op.create_index(
        "ix_incident_relationships_target",
        "incident_relationships",
        ["target_incident_id"],
    )


def downgrade() -> None:
    op.drop_index("ix_incident_relationships_target", table_name="incident_relationships")
    op.drop_index("ix_incident_relationships_source", table_name="incident_relationships")
    op.drop_table("incident_relationships")
