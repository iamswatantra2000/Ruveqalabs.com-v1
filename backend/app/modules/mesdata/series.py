"""SQL for measurements over time, for the drift check. Tenant-scoped, like trace.py.

A series is one measurement of one part number at one station and machine. A value loaded twice
counts once, from the newest load; values go by when they were measured, not when they were loaded.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

SAME = """pp.plant_id = :plant AND pp.line = :line AND pp.station = :station
    AND pp.parameter = :parameter AND pp.unit IS NOT DISTINCT FROM :unit
    AND pp.equipment_id IS NOT DISTINCT FROM :equipment_id"""

# Duplicates are found by sorting. Text keys sort bytewise ("C"): equal is equal either way, so
# the same rows survive, and it is several times faster than the database's language-aware order.
# DISTINCT ON and ORDER BY must list the same expressions, hence one string for both.
_C = [f'pp.{c} COLLATE "C"' for c in ("line", "station", "equipment_id", "parameter", "unit")]
_SERIAL = ['pp.serial_no COLLATE "C"', "pp.ts"]

_TEMPLATE = """
    part AS (
        SELECT serial_no, max(part_no) AS part_no FROM production_events
        WHERE plant_id = :plant AND part_no IS NOT NULL GROUP BY 1
    ),
    v AS (
        SELECT DISTINCT ON ({keys})
               pp.line, pp.station, pp.equipment_id, pp.parameter, pp.unit, part.part_no,
               pp.serial_no, pp.ts, pp.value
        FROM process_parameters pp LEFT JOIN part USING (serial_no)
        WHERE {where}
        ORDER BY {keys}, pp.id DESC
    )
"""
# Every series of a plant: sorted series first, the order the averages need next.
_VALUES = _TEMPLATE.replace("{keys}", ", ".join(_C + _SERIAL))
# One series (the series columns are all equal): the part first, which sorts much faster.
_ONE_SERIES = _TEMPLATE.replace("{keys}", ", ".join(_SERIAL + _C))

# A series' rows, grouped in the order v already has them, so they need no second full sort.
_SERIES = ", ".join(
    f'{c} COLLATE "C"'
    for c in ("line", "station", "equipment_id", "parameter", "unit", "part_no", "segment")
).replace('segment COLLATE "C"', "segment")


async def averages(
    session: AsyncSession, plant_id: uuid.UUID, size: int, cuts: list[dict[str, Any]]
) -> list[dict[str, Any]]:
    """Averages of `size` values, oldest first in each series, starting afresh at every cut that
    applies to it. A last group that isn't full is left out."""
    cols = ("line", "station", "equipment_id", "parameter", "unit", "part_no", "whole", "at")
    rows = await session.execute(
        text(f"""
            WITH {_VALUES.format(where="pp.plant_id = :plant")},
            cut AS (
                SELECT * FROM unnest(
                    CAST(:line AS text[]), CAST(:station AS text[]), CAST(:equipment_id AS text[]),
                    CAST(:parameter AS text[]), CAST(:unit AS text[]), CAST(:part_no AS text[]),
                    CAST(:whole AS bool[]), CAST(:at AS timestamptz[])
                ) AS c (line, station, equipment_id, parameter, unit, part_no, whole, at)
            ),
            s AS (
                SELECT v.*, (
                    SELECT count(*) FROM cut c
                    WHERE c.line = v.line AND c.station = v.station AND c.at <= v.ts
                      AND CASE WHEN c.whole  -- a tool change: every measurement at the station
                          THEN c.equipment_id IS NULL OR v.equipment_id IS NULL
                               OR c.equipment_id = v.equipment_id
                          ELSE c.equipment_id IS NOT DISTINCT FROM v.equipment_id
                               AND c.parameter = v.parameter
                               AND c.unit IS NOT DISTINCT FROM v.unit
                               AND c.part_no IS NOT DISTINCT FROM v.part_no END
                ) AS segment FROM v
            ),
            n AS (
                SELECT s.*, (row_number() OVER (
                    PARTITION BY {_SERIES}
                    ORDER BY ts, serial_no) - 1) / :size AS g
                FROM s
            )
            SELECT line, station, equipment_id, parameter, unit, part_no, segment,
                   min(ts) AS first_at, max(ts) AS last_at,
                   avg(value) AS mean, stddev_samp(value) AS sd
            FROM n GROUP BY 1, 2, 3, 4, 5, 6, 7, g HAVING count(*) = :size
            ORDER BY 1, 2, 3, 4, 5, 6, 7, g
        """),  # noqa: S608 - constant SQL, values bound
        {"plant": plant_id, "size": size} | {c: [x[c] for x in cuts] for c in cols},
    )
    return [dict(r._mapping) for r in rows]


async def changes(session: AsyncSession, plant_id: uuid.UUID) -> list[dict[str, Any]]:
    """Every tool change and recorded plant change, oldest first; one loaded twice counts once."""
    rows = await session.execute(
        text("""
            SELECT DISTINCT line, station, equipment_id, 'tool' AS kind, tool_out AS before,
                   tool_in AS after, coalesce(ts_end, ts_start) AS at
            FROM equipment_events WHERE plant_id = :plant AND event_type = 'tool_change'
            UNION
            SELECT DISTINCT line, station, equipment_id, kind, before, after, started_at
            FROM plant_changes WHERE plant_id = :plant AND withdrawn_at IS NULL
            ORDER BY at
        """),
        {"plant": plant_id},
    )
    return [dict(r._mapping) for r in rows]


async def newest_value(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    rows = await session.execute(
        text("SELECT max(ts) FROM process_parameters WHERE plant_id = :plant"), {"plant": plant_id}
    )
    at: datetime | None = rows.scalar_one()
    return at


async def parts(
    session: AsyncSession,
    plant_id: uuid.UUID,
    series: dict[str, Any],
    start: datetime,
    end: datetime,
    low: float | None,
    high: float | None,
    *,
    limit: int,
    offset: int,
) -> tuple[int, int, list[dict[str, Any]]]:
    """(parts measured in [start, end], how many outside the limits, one page of them): those
    outside first, then the order they were made."""
    cte = _ONE_SERIES.format(where=f"{SAME} AND pp.ts BETWEEN :start AND :end")
    out = "coalesce(value < CAST(:low AS float8) OR value > CAST(:high AS float8), false)"
    bound = series | {"plant": plant_id, "start": start, "end": end, "low": low, "high": high}
    of = "part_no IS NOT DISTINCT FROM :part_no"
    total = await session.execute(
        text(f"""
            WITH {cte} SELECT count(DISTINCT serial_no),
                count(DISTINCT serial_no) FILTER (WHERE {out}) FROM v WHERE {of}
        """),  # noqa: S608 - constant SQL, values bound
        bound,
    )
    n, outside = total.one()
    rows = await session.execute(
        text(f"""
            WITH {cte}, one AS (
                SELECT DISTINCT ON (serial_no) serial_no, ts, value, {out} AS outside
                FROM v WHERE {of} ORDER BY serial_no, {out} DESC, ts DESC
            )
            SELECT * FROM one ORDER BY outside DESC, ts, serial_no LIMIT :limit OFFSET :offset
        """),  # noqa: S608 - constant SQL, values bound
        bound | {"limit": limit, "offset": offset},
    )
    return int(n), int(outside), [dict(r._mapping) for r in rows]


async def histogram(
    session: AsyncSession,
    plant_id: uuid.UUID,
    series: dict[str, Any],
    windows: list[tuple[datetime, datetime]],
    lo: float,
    step: float,
    low: float | None,
    high: float | None,
) -> tuple[list[tuple[int, int]], int, int]:
    """([(bin, parts)], parts, parts outside the limits) for values measured inside any window.
    Bin b holds values in [lo + b*step, lo + (b+1)*step)."""
    cte = _ONE_SERIES.format(
        where=f"""{SAME} AND EXISTS (
            SELECT 1 FROM unnest(CAST(:starts AS timestamptz[]), CAST(:ends AS timestamptz[]))
                AS w (s, e) WHERE pp.ts BETWEEN w.s AND w.e)"""  # noqa: S608 - constant SQL
    )
    bound = series | {
        "plant": plant_id, "starts": [w[0] for w in windows], "ends": [w[1] for w in windows],
        "lo": lo, "step": step, "low": low, "high": high,
    }  # fmt: skip
    of = "part_no IS NOT DISTINCT FROM :part_no"
    out = "coalesce(value < CAST(:low AS float8) OR value > CAST(:high AS float8), false)"
    rows = await session.execute(
        text(f"""
            WITH {cte}, b AS (
                SELECT floor((value - :lo) / :step)::int AS bin, {out} AS outside
                FROM v WHERE {of}
            )
            SELECT bin, count(*) AS n, count(*) FILTER (WHERE outside) AS o
            FROM b GROUP BY bin ORDER BY bin
        """),  # noqa: S608 - constant SQL, values bound
        bound,
    )
    found = [(int(r.bin), int(r.n), int(r.o)) for r in rows]
    return [(b, n) for b, n, _ in found], sum(n for _, n, _ in found), sum(o for *_, o in found)
