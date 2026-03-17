"""create users table

Revision ID: 0002
Revises: 0001
Create Date: 2026-03-12 00:00:00.000000

Sprint 1 — Crea la tabla users con campos PII cifrados AES-256.
"""
import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.mssql import UNIQUEIDENTIFIER

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", UNIQUEIDENTIFIER, primary_key=True, nullable=False),
        sa.Column("open_user_id", sa.String(255), nullable=False),
        sa.Column("email", sa.String(500), nullable=False),
        sa.Column("name", sa.String(500), nullable=False),
        sa.Column("last_name", sa.String(500), nullable=True),
        sa.Column("role", sa.String(50), nullable=False, server_default="VIEW_USER"),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.text("1")),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("GETUTCDATE()")),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
        sa.Column("created_by", UNIQUEIDENTIFIER, nullable=True),
        sa.Column("updated_by", UNIQUEIDENTIFIER, nullable=True),
    )
    op.create_index("ix_users_open_user_id", "users", ["open_user_id"], unique=True)


def downgrade() -> None:
    op.drop_index("ix_users_open_user_id", table_name="users")
    op.drop_table("users")
