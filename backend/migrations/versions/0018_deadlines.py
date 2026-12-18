"""deadlines: the customer's due date, an action owner's email, and the reminders sent

Step 8 of docs/plans/8d-any-plant.md.

Revision ID: 0018
Revises: 0017
Create Date: 2026-12-18 18:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0018"
down_revision: str | None = "0017"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def upgrade() -> None:
    op.add_column("ncrs", sa.Column("due_on", sa.Date(), nullable=True))
    op.add_column("capa_actions", sa.Column("owner_email", sa.Text(), nullable=True))
    op.create_unique_constraint(
        op.f("uq_capa_actions_tenant_id_id"), "capa_actions", ["tenant_id", "id"]
    )
    op.create_table(
        "reminders",
        sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("action_id", sa.UUID(), nullable=False),
        sa.Column("due_on", sa.Date(), nullable=False),
        sa.Column("round", sa.Integer(), nullable=False),
        sa.Column("email", sa.Text(), nullable=False),
        sa.Column("status", sa.Text(), nullable=False),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("tried_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("status IN ('sent', 'failed')", name=op.f("ck_reminders_status")),
        sa.ForeignKeyConstraint(
            ["tenant_id", "action_id"],
            ["capa_actions.tenant_id", "capa_actions.id"],
            name=op.f("fk_reminders_tenant_id_action_id_capa_actions"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_reminders_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_reminders")),
        sa.UniqueConstraint(
            "action_id", "due_on", "round", name=op.f("uq_reminders_action_id_due_on_round")
        ),
    )
    op.execute(f"""
        ALTER TABLE reminders ENABLE ROW LEVEL SECURITY;
        ALTER TABLE reminders FORCE ROW LEVEL SECURITY;
        CREATE POLICY reminders_isolation ON reminders FOR ALL
            USING ({RULE}) WITH CHECK ({RULE});
    """)


def downgrade() -> None:
    op.drop_table("reminders")
    op.drop_constraint(op.f("uq_capa_actions_tenant_id_id"), "capa_actions", type_="unique")
    op.drop_column("capa_actions", "owner_email")
    op.drop_column("ncrs", "due_on")
