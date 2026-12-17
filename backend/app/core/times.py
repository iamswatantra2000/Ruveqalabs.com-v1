"""Plant time: stored in UTC, shown in the plant's own time zone, never the server's."""

from datetime import datetime
from zoneinfo import ZoneInfo


def plant_time(at: datetime | str, time_zone: str, *, year: bool = False) -> str:
    """ "20 Nov 21:55", or "20 Nov 2026 21:55" with `year`."""
    ts = datetime.fromisoformat(at) if isinstance(at, str) else at
    form = "%-d %b %Y %H:%M" if year else "%-d %b %H:%M"
    return ts.astimezone(ZoneInfo(time_zone)).strftime(form)


def clock_change(local: datetime, zone: ZoneInfo) -> str | None:
    """Whether a wall-clock time without an offset is "repeated" (clocks went back, so it happened
    twice) or "skipped" (clocks went forward, so it never happened)."""
    early, late = (local.replace(tzinfo=zone, fold=f).utcoffset() for f in (0, 1))
    if early is None or late is None or early == late:
        return None
    return "repeated" if early > late else "skipped"
