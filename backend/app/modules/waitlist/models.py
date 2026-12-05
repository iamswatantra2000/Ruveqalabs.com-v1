"""Tables owned by the waitlist module.

Global on purpose: a waitlist entry belongs to no tenant, so it has no tenant_id and no RLS.
Only the API's own code reads it; nothing tenant-facing ever joins to it.
"""

import uuid
from datetime import datetime

from sqlalchemy import BigInteger, CheckConstraint, Identity, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.core.db import Base
from app.core.model_types import created_at_col, uuid_pk

ROLES = (
    "quality_engineer",
    "quality_head",
    "plant_head",
    "process_engineer",
    "supplier_quality",
    "other",
)


class WaitlistEntry(Base):
    __tablename__ = "waitlist_entries"
    __table_args__ = (
        CheckConstraint("email = lower(btrim(email))", name="email_normalised"),
        CheckConstraint(f"role IN ({', '.join(repr(r) for r in ROLES)})", name="role_known"),
    )

    id: Mapped[uuid.UUID] = uuid_pk()
    # Place in line: 1, 2, 3 ... (gaps are fine; only the order matters).
    position: Mapped[int] = mapped_column(BigInteger, Identity(), nullable=False, unique=True)
    email: Mapped[str] = mapped_column(Text, nullable=False, unique=True)
    role: Mapped[str] = mapped_column(Text, nullable=False)
    created_at: Mapped[datetime] = created_at_col()
