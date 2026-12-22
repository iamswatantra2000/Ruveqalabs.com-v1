"""ncr supplier: the supplier an engineer marked as the cause of an NCR

Task 2 of docs/plans/supplier-quality.md. A column on `ncrs`, which already has tenant_id,
forced RLS and its policy; no new table.

Revision ID: 0021
Revises: 0020
Create Date: 2026-12-21 12:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0021"
down_revision: str | None = "0020"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column("ncrs", sa.Column("supplier_code", sa.Text(), nullable=True))
    op.create_index(
        "ix_ncrs_supplier",
        "ncrs",
        ["tenant_id", "plant_id", "supplier_code"],
        postgresql_where=sa.text("supplier_code IS NOT NULL"),
    )


def downgrade() -> None:
    op.drop_index("ix_ncrs_supplier", table_name="ncrs")
    op.drop_column("ncrs", "supplier_code")
