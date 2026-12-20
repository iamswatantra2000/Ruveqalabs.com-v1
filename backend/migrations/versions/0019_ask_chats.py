"""ask_chats and ask_turns: each person's chats with the Quality agent

Revision ID: 0019
Revises: 0018
Create Date: 2026-12-20 13:00:00
"""

from collections.abc import Sequence
from typing import Any

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0019"
down_revision: str | None = "0018"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

RULE = "tenant_id = rls_tenant_id() AND plant_id = ANY (rls_plant_ids())"


def _id() -> sa.Column[Any]:
    return sa.Column("id", sa.UUID(), server_default=sa.text("gen_random_uuid()"), nullable=False)


def _now(name: str) -> sa.Column[Any]:
    return sa.Column(
        name, sa.DateTime(timezone=True), server_default=sa.text("now()"), nullable=False
    )


def upgrade() -> None:
    op.create_table(
        "ask_chats",
        _id(),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("user_id", sa.UUID(), nullable=False),
        sa.Column("title", sa.Text(), nullable=False),
        _now("created_at"),
        _now("updated_at"),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_ask_chats_tenant_id_plant_id_plants"),
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "user_id"],
            ["users.tenant_id", "users.id"],
            name=op.f("fk_ask_chats_tenant_id_user_id_users"),
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ask_chats")),
        sa.UniqueConstraint("tenant_id", "id", name=op.f("uq_ask_chats_tenant_id_id")),
    )
    op.create_index(
        "ix_ask_chats_user_id_plant_id_updated_at",
        "ask_chats",
        ["user_id", "plant_id", "updated_at"],
    )
    op.create_table(
        "ask_turns",
        _id(),
        sa.Column("tenant_id", sa.UUID(), nullable=False),
        sa.Column("plant_id", sa.UUID(), nullable=False),
        sa.Column("chat_id", sa.UUID(), nullable=False),
        sa.Column("n", sa.Integer(), nullable=False),
        sa.Column("text", sa.Text(), nullable=False),
        sa.Column("outcome", sa.Text(), nullable=False),
        sa.Column("read", JSONB(), nullable=True),
        sa.Column("answer", JSONB(), nullable=True),
        _now("created_at"),
        sa.CheckConstraint(
            "outcome IN ('done', 'need', 'cant')", name=op.f("ck_ask_turns_outcome")
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "chat_id"],
            ["ask_chats.tenant_id", "ask_chats.id"],
            name=op.f("fk_ask_turns_tenant_id_chat_id_ask_chats"),
            ondelete="CASCADE",
        ),
        sa.ForeignKeyConstraint(
            ["tenant_id", "plant_id"],
            ["plants.tenant_id", "plants.id"],
            name=op.f("fk_ask_turns_tenant_id_plant_id_plants"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_ask_turns")),
        sa.UniqueConstraint("chat_id", "n", name=op.f("uq_ask_turns_chat_id_n")),
    )
    for table in ("ask_chats", "ask_turns"):
        op.execute(f"""
            ALTER TABLE {table} ENABLE ROW LEVEL SECURITY;
            ALTER TABLE {table} FORCE ROW LEVEL SECURITY;
            CREATE POLICY {table}_isolation ON {table} FOR ALL
                USING ({RULE}) WITH CHECK ({RULE});
        """)


def downgrade() -> None:
    op.drop_table("ask_turns")
    op.drop_table("ask_chats")
