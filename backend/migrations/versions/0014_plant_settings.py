"""defect_codes, process_limits, stock_locations; plants gain the serial and staff ID examples

ADR-015. Every plant so far ran on the demo plant's values, which were fixed in code. They move into
rows here, so no existing plant changes behaviour. New plants start empty.

Revision ID: 0014
Revises: 0013
Create Date: 2026-12-17 22:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0014"
down_revision: str | None = "0013"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"
TABLES = ("defect_codes", "process_limits", "stock_locations")


def _common(table: str) -> list[sa.Column | sa.Constraint]:  # type: ignore[type-arg]
    return [
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f(f"fk_{table}_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f(f"pk_{table}")),
    ]


def upgrade() -> None:
    op.add_column("plants", sa.Column("serial_example", sa.Text(), nullable=True))
    op.add_column("plants", sa.Column("staff_id_example", sa.Text(), nullable=True))
    op.create_table(
        "defect_codes",
        *_common("defect_codes"),
        sa.Column("code", sa.Text(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("words", postgresql.ARRAY(sa.Text()), server_default="{}", nullable=False),
        sa.UniqueConstraint("plant_id", "code", name=op.f("uq_defect_codes_plant_id_code")),
    )
    op.create_table(
        "process_limits",
        *_common("process_limits"),
        sa.Column("part_no", sa.Text(), nullable=False),
        sa.Column("station", sa.Text(), nullable=False),
        sa.Column("parameter", sa.Text(), nullable=False),
        sa.Column("unit", sa.Text(), nullable=True),
        sa.Column("low", sa.Double(), nullable=True),
        sa.Column("high", sa.Double(), nullable=True),
        sa.CheckConstraint(
            "coalesce(low, high) IS NOT NULL AND coalesce(low <= high, true)",
            name=op.f("ck_process_limits_low_high"),
        ),
    )
    op.create_index("ix_process_limits_plant_id", "process_limits", ["plant_id"])
    op.create_table(
        "stock_locations",
        *_common("stock_locations"),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("meaning", sa.Text(), nullable=False),
        sa.CheckConstraint(
            "meaning IN ('stock', 'customer', 'scrapped')", name=op.f("ck_stock_locations_meaning")
        ),
        sa.UniqueConstraint("plant_id", "name", name=op.f("uq_stock_locations_plant_id_name")),
    )
    # Forced RLS hides plants from the owner too; lift it only for these copies.
    op.execute("""
        ALTER TABLE plants NO FORCE ROW LEVEL SECURITY;
        UPDATE plants SET serial_example = 'BRK220-L3-0047815', staff_id_example = 'OP114';
        INSERT INTO defect_codes (tenant_id, plant_id, code, name, words)
            SELECT p.tenant_id, p.id, d.code, d.name, d.words FROM plants p, (VALUES
                ('CRK-01', 'Crack', ARRAY['cracked']),
                ('SCR-02', 'Scratch', ARRAY[]::text[]),
                ('DIM-03', 'Dimension out of tolerance', ARRAY['dimension']),
                ('BUR-04', 'Burr', ARRAY[]::text[])) AS d (code, name, words);
        INSERT INTO process_limits (tenant_id, plant_id, part_no, station, parameter, unit, low, high)
            SELECT p.tenant_id, p.id, 'BRK-220', l.station, l.parameter, 'kN', l.low, l.high
            FROM plants p, (VALUES
                ('ST10', 'press_force', 280, 340),
                ('ST20', 'press_force', 160, 195),
                ('ST30', 'press_force', 40, 58),
                ('ST40', 'marking_force', 0.8, 1.6)) AS l (station, parameter, low, high);
        INSERT INTO stock_locations (tenant_id, plant_id, name, meaning)
            SELECT p.tenant_id, p.id, s.name, s.meaning
            FROM plants p, (VALUES ('CUST', 'customer'), ('SCRAP', 'scrapped')) AS s (name, meaning);
        ALTER TABLE plants FORCE ROW LEVEL SECURITY;
    """)
    for t in TABLES:
        op.execute(f"""
            ALTER TABLE {t} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {t} FORCE ROW LEVEL SECURITY;
            CREATE POLICY {t}_isolation ON {t} FOR ALL USING ({RULE}) WITH CHECK ({RULE});
        """)


def downgrade() -> None:
    for t in TABLES:
        op.drop_table(t)
    op.drop_column("plants", "staff_id_example")
    op.drop_column("plants", "serial_example")
