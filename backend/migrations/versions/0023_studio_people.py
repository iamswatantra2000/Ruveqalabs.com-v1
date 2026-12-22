"""Rlabs Studio: who has seen the welcome animation

Revision ID: 0023
Revises: 0022
Create Date: 2026-12-22 23:55:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0023"
down_revision: str | None = "0022"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "studio_people",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column(
            "welcomed_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_studio_people_tenant_id_user_id_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_studio_people")),
        sa.UniqueConstraint(
            "tenant_id", "user_id", name=op.f("uq_studio_people_tenant_id_user_id")
        ),
    )
    # A person, not a plant: the company is the only boundary.
    op.execute("""
        ALTER TABLE studio_people ENABLE ROW LEVEL SECURITY;
        ALTER TABLE studio_people FORCE ROW LEVEL SECURITY;
        CREATE POLICY studio_people_isolation ON studio_people FOR ALL
            USING (tenant_id = rls_tenant_id()) WITH CHECK (tenant_id = rls_tenant_id());
    """)


def downgrade() -> None:
    op.drop_table("studio_people")
