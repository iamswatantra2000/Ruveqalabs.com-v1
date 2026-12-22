"""Rlabs Studio: past parts of a station, to compare two versions on

Slice 1.5 of docs/plans/rlabs-studio-development-plan.md.

Revision ID: 0024
Revises: 0023
Create Date: 2026-12-23 00:30:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0024"
down_revision: str | None = "0023"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.create_table(
        "studio_part_sets",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("process_id", sa.UUID(), nullable=False),
        sa.Column("file_name", sa.Text(), nullable=False),
        sa.Column("fingerprint", sa.Text(), nullable=False),
        sa.Column("parts", sa.Integer(), nullable=False),
        sa.Column("first_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("columns", postgresql.ARRAY(sa.Text()), nullable=False),
        sa.Column("data", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("loaded_by", sa.UUID(), nullable=False),
        sa.Column(
            "loaded_at", sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
        ),
        sa.CheckConstraint("parts > 0", name=op.f("ck_studio_part_sets_parts")),
        sa.ForeignKeyConstraint(
            ["tenant_id", "loaded_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_studio_part_sets_tenant_id_loaded_by_users"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_studio_part_sets_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "process_id"],
            ["studio_processes.tenant_id", "studio_processes.id"],
            name=op.f("fk_studio_part_sets_tenant_id_process_id_studio_processes"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_studio_part_sets")),
        sa.UniqueConstraint(
            "process_id", "fingerprint", name=op.f("uq_studio_part_sets_process_id_fingerprint")
        ),
    )
    op.execute(f"""
        ALTER TABLE studio_part_sets ENABLE ROW LEVEL SECURITY;
        ALTER TABLE studio_part_sets FORCE ROW LEVEL SECURITY;
        CREATE POLICY studio_part_sets_isolation ON studio_part_sets FOR ALL
            USING ({RULE}) WITH CHECK ({RULE});
    """)


def downgrade() -> None:
    op.drop_table("studio_part_sets")
