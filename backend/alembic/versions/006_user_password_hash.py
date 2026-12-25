"""006_user_password_hash: Add password_hash column to users table.

Revision ID: 006_user_password_hash
Revises: 005_knowledge_graph_edges
"""

from __future__ import annotations

import sqlalchemy as sa

from alembic import op

revision: str = "006_user_password_hash"
down_revision: str | None = "005_knowledge_graph_edges"
branch_labels: tuple[str, ...] | None = None
depends_on: tuple[str, ...] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "password_hash")
