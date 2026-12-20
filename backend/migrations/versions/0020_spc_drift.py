"""SPC drift warnings: checks, warnings, who was emailed, who wants no emails

Task 3 of docs/plans/spc-drift.md.

Revision ID: 0020
Revises: 0019
Create Date: 2026-12-20 21:02:26.389863
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0020"
down_revision: str | None = "0019"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

TENANT = "tenant_id = rls_tenant_id()"
RULE = f"{TENANT} AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.create_table(
        "drift_checks",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("waiting", sa.Boolean(), nullable=False),
        sa.Column("tried_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("done_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("newest_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("watched", sa.Integer(), server_default="0", nullable=False),
        sa.Column("learning", sa.Integer(), server_default="0", nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_drift_checks_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_drift_checks")),
        sa.UniqueConstraint(
            "tenant_id", "plant_id", name=op.f("uq_drift_checks_tenant_id_plant_id")
        ),
    )
    op.create_table(
        "drift_email_off",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_drift_email_off_tenant_id_user_id_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_drift_email_off")),
        sa.UniqueConstraint(
            "tenant_id", "user_id", name=op.f("uq_drift_email_off_tenant_id_user_id")
        ),
    )
    op.create_table(
        "drift_warnings",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("line", sa.Text(), nullable=False),
        sa.Column("station", sa.Text(), nullable=False),
        sa.Column("equipment_id", sa.Text(), nullable=True),
        sa.Column("parameter", sa.Text(), nullable=False),
        sa.Column("unit", sa.Text(), nullable=True),
        sa.Column("part_no", sa.Text(), nullable=True),
        sa.Column("kind", sa.Text(), nullable=False),
        sa.Column("after_change", sa.Boolean(), nullable=False),
        sa.Column("settled", sa.Boolean(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("found_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("last_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("normal", sa.Double(), nullable=False),
        sa.Column("now", sa.Double(), nullable=False),
        sa.Column("low", sa.Double(), nullable=True),
        sa.Column("high", sa.Double(), nullable=True),
        sa.Column("parts", sa.Integer(), nullable=False),
        sa.Column("outside", sa.Integer(), nullable=False),
        sa.Column("changes", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("chart", postgresql.JSONB(astext_type=sa.Text()), nullable=False),
        sa.Column("status", sa.Text(), server_default="open", nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("checked_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("checked_by", sa.UUID(), nullable=True),
        sa.Column("reason", sa.Text(), nullable=True),
        sa.Column("ncr_id", sa.UUID(), nullable=True),
        sa.CheckConstraint(
            "(status = 'checked') = (checked_at IS NOT NULL AND checked_by IS NOT NULL)",
            name=op.f("ck_drift_warnings_checked"),
        ),
        sa.CheckConstraint("kind IN ('jump', 'creep')", name=op.f("ck_drift_warnings_kind")),
        sa.CheckConstraint(
            "status IN ('open', 'checked', 'removed')", name=op.f("ck_drift_warnings_status")
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "checked_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_drift_warnings_tenant_id_checked_by_users"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "ncr_id"],
            ["ncrs.tenant_id", "ncrs.id"],
            name=op.f("fk_drift_warnings_tenant_id_ncr_id_ncrs"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_drift_warnings_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_drift_warnings")),
        sa.UniqueConstraint("tenant_id", "id", name=op.f("uq_drift_warnings_tenant_id_id")),
    )
    op.create_index(
        "ix_drift_warnings_plant_status",
        "drift_warnings",
        ["tenant_id", "plant_id", "status"],
        unique=False,
    )
    op.create_table(
        "drift_emails",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("warning_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("tried_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('sent', 'failed')", name=op.f("ck_drift_emails_status")),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_drift_emails_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_drift_emails_tenant_id_user_id_users"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "warning_id"],
            ["drift_warnings.tenant_id", "drift_warnings.id"],
            name=op.f("fk_drift_emails_tenant_id_warning_id_drift_warnings"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_drift_emails")),
        sa.UniqueConstraint(
            "warning_id", "user_id", name=op.f("uq_drift_emails_warning_id_user_id")
        ),
    )
    op.create_index(
        "ix_process_parameters_series",
        "process_parameters",
        ["tenant_id", "plant_id", "line", "station", "parameter", "ts"],
        unique=False,
    )
    for table in ("drift_checks", "drift_warnings", "drift_emails", "drift_email_off"):
        rule = TENANT if table == "drift_email_off" else RULE  # a person, not a plant
        op.execute(f"""
            ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY {table}_isolation ON {table} FOR ALL
                USING ({rule}) WITH CHECK ({rule});
        """)


def downgrade() -> None:
    op.drop_index("ix_process_parameters_series", table_name="process_parameters")
    op.drop_table("drift_emails")
    op.drop_index("ix_drift_warnings_plant_status", table_name="drift_warnings")
    op.drop_table("drift_warnings")
    op.drop_table("drift_email_off")
    op.drop_table("drift_checks")
