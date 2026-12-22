"""SQL for rejected and checked parts, for the defect Pareto. Tenant-scoped, like series.py.

One result per part, station, check and time: a file loaded twice counts once, and when two loads
disagree the newest one wins. A part counts once per defect, where it was first rejected for it.
Rows without a serial (batch checks) count their quantities. Weeks are ISO weeks in the plant's
time zone. Plan: docs/plans/defect-pareto.md.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

_KEYS = (
    'coalesce(q.serial_no, \'\') COLLATE "C", q.station COLLATE "C", q.check_code COLLATE "C", q.ts'
)

_BASE = f"""
    part AS (
        SELECT serial_no, max(part_no) AS part_no FROM production_events
        WHERE plant_id = :plant AND part_no IS NOT NULL GROUP BY 1
    ),
    one AS (
        SELECT DISTINCT ON ({_KEYS})
               q.line, q.station, q.serial_no, q.ts, lower(q.result) = 'fail' AS failed,
               q.defect_code, q.qty_checked, q.qty_failed, q.remarks
        FROM quality_results q
        WHERE q.plant_id = :plant AND (CAST(:since AS timestamptz) IS NULL OR q.ts >= :since)
        ORDER BY {_KEYS}, q.id DESC
    ),
    r AS (
        SELECT one.*, part.part_no,
               to_char(one.ts AT TIME ZONE :tz, 'IYYY-"W"IW') AS week
        FROM one LEFT JOIN part USING (serial_no)
    ),
    first_fail AS (  -- each part once per defect, where it was first rejected for it
        SELECT DISTINCT ON (serial_no COLLATE "C", defect_code COLLATE "C") *
        FROM r WHERE failed AND serial_no IS NOT NULL
        ORDER BY serial_no COLLATE "C", defect_code COLLATE "C", ts
    )
"""  # noqa: S608 - constant SQL


# Postgres guesses 100 times too many rows for the join to `part` and compiles the query (JIT),
# which took longer than running it. Off for this transaction only.
_NO_JIT = text("SELECT set_config('jit', 'off', true)")


async def newest(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    """When the plant's newest inspection result was taken; None without any."""
    found: datetime | None = await session.scalar(
        text("SELECT max(ts) FROM quality_results WHERE plant_id = :plant"), {"plant": plant_id}
    )
    return found


async def counts(
    session: AsyncSession, plant_id: uuid.UUID, tz: str, since: datetime | None
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """(rejected, checked). Rejected: parts per week, line, station, part number and defect code.
    Checked: parts per week, for the whole plant and for each line, station and part number alone
    (`dim` names which; a part checked at two stations is one part for the plant)."""
    params = {"plant": plant_id, "tz": tz, "since": since}
    await session.execute(_NO_JIT)
    # One statement, so the one-result-per-check read (most of the time) runs once for both.
    rows = await session.execute(
        text(f"""
            WITH {_BASE},
            per AS (
                SELECT week, line, station, part_no, serial_no, NULL::bigint AS qty FROM r
                WHERE serial_no IS NOT NULL
                UNION ALL
                SELECT week, line, station, part_no, NULL, coalesce(qty_checked, 1) FROM r
                WHERE serial_no IS NULL
            )
            SELECT NULL AS dim, NULL AS value, week, line, station, part_no, defect_code,
                   count(*) AS parts
            FROM first_fail GROUP BY week, line, station, part_no, defect_code
            UNION ALL
            SELECT NULL, NULL, week, line, station, part_no, defect_code,
                   sum(coalesce(qty_failed, 1))
            FROM r WHERE failed AND serial_no IS NULL
            GROUP BY week, line, station, part_no, defect_code
            UNION ALL
            SELECT CASE WHEN GROUPING(line) = 0 THEN 'line'
                        WHEN GROUPING(station) = 0 THEN 'station'
                        WHEN GROUPING(part_no) = 0 THEN 'part_no' ELSE 'plant' END,
                   coalesce(line, station, part_no), week, NULL, NULL, NULL, NULL,
                   count(DISTINCT serial_no) + coalesce(sum(qty), 0)
            FROM per
            GROUP BY GROUPING SETS ((week), (week, line), (week, station), (week, part_no))
        """),  # noqa: S608 - constant SQL
        params,
    )
    found = [dict(x._mapping) for x in rows]
    places = ("week", "line", "station", "part_no", "defect_code", "parts")
    return (
        [{k: x[k] for k in places} for x in found if x["dim"] is None],
        [{k: x[k] for k in ("week", "dim", "value", "parts")} for x in found if x["dim"]],
    )


async def rejected_parts(
    session: AsyncSession,
    plant_id: uuid.UUID,
    tz: str,
    since: datetime | None,
    codes: list[str] | None,
    where: tuple[str, str] | None,
    limit: int,
) -> tuple[int, list[dict[str, Any]]]:
    """The parts first rejected for one defect (any of `codes`; None: no defect code), oldest
    first: (how many, the first `limit`)."""
    dim, value = where or ("plant", None)
    col = {"line": "line", "station": "station", "part_no": "part_no"}.get(dim)
    params = {
        "plant": plant_id, "tz": tz, "since": since, "codes": codes, "value": value,
        "limit": limit,
    }  # fmt: skip
    filt = f"AND {col} = :value" if col else ""
    code = "defect_code IS NULL" if codes is None else "upper(defect_code) = ANY(:codes)"
    await session.execute(_NO_JIT)
    rows = await session.execute(
        text(f"""
            WITH {_BASE}
            SELECT serial_no, ts, line, station, part_no, remarks, count(*) OVER () AS total
            FROM first_fail
            WHERE {code} {filt} ORDER BY ts, serial_no LIMIT :limit
        """),  # noqa: S608 - constant SQL
        params,
    )
    found = [dict(x._mapping) for x in rows]
    total = int(found[0]["total"]) if found else 0
    return total, [{k: v for k, v in x.items() if k != "total"} for x in found]
