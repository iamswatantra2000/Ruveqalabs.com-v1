"""waitlist_entries: global (not tenant) list behind ruveqalabs.com

No tenant_id, so no RLS: an entry belongs to no tenant. The app role gets access through the
schema's default privileges, like every other table.

Revision ID: 0004
Revises: 0003
Create Date: 2026-12-05
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ROLES = (
    "quality_engineer",
    "quality_head",
    "plant_head",
    "process_engineer",
    "supplier_quality",
    "other",
)


def upgrade() -> None:
    allowed = ", ".join(f"'{r}'" for r in ROLES)
    op.create_table(
        "waitlist_entries",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            server_default=sa.text("gen_random_uuid()"),
            nullable=False,
        ),
        sa.Column("position", sa.BigInteger(), sa.Identity(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("role", sa.Text(), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "email = lower(btrim(email))", name=op.f("ck_waitlist_entries_email_normalised")
        ),
        sa.CheckConstraint(f"role IN ({allowed})", name=op.f("ck_waitlist_entries_role_known")),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_waitlist_entries")),
        sa.UniqueConstraint("email", name=op.f("uq_waitlist_entries_email")),
        sa.UniqueConstraint("position", name=op.f("uq_waitlist_entries_position")),
    )


def downgrade() -> None:
    op.drop_table("waitlist_entries")
