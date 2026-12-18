"""ncr_photos: photos in the 8D (the pictures are in object storage)

Step 7 of docs/plans/8d-any-plant.md.

Revision ID: 0017
Revises: 0016
Create Date: 2026-12-18 16:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0017"
down_revision: str | None = "0016"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.create_table(
        "ncr_photos",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("ncr_id", sa.UUID(), nullable=False),
        sa.Column("section", sa.Text(), nullable=False),
        sa.Column("caption", sa.Text(), nullable=False),
        sa.Column("storage_key", sa.Text(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=False),
        sa.Column("height", sa.Integer(), nullable=False),
        sa.Column("added_by", sa.UUID(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "section IN ('D2', 'D3', 'D4', 'D6')", name=op.f("ck_ncr_photos_section")
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "ncr_id"],
            ["ncrs.tenant_id", "ncrs.id"],
            name=op.f("fk_ncr_photos_tenant_id_ncr_id_ncrs"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_ncr_photos_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "added_by"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_ncr_photos_tenant_id_added_by_users"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ncr_photos")),
    )
    op.create_index("ix_ncr_photos_ncr_id", "ncr_photos", ["ncr_id"])
    op.execute(f"""
        ALTER TABLE ncr_photos ENABLE ROW LEVEL SECURITY;
        ALTER TABLE ncr_photos FORCE ROW LEVEL SECURITY;
        CREATE POLICY ncr_photos_isolation ON ncr_photos FOR ALL
            USING ({RULE}) WITH CHECK ({RULE});
    """)


def downgrade() -> None:
    op.drop_table("ncr_photos")
