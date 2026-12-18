"""Lots, pieces, start times and machines in the plant data (ADR-014, step 6)

Rows already loaded become serials worth one piece, so today's results don't change.

Revision ID: 0016
Revises: 0015
Create Date: 2026-12-18 15:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0016"
down_revision: str | None = "0015"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "production_events",
        sa.Column("unit_kind", sa.Text(), server_default="serial", nullable=False),
    )
    op.add_column(
        "production_events", sa.Column("qty", sa.Integer(), server_default="1", nullable=False)
    )
    op.add_column(
        "production_events", sa.Column("ts_start", sa.DateTime(timezone=True), nullable=True)
    )
    for table in ("production_events", "process_parameters", "quality_results"):
        op.add_column(table, sa.Column("equipment_id", sa.Text(), nullable=True))
    op.add_column("quality_results", sa.Column("qty_checked", sa.Integer(), nullable=True))
    op.add_column("quality_results", sa.Column("qty_failed", sa.Integer(), nullable=True))
    op.create_check_constraint(
        op.f("ck_production_events_unit_kind"),
        "production_events",
        "unit_kind IN ('serial', 'lot')",
    )
    op.create_check_constraint(op.f("ck_production_events_qty"), "production_events", "qty > 0")
    op.create_check_constraint(
        op.f("ck_production_events_ts_start"), "production_events", "ts_start <= ts"
    )
    # "The newest export of a lot counts" is asked for every lot row a trace reads.
    op.create_index(
        "ix_production_events_lots",
        "production_events",
        ["tenant_id", "plant_id", "serial_no"],
        postgresql_where=sa.text("unit_kind = 'lot'"),
    )


def downgrade() -> None:
    op.drop_index("ix_production_events_lots", "production_events")
    for name in ("ts_start", "qty", "unit_kind"):
        op.drop_constraint(op.f(f"ck_production_events_{name}"), "production_events")
    for name in ("qty_failed", "qty_checked"):
        op.drop_column("quality_results", name)
    for table in ("quality_results", "process_parameters", "production_events"):
        op.drop_column(table, "equipment_id")
    for name in ("ts_start", "qty", "unit_kind"):
        op.drop_column("production_events", name)
