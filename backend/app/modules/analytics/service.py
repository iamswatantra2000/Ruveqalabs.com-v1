"""Public interface of the analytics module; the only thing other modules may import."""

from app.modules.analytics import pareto
from app.modules.analytics.capability import (
    FAIR,
    GOOD,
    MIN_PARTS,
    Capability,
    WeekPoint,
    by_week,
    measure,
    says,
)
from app.modules.analytics.spc import GROUP, LEARN, Drift, Group, Normal, Reading, read

__all__ = [
    "FAIR", "GOOD", "GROUP", "LEARN", "MIN_PARTS", "Capability", "Drift", "Group", "Normal",
    "Reading", "WeekPoint", "by_week", "measure", "pareto", "read", "says",
]  # fmt: skip
