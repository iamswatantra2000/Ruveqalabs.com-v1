"""memberships.roles may hold only the 8 fixed roles

The list is written out here on purpose: a migration must not change when code changes later.
tests/integration/test_migrations.py checks it matches app.core.permissions.Role.

Revision ID: 0003
Revises: 0002
Create Date: 2026-12-05
"""

from collections.abc import Sequence

from alembic import op

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

ROLES = (
    "admin",
    "quality_engineer",
    "quality_head",
    "process_engineer",
    "production_supervisor",
    "plant_head",
    "supplier_quality_engineer",
    "auditor",
)


def upgrade() -> None:
    allowed = ", ".join(f"'{r}'" for r in ROLES)
    op.create_check_constraint(
        op.f("ck_memberships_roles_known"), "memberships", f"roles <@ ARRAY[{allowed}]::text[]"
    )


def downgrade() -> None:
    op.drop_constraint(op.f("ck_memberships_roles_known"), "memberships", type_="check")
