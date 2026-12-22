"""Public interface of the analytics module; the only thing other modules may import."""

from app.modules.analytics.spc import GROUP, LEARN, Drift, Group, Normal, Reading, read

__all__ = ["GROUP", "LEARN", "Drift", "Group", "Normal", "Reading", "read"]
