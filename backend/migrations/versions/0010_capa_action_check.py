"""capa_actions.check: how each action will be verified (D6)

Revision ID: 0010
Revises: 0009
Create Date: 2026-12-14 21:13:06.917643
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "0010"
down_revision: str | None = "0009"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("capa_actions", sa.Column("check", sa.Text(), nullable=True))


def downgrade() -> None:
    op.drop_column("capa_actions", "check")
