"""Read-only trace queries over the MES tables (genealogy, runs, ranges).

Callers pass a tenant transaction; RLS limits every query to the caller's tenant and plants, and
each query also filters on the plant it is about. Exposed only through mesdata.service.

A "serial" here is one part, or one lot (`unit_kind`): a lot counts as a whole, for all its pieces,
as soon as any of it ran in the suspect time (ADR-014 section 4).

The f-strings below only splice in this file's own constant SQL fragments (_BAD, _RUN_COLS,
_members, CURRENT); every value is a bind parameter. Hence the S608 suppressions.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata.vocabulary import CURRENT, LIMITED, limit_params

_BAD = "bad AS (SELECT DISTINCT unnest(CAST(:serials AS text[])) AS serial_no)"


async def serial_check(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> list[tuple[str, str, str | None, datetime, datetime, str]]:
    """(serial_no, line, part_no, completed ts, started ts, unit kind) for the serials and lots the
    plant produced."""
    rows = await session.execute(
        text(f"""
            WITH {_BAD}
            SELECT p.serial_no, p.line, p.part_no,
                   CASE p.unit_kind WHEN 'lot' THEN max(p.ts) ELSE min(p.ts) END,
                   min(coalesce(CASE p.unit_kind WHEN 'lot' THEN p.ts_start END, p.ts)),
                   p.unit_kind
            FROM production_events p JOIN bad USING (serial_no)
            WHERE p.plant_id = :plant AND p.event_type = 'completed' AND {CURRENT}
            GROUP BY p.serial_no, p.line, p.part_no, p.unit_kind
        """),  # noqa: S608
        {"plant": plant_id, "serials": serials},
    )
    return [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in rows]


async def any_lots(session: AsyncSession, plant_id: uuid.UUID, serials: list[str]) -> bool:
    row = await session.execute(
        text("""
            SELECT EXISTS (SELECT 1 FROM production_events
                           WHERE plant_id = :plant AND unit_kind = 'lot'
                             AND serial_no = ANY(:serials))
        """),
        {"plant": plant_id, "serials": serials},
    )
    return bool(row.scalar_one())


async def lot_pieces(session: AsyncSession, plant_id: uuid.UUID, lots: list[str]) -> dict[str, int]:
    rows = await session.execute(
        text(f"""
            SELECT p.serial_no, sum(p.qty) FROM production_events p
            WHERE p.plant_id = :plant AND p.unit_kind = 'lot' AND p.event_type = 'completed'
              AND p.serial_no = ANY(:lots) AND {CURRENT}
            GROUP BY 1
        """),  # noqa: S608
        {"plant": plant_id, "lots": lots},
    )
    return {r[0]: int(r[1]) for r in rows}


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


def _most(n: int) -> int:
    """How many of `n` affected parts a run must hold to be worth showing when none holds all:
    most of them, and at least two."""
    return max(2, -(-n * 6 // 10))


async def tool_runs(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[dict[str, Any]]:
    """For each machine: the parts between the same two tool changes as all the serials, or as
    most of them (`missing` lists the others).

    Runs are per machine; a station whose file names no machine is one machine. A machine with no
    recorded tool change is left out: with nothing to bound the stretch, it would be every part
    ever loaded. So is one where a tool change only names the station and the station has several
    machines: nobody can tell whose tool it was.

    A lot that was running when the tool changed belongs to both stretches. A lot with no start
    time is taken to have started when the lot before it on that machine ended."""
    n = len(set(serials))
    rows = await session.execute(
        text(f"""
            WITH {_BAD},
            changes AS (
                SELECT station, equipment_id, coalesce(ts_end, ts_start) AS at
                FROM equipment_events
                WHERE plant_id = :plant AND line = :line AND event_type = 'tool_change'
            ),
            raw AS (
                SELECT station COLLATE "default" AS station,
                       equipment_id COLLATE "default" AS equipment_id,
                       coalesce(equipment_id, station) COLLATE "default" AS mach,
                       serial_no COLLATE "default" AS serial_no, ts, ts_start,
                       tool_id COLLATE "default" AS tool_id, is_lot
                FROM (  -- repeats are found bytewise ("C"): the same rows, sorted much faster
                    SELECT DISTINCT p.ts, p.serial_no COLLATE "C" AS serial_no,
                           p.station COLLATE "C" AS station,
                           p.equipment_id COLLATE "C" AS equipment_id,
                           p.ts_start, p.tool_id COLLATE "C" AS tool_id,
                           p.unit_kind = 'lot' AS is_lot
                    FROM production_events p
                    WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'station_pass'
                      AND {CURRENT}
                ) d
            ),
            machines AS (SELECT DISTINCT station, equipment_id, mach FROM raw),
            vague AS (
                SELECT m.mach FROM machines m JOIN changes c USING (station)
                WHERE (c.equipment_id IS NULL AND m.equipment_id IS NOT NULL
                       AND (SELECT count(DISTINCT x.equipment_id) FROM machines x
                            WHERE x.station = m.station) > 1)
                   OR (m.equipment_id IS NULL AND (SELECT count(DISTINCT y.equipment_id)
                       FROM changes y WHERE y.station = m.station) > 1)
            ),
            told AS (
                SELECT DISTINCT m.mach, c.at FROM machines m JOIN changes c
                  ON CASE WHEN m.equipment_id IS NOT NULL AND c.equipment_id IS NOT NULL
                          THEN c.equipment_id = m.equipment_id ELSE c.station = m.station END
                WHERE m.mach NOT IN (SELECT mach FROM vague)
            ),
            timed AS (
                SELECT *, CASE WHEN is_lot THEN
                       coalesce(ts_start, lag(ts) OVER w, ts) END AS began
                FROM raw WHERE mach IN (SELECT mach FROM told)
                WINDOW w AS (PARTITION BY mach ORDER BY ts)
            ),
            ends AS MATERIALIZED (  -- or s1 is counted twice for every row
                SELECT t.*, (SELECT count(*) FROM told c WHERE c.mach = t.mach
                             AND (c.at < t.ts OR (c.at = t.ts AND NOT t.is_lot))) AS s1
                FROM timed t
            ),
            passes AS (
                SELECT e.*, CASE WHEN e.is_lot THEN
                       least(e.s1, (SELECT count(*) FROM told c
                                    WHERE c.mach = e.mach AND c.at <= e.began))
                       ELSE e.s1 END AS s0
                FROM ends e
            ),
            bp AS (SELECT DISTINCT mach, serial_no, s0, s1 FROM passes JOIN bad USING (serial_no)),
            held AS (
                SELECT s.mach, s.seg, count(DISTINCT b.serial_no) AS n
                FROM (SELECT DISTINCT mach, generate_series(s0, s1) AS seg FROM bp) s
                JOIN bp b ON b.mach = s.mach AND s.seg BETWEEN b.s0 AND b.s1
                GROUP BY 1, 2
            ),
            top AS (SELECT mach, max(n) AS n FROM held GROUP BY 1),
            hit AS (
                SELECT mach, n, min(seg) AS lo, max(seg) AS hi FROM held JOIN top USING (mach, n)
                GROUP BY mach, n
                HAVING n = :n OR (n >= :most AND count(*) = 1)
            )
            SELECT mach AS key, min(station) AS station,
                   CASE WHEN bool_or(is_lot) THEN (array_agg(tool_id ORDER BY ts DESC))[1]
                        ELSE mode() WITHIN GROUP (ORDER BY tool_id) END AS value,
                   ARRAY(SELECT b.serial_no FROM bad b WHERE NOT EXISTS (
                       SELECT 1 FROM bp WHERE bp.serial_no = b.serial_no AND bp.mach = hit.mach
                         AND bp.s1 >= hit.lo AND bp.s0 <= hit.hi) ORDER BY 1) AS missing,
                   {_RUN_COLS}
            FROM passes JOIN hit USING (mach)
            WHERE s1 >= lo AND s0 <= hi
            GROUP BY mach, hit.mach, lo, hi
        """),  # noqa: S608
        {"plant": plant_id, "line": line, "serials": serials, "n": n, "most": _most(n)},
    )
    return [dict(r._mapping) for r in rows]


async def lot_runs(
    session: AsyncSession, plant_id: uuid.UUID, line: str, serials: list[str]
) -> list[dict[str, Any]]:
    """For each material type: the unbroken run of one lot that holds every serial, or most of
    them (`missing` lists the others). Where the data names machines, several run side by side and
    their lots alternate, so there a run is every part made with the lot."""
    n = len(set(serials))
    rows = await session.execute(
        text(f"""
            WITH {_BAD},
            m AS (
                SELECT serial_no, material_type, lot_no, ts,
                       CASE WHEN lot_no IS DISTINCT FROM lag(lot_no) OVER w
                            THEN 1 ELSE 0 END AS brk,
                       EXISTS (SELECT 1 FROM production_events WHERE plant_id = :plant
                               AND line = :line AND equipment_id IS NOT NULL) AS side_by_side
                FROM material_consumption
                WHERE plant_id = :plant AND line = :line
                WINDOW w AS (PARTITION BY material_type ORDER BY ts, serial_no)
            ),
            r AS (
                SELECT *, CASE WHEN side_by_side
                       THEN dense_rank() OVER (PARTITION BY material_type ORDER BY lot_no)
                       ELSE sum(brk) OVER (PARTITION BY material_type ORDER BY ts, serial_no)
                       END AS run
                FROM m
            ),
            held AS (
                SELECT material_type, run, count(DISTINCT serial_no) AS n
                FROM r JOIN bad USING (serial_no) GROUP BY 1, 2
            ),
            hit AS (
                SELECT h.material_type, h.run FROM held h
                WHERE h.n = :n OR (h.n >= :most AND h.n > ALL (
                    SELECT o.n FROM held o
                    WHERE o.material_type = h.material_type AND o.run <> h.run))
            )
            SELECT material_type AS key, min(lot_no) AS value,
                   ARRAY(SELECT b.serial_no FROM bad b WHERE NOT EXISTS (
                       SELECT 1 FROM r x WHERE x.serial_no = b.serial_no AND x.run = hit.run
                         AND x.material_type = hit.material_type) ORDER BY 1) AS missing,
                   {_RUN_COLS}
            FROM r JOIN hit USING (material_type, run)
            GROUP BY material_type, run, hit.material_type, hit.run
        """),  # noqa: S608
        {"plant": plant_id, "line": line, "serials": serials, "n": n, "most": _most(n)},
    )
    return [dict(r._mapping) for r in rows]


async def tool_changes(
    session: AsyncSession, plant_id: uuid.UUID, line: str
) -> list[dict[str, Any]]:
    rows = await session.execute(
        text("""
            SELECT station, coalesce(ts_end, ts_start) AS at, tool_out, tool_in,
                   operator_id, source_row, equipment_id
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
    """The parts that finished the line between two times (a lot: that ran between them), as one
    run; None if there are none."""
    row = (
        await session.execute(
            text(f"""
                SELECT {_RUN_COLS} FROM (
                    SELECT p.serial_no,
                           CASE WHEN bool_or(p.unit_kind = 'lot') THEN max(p.ts) ELSE min(p.ts) END
                           AS ts
                    FROM production_events p
                    WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'completed'
                      AND p.ts >= :from_ts AND {CURRENT}
                      AND CASE WHEN p.unit_kind = 'lot' THEN coalesce(p.ts_start, p.ts)
                               ELSE p.ts END <= :to_ts
                    GROUP BY p.serial_no
                ) c
            """),  # noqa: S608
            {"plant": plant_id, "line": line, "from_ts": from_ts, "to_ts": to_ts},
        )
    ).one()
    return dict(row._mapping) if row.parts else None


def _members(kind: str) -> str:
    """SQL for the serials of one run (params :plant :line :key :value :from_ts :to_ts). Lots on
    one machine run one after the other, so the ends of a run's lots bound it as parts do."""
    if kind == "tool":
        return f"""
            SELECT DISTINCT p.serial_no FROM production_events p
            WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'station_pass'
              AND coalesce(p.equipment_id, p.station) = :key AND p.ts BETWEEN :from_ts AND :to_ts
              AND {CURRENT}
        """  # noqa: S608
    if kind == "manual":
        return f"""
            SELECT DISTINCT p.serial_no FROM production_events p
            WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'completed'
              AND p.ts BETWEEN :from_ts AND :to_ts AND {CURRENT}
        """  # noqa: S608
    return """
        SELECT DISTINCT serial_no FROM material_consumption
        WHERE plant_id = :plant AND line = :line AND material_type = :key AND lot_no = :value
          AND ts BETWEEN :from_ts AND :to_ts
    """


# After a `serials` CTE: how many pieces each lot among them holds, by place.
_LOTS = f"""
    lots AS (
        SELECT p.serial_no, p.location, sum(p.qty) AS pieces, min(p.ts) AS ts,
               min(coalesce(p.ts_start, p.ts)) AS began
        FROM production_events p JOIN serials USING (serial_no)
        WHERE p.plant_id = :plant AND p.unit_kind = 'lot' AND p.event_type = 'completed'
          AND {CURRENT}
        GROUP BY 1, 2
    )
"""  # noqa: S608
_PIECES = """
    (SELECT count(*) FROM serials) - (SELECT count(DISTINCT serial_no) FROM lots)
    + (SELECT coalesce(sum(pieces), 0) FROM lots)
"""


async def pieces(
    session: AsyncSession, plant_id: uuid.UUID, line: str, kind: str, key: str, value: str,
    from_ts: datetime, to_ts: datetime,
) -> tuple[int, datetime | None]:  # fmt: skip
    """Pieces in one run (one per part, all of them for a lot), and when its first lot began."""
    sql = f"""
        WITH serials AS ({_members(kind)}), {_LOTS}
        SELECT {_PIECES}, (SELECT min(began) FROM lots)
    """  # noqa: S608
    rows = await session.execute(
        text(sql),
        {"plant": plant_id, "line": line, "key": key, "value": value, "from_ts": from_ts,
         "to_ts": to_ts},
    )  # fmt: skip
    n, began = rows.one()
    return int(n), began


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
            WITH {rng}, {_LOTS},
            failed AS (  -- an inspection exported twice is still one
                SELECT DISTINCT q.serial_no, q.station, q.ts, coalesce(q.qty_failed, 1) AS n,
                       q.serial_no IN (SELECT serial_no FROM lots) AS is_lot
                FROM quality_results q JOIN serials USING (serial_no)
                WHERE q.plant_id = :plant AND q.result = 'fail'
                  AND (CAST(:codes AS text[]) IS NULL OR q.defect_code = ANY(:codes))
            )
            SELECT
              ({_PIECES}) AS parts,
              (SELECT count(DISTINCT serial_no) FILTER (WHERE NOT is_lot)
                      + coalesce(sum(n) FILTER (WHERE is_lot), 0) FROM failed) AS caught,
              (SELECT min(began) FROM lots) AS made_from
        """),  # noqa: S608
        params,
    )
    parts, caught, made_from = head.one()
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
            WITH {rng}, {_LOTS},
            latest AS (  -- a part is in one place: the last one any export gives
                SELECT DISTINCT ON (p.serial_no) p.serial_no, p.location
                FROM production_events p JOIN serials USING (serial_no)
                WHERE p.plant_id = :plant AND p.event_type = 'completed'
                  AND p.unit_kind = 'serial'
                ORDER BY p.serial_no, p.location IS NULL, p.ts DESC, p.id DESC
            ),
            placed AS (  -- a lot can be in several
                SELECT location, 1 AS n FROM latest
                UNION ALL SELECT location, pieces FROM lots
            )
            SELECT coalesce(location, 'unknown') AS location, sum(n) AS parts
            FROM placed
            GROUP BY 1
            ORDER BY parts DESC
        """),  # noqa: S608
        params,
    )
    units = await session.execute(
        text(f"""
            WITH {rng}, {_LOTS}
            SELECT serial_no, coalesce(location, 'unknown'), pieces FROM lots
            ORDER BY min(ts) OVER (PARTITION BY serial_no), serial_no, pieces DESC
        """),  # noqa: S608
        params,
    )
    return {
        "units": [{"number": r[0], "location": r[1], "pieces": int(r[2])} for r in units],
        "made_from": made_from,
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
    parts = f"""
        serials AS (
            SELECT DISTINCT p.serial_no FROM production_events p
            WHERE p.plant_id = :plant AND p.line = :line AND p.event_type = 'completed'
              AND p.ts BETWEEN :from_ts AND :to_ts AND {CURRENT}
        )
    """  # noqa: S608
    queries = {
        "parts": f"WITH {parts} SELECT serial_no FROM serials",  # noqa: S608
        "passes": f"""
            WITH {parts}
            SELECT p.serial_no, p.station, p.equipment_id, p.tool_id, p.operator_id, p.ts,
                   p.ts_start, p.source_row, p.import_job_id
            FROM production_events p JOIN serials USING (serial_no)
            WHERE p.plant_id = :plant AND p.event_type = 'station_pass' AND {CURRENT}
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
            SELECT station, equipment_id, event_type, ts_start, ts_end, tool_out, tool_in,
                   code, text, operator_id, source_row, import_job_id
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


# ---- Supplier quality (docs/plans/supplier-quality.md) ---------------------------------------
# Supplier codes are trimmed: plant files carry trailing spaces, and "SUP-N02 " is SUP-N02.

_SUPPLIER = "NULLIF(btrim(supplier_code), '')"


async def suppliers_in(
    session: AsyncSession, plant_id: uuid.UUID, serials: list[str]
) -> list[tuple[str, list[str], int]]:
    """(supplier, its lots, how many of these serials hold them) for the material in `serials`,
    the most serials first. Only a suggestion: a person decides which supplier caused it."""
    rows = await session.execute(
        text(f"""
            WITH {_BAD}
            SELECT {_SUPPLIER} AS sup, array_agg(DISTINCT btrim(m.lot_no) ORDER BY btrim(m.lot_no)),
                   count(DISTINCT m.serial_no)
            FROM material_consumption m JOIN bad USING (serial_no)
            WHERE m.plant_id = :plant AND {_SUPPLIER} IS NOT NULL
            GROUP BY 1 ORDER BY 3 DESC, 1
        """),  # noqa: S608
        {"plant": plant_id, "serials": serials},
    )
    return [(r[0], list(r[1]), int(r[2])) for r in rows]


async def supplier_use(
    session: AsyncSession, plant_id: uuid.UUID, since: datetime | None
) -> list[tuple[str, int, int]]:
    """(supplier, lots, pieces built with them) since `since` (None: all the data). A serial
    counts once however often it was loaded; a lot unit counts its pieces (the newest export)."""
    rows = await session.execute(
        text(f"""
            WITH used AS (
                SELECT DISTINCT {_SUPPLIER} AS sup, btrim(lot_no) AS lot, serial_no
                FROM material_consumption
                WHERE plant_id = :plant AND {_SUPPLIER} IS NOT NULL
                  AND (CAST(:since AS timestamptz) IS NULL OR ts >= :since)
            ),
            lots AS (
                SELECT p.serial_no, sum(p.qty) AS pieces FROM production_events p
                WHERE p.plant_id = :plant AND p.unit_kind = 'lot'
                  AND p.event_type = 'completed' AND {CURRENT}
                GROUP BY 1
            ),
            parts AS (SELECT DISTINCT sup, serial_no FROM used)
            SELECT u.sup, u.lots, p.pieces FROM
                (SELECT sup, count(DISTINCT lot) AS lots FROM used GROUP BY 1) u
                JOIN (SELECT parts.sup, sum(coalesce(lots.pieces, 1)) AS pieces
                      FROM parts LEFT JOIN lots USING (serial_no) GROUP BY 1) p USING (sup)
            ORDER BY 1
        """),  # noqa: S608
        {"plant": plant_id, "since": since},
    )
    return [(r[0], int(r[1]), int(r[2])) for r in rows]
