"""import_jobs.questions and read_as: how a file writes its dates and numbers

Existing imports get no questions: their reports stay as they were.

Revision ID: 0011
Revises: 0010
Create Date: 2026-12-17 12:00:00
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision: str = "0011"
down_revision: str | None = "0010"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    for name, empty in (("questions", "[]"), ("read_as", "{}")):
        op.add_column(
            "import_jobs",
            sa.Column(name, JSONB(), nullable=False, server_default=sa.text(f"'{empty}'::jsonb")),
        )


def downgrade() -> None:
    op.drop_column("import_jobs", "read_as")
    op.drop_column("import_jobs", "questions")
