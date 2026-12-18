"""Read-only trace queries over the MES tables (genealogy, runs, ranges).

Callers pass a tenant transaction; RLS limits every query to the caller's tenant and plants, and
each query also filters on the plant it is about. Exposed only through mesdata.service.

The f-strings below only splice in this file's own constant SQL fragments (_BAD, _RUN_COLS,
_members); every value is a bind parameter. Hence the S608 suppressions.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata.vocabulary import LIMITED, limit_params

_BAD = "bad AS (SELECT DISTINCT unnest(CAST(:serials AS text[])) AS serial_no)"


async def serial_check(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> list[tuple[str, str, str | None, datetime]]:
    """(serial_no, line, part_no, completed ts) for the serials the plant produced."""
    rows = await session.execute(
        text(f"""
            WITH {_BAD}
            SELECT p.serial_no, p.line, p.part_no, min(p.ts)
            FROM production_events p JOIN bad USING (serial_no)
            WHERE p.plant_id = :plant AND p.event_type = 'completed'
            GROUP BY p.serial_no, p.line, p.part_no
        """),  # noqa: S608
        {"plant": plant_id, "serials": serials},
    )
    return [(r[0], r[1], r[2], r[3]) for r in rows]


async def rejects(
    session: AsyncSession,
    plant_id: uuid.UUID,
    defect_codes: list[str],
    import_job_id: uuid.UUID | None,
    limit: int,
) -> tuple[uuid.UUID | None, int, list[dict[str, Any]]]:
    """Failed inspections with `defect_codes` from one import (default: the plant's newest one
    with inspections): (import id, total, first `limit` rows oldest first)."""
    if import_job_id is None:
        import_job_id = await session.scalar(
            text("""
                SELECT import_job_id FROM quality_results WHERE plant_id = :plant
                ORDER BY ts DESC LIMIT 1
            """),
            {"plant": plant_id},
        )
        if import_job_id is None:
            return None, 0, []
    params = {"plant": plant_id, "job": import_job_id, "codes": defect_codes, "limit": limit}
    where = """
        FROM quality_results WHERE plant_id = :plant AND import_job_id = :job
        AND lower(result) = 'fail' AND defect_code = ANY(:codes)
    """
    total = await session.scalar(text(f"SELECT count(DISTINCT serial_no) {where}"), params)  # noqa: S608
    rows = await session.execute(
        text(f"""
            SELECT DISTINCT ON (serial_no) serial_no, line, station, ts, raw_value {where}
            ORDER BY serial_no, ts
        """),  # noqa: S608
        params,
    )
    found = sorted((dict(r._mapping) for r in rows), key=lambda r: (r["ts"], r["serial_no"]))
    return import_job_id, int(total or 0), found[:limit]


# One row per run: key, value, parts, from_ts, to_ts, first serial, last serial.
_RUN_COLS = """
    count(*) AS parts, min(ts) AS from_ts, max(ts) AS to_ts,
    (array_agg(serial_no ORDER BY ts, serial_no))[1] AS first_serial,
    (array_agg(serial_no ORDER BY ts DESC, serial_no DESC))[1] AS last_serial
"""


async def tool_runs(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[dict[str, Any]]:
    """For each station that every serial passed: the parts between the same two tool changes
    as all of them, if they share one such stretch. A station with no recorded tool change is left
    out: with nothing to bound the stretch, it would be every part ever loaded for the line."""
    rows = await session.execute(
        text(f"""
            WITH {_BAD},
            changes AS (
                SELECT station, coalesce(ts_end, ts_start) AS at
                FROM equipment_events
                WHERE plant_id = :plant AND line = :line AND event_type = 'tool_change'
            ),
            passes AS (
                SELECT p.station, p.serial_no, p.ts, p.tool_id,
                       (SELECT count(*) FROM changes c
                        WHERE c.station = p.station AND c.at <= p.ts) AS seg
                FROM production_events p
                WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'station_pass'
                  AND p.station IN (SELECT station FROM changes)
            ),
            hit AS (
                SELECT station, min(seg) AS seg
                FROM passes JOIN bad USING (serial_no)
                GROUP BY station
                HAVING count(DISTINCT seg) = 1 AND count(DISTINCT serial_no) = :n
            )
            SELECT station AS key, mode() WITHIN GROUP (ORDER BY tool_id) AS value, {_RUN_COLS}
            FROM passes JOIN hit USING (station, seg)
            GROUP BY station, seg
        """),  # noqa: S608
        {"plant": plant_id, "line": line, "serials": serials, "n": len(set(serials))},
    )
    return [dict(r._mapping) for r in rows]


async def lot_runs(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[dict[str, Any]]:
    """For each material type: the unbroken run of one lot that holds every serial, if any."""
    rows = await session.execute(
        text(f"""
            WITH {_BAD},
            m AS (
                SELECT serial_no, material_type, lot_no, ts,
                       CASE WHEN lot_no IS DISTINCT FROM lag(lot_no) OVER w THEN 1 ELSE 0 END AS brk
                FROM material_consumption
                WHERE plant_id = :plant AND line = :line
                WINDOW w AS (PARTITION BY material_type ORDER BY ts, serial_no)
            ),
            r AS (
                SELECT *, sum(brk) OVER (PARTITION BY material_type ORDER BY ts, serial_no) AS run
                FROM m
            ),
            hit AS (
                SELECT material_type, min(run) AS run
                FROM r JOIN bad USING (serial_no)
                GROUP BY material_type
                HAVING count(DISTINCT run) = 1 AND count(DISTINCT serial_no) = :n
            )
            SELECT material_type AS key, min(lot_no) AS value, {_RUN_COLS}
            FROM r JOIN hit USING (material_type, run)
            GROUP BY material_type, run
        """),  # noqa: S608
        {"plant": plant_id, "line": line, "serials": serials, "n": len(set(serials))},
    )
    return [dict(r._mapping) for r in rows]


async def tool_changes(
    session: AsyncSession, plant_id: uuid.UUID, line: str
) -> list[dict[str, Any]]:
    rows = await session.execute(
        text("""
            SELECT station, coalesce(ts_end, ts_start) AS at, tool_out, tool_in,
                   operator_id, source_row
            FROM equipment_events
            WHERE plant_id = :plant AND line = :line AND event_type = 'tool_change'
            ORDER BY at
        """),
        {"plant": plant_id, "line": line},
    )
    return [dict(r._mapping) for r in rows]


async def completed_run(
    session: AsyncSession, plant_id: uuid.UUID, line: str, from_ts: datetime, to_ts: datetime
) -> dict[str, Any] | None:
    """The parts that finished the line between two times, as one run; None if there are none."""
    row = (
        await session.execute(
            text(f"""
                SELECT {_RUN_COLS} FROM (
                    SELECT serial_no, min(ts) AS ts FROM production_events
                    WHERE plant_id = :plant AND line = :line AND event_type = 'completed'
                      AND ts BETWEEN :from_ts AND :to_ts
                    GROUP BY serial_no
                ) c
            """),  # noqa: S608
            {"plant": plant_id, "line": line, "from_ts": from_ts, "to_ts": to_ts},
        )
    ).one()
    return dict(row._mapping) if row.parts else None


def _members(kind: str) -> str:
    """SQL for the serials of one run (params :plant :line :key :value :from_ts :to_ts)."""
    if kind == "tool":
        return """
            SELECT DISTINCT serial_no FROM production_events
            WHERE plant_id = :plant AND line = :line AND event_type = 'station_pass'
              AND station = :key AND ts BETWEEN :from_ts AND :to_ts
        """
    if kind == "manual":
        return """
            SELECT DISTINCT serial_no FROM production_events
            WHERE plant_id = :plant AND line = :line AND event_type = 'completed'
              AND ts BETWEEN :from_ts AND :to_ts
        """
    return """
        SELECT DISTINCT serial_no FROM material_consumption
        WHERE plant_id = :plant AND line = :line AND material_type = :key AND lot_no = :value
          AND ts BETWEEN :from_ts AND :to_ts
    """


async def range_profile(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    *,
    kind: str,
    key: str,
    value: str,
    from_ts: datetime,
    to_ts: datetime,
    defect_codes: list[str] | None,
    limits: list[dict[str, Any]],
) -> dict[str, Any]:
    """Counts for one range: parts, out-of-limit parts by check, in-house rejects of the
    defect, and where the parts are now."""
    params = {
        "plant": plant_id,
        "line": line,
        "key": key,
        "value": value,
        "from_ts": from_ts,
        "to_ts": to_ts,
        "codes": defect_codes,
    }
    rng = f"serials AS ({_members(kind)})"
    head = await session.execute(
        text(f"""
            WITH {rng}
            SELECT
              (SELECT count(*) FROM serials) AS parts,
              (SELECT count(DISTINCT q.serial_no)
               FROM quality_results q JOIN serials USING (serial_no)
               WHERE q.plant_id = :plant AND q.result = 'fail'
                 AND (CAST(:codes AS text[]) IS NULL OR q.defect_code = ANY(:codes))) AS caught
        """),  # noqa: S608
        params,
    )
    parts, caught = head.one()
    out_of_limit, limits_set, broken = 0, False, []
    if limits:
        # One row per broken limit, and one with no station for the totals.
        rows = await session.execute(
            text(f"""
                WITH {rng}, {LIMITED},
                judged AS (
                    SELECT *, CASE WHEN value > usl THEN 'above'
                                   WHEN value < lsl THEN 'below' END AS side
                    FROM measured WHERE lsl IS NOT NULL OR usl IS NOT NULL
                )
                SELECT NULL AS station, NULL AS parameter, NULL AS unit, NULL AS side,
                       count(*)::float8 AS lim,
                       count(DISTINCT serial_no) FILTER (WHERE side IS NOT NULL) AS parts
                FROM judged
                UNION ALL
                SELECT station, parameter, unit, side,
                       CASE WHEN side = 'above' THEN usl ELSE lsl END, count(DISTINCT serial_no)
                FROM judged WHERE side IS NOT NULL
                GROUP BY 1, 2, 3, 4, 5
                ORDER BY parts DESC
            """),  # noqa: S608
            params | limit_params(limits),
        )
        for r in rows:
            if r.station is None:
                limits_set, out_of_limit = r.lim > 0, int(r.parts)
            else:
                broken.append(dict(r._mapping))
    places = await session.execute(
        text(f"""
            WITH {rng},
            latest AS (  -- a part is in one place: the last one any export gives
                SELECT DISTINCT ON (p.serial_no) p.serial_no, p.location
                FROM production_events p JOIN serials USING (serial_no)
                WHERE p.plant_id = :plant AND p.event_type = 'completed'
                ORDER BY p.serial_no, p.location IS NULL, p.ts DESC, p.id DESC
            )
            SELECT coalesce(location, 'unknown') AS location, count(*) AS parts
            FROM latest
            GROUP BY 1
            ORDER BY parts DESC
        """),  # noqa: S608
        params,
    )
    return {
        "parts": int(parts),
        "out_of_limit": out_of_limit,
        "caught_in_house": int(caught),
        "limits_set": limits_set,
        "limits": broken,
        "locations": {r[0]: int(r[1]) for r in places},
    }


async def window(
    session: AsyncSession,
    plant_id: uuid.UUID,
    line: str,
    from_ts: datetime,
    to_ts: datetime,
    limits: list[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Every fact about the parts completed on `line` between from_ts and to_ts, for the
    good-vs-bad comparison: station passes, parameters, lots, inspections, tool changes.
    Each row keeps its source_row and import_job_id so a finding can cite it."""
    params = {"plant": plant_id, "line": line, "from_ts": from_ts, "to_ts": to_ts}
    parts = """
        serials AS (
            SELECT DISTINCT serial_no FROM production_events
            WHERE plant_id = :plant AND line = :line AND event_type = 'completed'
              AND ts BETWEEN :from_ts AND :to_ts
        )
    """
    queries = {
        "parts": f"WITH {parts} SELECT serial_no FROM serials",  # noqa: S608
        "passes": f"""
            WITH {parts}
            SELECT p.serial_no, p.station, p.tool_id, p.operator_id, p.ts
            FROM production_events p JOIN serials USING (serial_no)
            WHERE p.plant_id = :plant AND p.event_type = 'station_pass'
        """,  # noqa: S608
        "params": f"""
            WITH {parts}, {LIMITED}
            SELECT * FROM measured
        """,  # noqa: S608
        "lots": f"""
            WITH {parts}
            SELECT m.serial_no, m.material_type, m.lot_no, m.ts, m.source_row, m.import_job_id
            FROM material_consumption m JOIN serials USING (serial_no)
            WHERE m.plant_id = :plant
        """,  # noqa: S608
        "checks": f"""
            WITH {parts}
            SELECT q.serial_no, q.station, q.check_code, q.result, q.defect_code,
                   q.inspector_id, q.ts, q.source_row, q.import_job_id
            FROM quality_results q JOIN serials USING (serial_no)
            WHERE q.plant_id = :plant
        """,  # noqa: S608
        "events": """
            SELECT station, event_type, ts_start, ts_end, tool_out, tool_in, code, text,
                   operator_id, source_row, import_job_id
            FROM equipment_events
            WHERE plant_id = :plant AND line = :line
              AND ts_start BETWEEN CAST(:from_ts AS timestamptz) - interval '7 days' AND :to_ts
            ORDER BY ts_start
        """,
    }
    out: dict[str, list[dict[str, Any]]] = {}
    for name, sql in queries.items():
        extra = limit_params(limits) if name == "params" else {}
        rows = await session.execute(text(sql), params | extra)  # constant SQL, values bound
        out[name] = [dict(r._mapping) for r in rows]
    return out
