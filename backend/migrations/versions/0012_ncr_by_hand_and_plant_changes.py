"""ncr_items gain kind, pieces and by_hand; plant_changes holds "what changed?" (ADR-014)

Existing items stay serials from the plant data, worth one piece each.

Revision ID: 0012
Revises: 0011
Create Date: 2026-12-17 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0012"
down_revision: str | None = "0011"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.add_column(
        "ncr_items", sa.Column("unit_kind", sa.Text(), server_default="serial", nullable=False)
    )
    op.add_column("ncr_items", sa.Column("qty_affected", sa.Integer(), nullable=True))
    op.add_column(
        "ncr_items",
        sa.Column("by_hand", sa.Boolean(), server_default=sa.text("false"), nullable=False),
    )
    op.create_check_constraint(
        op.f("ck_ncr_items_unit_kind"), "ncr_items", "unit_kind IN ('serial', 'lot')"
    )
    op.create_check_constraint(op.f("ck_ncr_items_qty_affected"), "ncr_items", "qty_affected > 0")
    op.create_table(
        "plant_changes",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("line", sa.Text(), nullable=True),
        sa.Column("station", sa.Text(), nullable=True),
        sa.Column("equipment_id", sa.Text(), nullable=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("before", sa.Text(), nullable=True),
        sa.Column("after", sa.Text(), nullable=True),
        sa.Column("reference", sa.Text(), nullable=True),
        sa.Column("import_job_id", sa.UUID(), nullable=True),
        sa.Column("source_row", sa.Integer(), nullable=True),
        sa.Column("ncr_id", sa.UUID(), nullable=True),
        sa.Column("entered_by", sa.UUID(), nullable=True),
        sa.Column("withdrawn_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("withdrawn_by", sa.UUID(), nullable=True),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "kind IN ('tool', 'material', 'person', 'method', 'setting', 'measurement', 'other')",
            name=op.f("ck_plant_changes_kind"),
        ),
        sa.CheckConstraint("ended_at >= started_at", name=op.f("ck_plant_changes_ended_at")),
        sa.CheckConstraint(
            "(import_job_id IS NOT NULL AND source_row IS NOT NULL "
            "AND ncr_id IS NULL AND entered_by IS NULL) OR "
            "(import_job_id IS NULL AND source_row IS NULL "
            "AND ncr_id IS NOT NULL AND entered_by IS NOT NULL)",
            name=op.f("ck_plant_changes_one_source"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_plant_changes_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "import_job_id"],
            ["import_jobs.tenant_id", "import_jobs.id"],
            name=op.f("fk_plant_changes_tenant_id_import_job_id_import_jobs"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "ncr_id"],
            ["ncrs.tenant_id", "ncrs.id"],
            name=op.f("fk_plant_changes_tenant_id_ncr_id_ncrs"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "entered_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_plant_changes_tenant_id_entered_by_users"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "withdrawn_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_plant_changes_tenant_id_withdrawn_by_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_plant_changes")),
    )
    op.create_index("ix_plant_changes_ncr_id", "plant_changes", ["ncr_id"])
    op.create_index(
        "ix_plant_changes_plant_started", "plant_changes", ["tenant_id", "plant_id", "started_at"]
    )
    op.execute(f"""
        ALTER TABLE plant_changes ENABLE ROW LEVEL SECURITY;
        ALTER TABLE plant_changes FORCE ROW LEVEL SECURITY;
        CREATE POLICY plant_changes_isolation ON plant_changes
            FOR ALL USING ({RULE}) WITH CHECK ({RULE});
    """)


def downgrade() -> None:
    op.drop_table("plant_changes")
    op.drop_constraint(op.f("ck_ncr_items_qty_affected"), "ncr_items", type_="check")
    op.drop_constraint(op.f("ck_ncr_items_unit_kind"), "ncr_items", type_="check")
    op.drop_column("ncr_items", "by_hand")
    op.drop_column("ncr_items", "qty_affected")
    op.drop_column("ncr_items", "unit_kind")
