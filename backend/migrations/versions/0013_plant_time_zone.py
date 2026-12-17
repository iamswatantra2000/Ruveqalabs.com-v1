"""plants gain time_zone (IANA name): times are read and shown in the plant's own time

Every plant so far is the demo plant in India. There is no default on purpose: a new plant must
say its zone, because a wrong guess shifts every time in its 8Ds.

Revision ID: 0013
Revises: 0012
Create Date: 2026-12-17 20:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0013"
down_revision: str | None = "0012"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # The default fills existing rows without an UPDATE, which forced RLS would hide from us.
    op.add_column(
        "plants",
        sa.Column("time_zone", sa.Text(), nullable=False, server_default="Asia/Kolkata"),
    )
    op.alter_column("plants", "time_zone", server_default=None)


def downgrade() -> None:
    op.drop_column("plants", "time_zone")
