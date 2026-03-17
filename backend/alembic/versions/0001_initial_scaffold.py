"""initial scaffold

Revision ID: 0001
Revises:
Create Date: 2026-03-11 00:00:00.000000

Sprint 0 — Migración inicial.
No crea tablas concretas ya que BaseModel es abstracto.
Las migraciones de modelos concretos se generarán en sprints posteriores.
"""
from alembic import op  # noqa: F401
import sqlalchemy as sa  # noqa: F401

# revision identifiers, used by Alembic
revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    pass


def downgrade() -> None:
    pass
