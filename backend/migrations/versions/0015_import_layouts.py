"""import_layouts and import_jobs.match: what the columns of a plant's own files hold

Step 5 of docs/plans/8d-any-plant.md. Existing imports used the built-in template: no match.

Revision ID: 0015
Revises: 0014
Create Date: 2026-12-18 00:30:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0015"
down_revision: str | None = "0014"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.add_column("import_jobs", sa.Column("match", JSONB(), nullable=True))
    op.create_table(
        "import_layouts",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("name", sa.Text(), nullable=False),
        sa.Column("sheets", JSONB(), nullable=False),
        sa.Column("created_by", sa.UUID(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column("confirmed_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_import_layouts_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "created_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_import_layouts_tenant_id_created_by_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_import_layouts")),
    )
    op.create_index("ix_import_layouts_plant_id", "import_layouts", ["plant_id"])
    op.execute(f"""
        ALTER TABLE import_layouts ENABLE ROW LEVEL SECURITY;
        ALTER TABLE import_layouts FORCE ROW LEVEL SECURITY;
        CREATE POLICY import_layouts_isolation ON import_layouts FOR ALL
            USING ({RULE}) WITH CHECK ({RULE});
    """)


def downgrade() -> None:
    op.drop_table("import_layouts")
    op.drop_column("import_jobs", "match")
