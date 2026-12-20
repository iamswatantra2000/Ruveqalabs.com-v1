"""Read-only searches behind Traceability Q&A (ADR-016): one tested search per question.

Same rules as trace.py: callers pass a tenant transaction, every query names its plant, and the
f-strings only splice in constant SQL from this package. Exposed through mesdata.service.
"""

import uuid
from datetime import datetime
from typing import Any

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.mesdata.vocabulary import CURRENT, LIMITED, limit_params

_IN_TIME = """(CAST(:start AS timestamptz) IS NULL OR {ts} >= CAST(:start AS timestamptz))
          AND (CAST(:end AS timestamptz) IS NULL OR {began} < CAST(:end AS timestamptz))"""
_AT = _IN_TIME.format(ts="ts", began="ts")

# `used`: the parts and lots a question is about, one row each. Any loaded file that puts a part
# here counts, as in the 8D: one part too many is safer than one too few.
_USED = {
    "lot": """
    used AS MATERIALIZED (
        SELECT serial_no, min(ts) AS used_at, NULL::text AS stations, false AS shared,
               NULL::uuid AS proof_job, NULL::int[] AS proof_rows
        FROM material_consumption
        WHERE plant_id = :plant AND upper(btrim(lot_no)) = :value
        GROUP BY serial_no
    )""",
    "note": """
    used AS MATERIALIZED (
        SELECT serial_no, min(ts) AS used_at, NULL::text AS stations, false AS shared,
               NULL::uuid AS proof_job, NULL::int[] AS proof_rows
        FROM production_events
        WHERE plant_id = :plant AND event_type = 'dispatched' AND upper(btrim(ref)) = :value
        GROUP BY serial_no
    )""",
    # A lot still running when the tool was changed holds pieces from both tools, so it counts
    # whole for both (ADR-014), whichever tool its own row names. As in trace.tool_runs: a lot with
    # no start is taken to have started when the one before it on that machine ended, and a change
    # that names only a station with several machines is left out, as nobody can tell whose it was.
    "tool": f"""
    part_pass AS (
        SELECT DISTINCT ON (serial_no, station, ts) serial_no, station, ts, import_job_id,
               ARRAY[source_row] AS rows, false AS shared
        FROM production_events
        WHERE plant_id = :plant AND event_type = 'station_pass' AND unit_kind = 'serial'
          AND upper(btrim(tool_id)) = :value AND {_AT}
        ORDER BY serial_no, station, ts, id DESC
    ),
    changes AS (
        SELECT DISTINCT station, equipment_id, coalesce(ts_end, ts_start) AS at,
               upper(btrim(tool_out)) AS tool_out, upper(btrim(tool_in)) AS tool_in
        FROM equipment_events WHERE plant_id = :plant AND event_type = 'tool_change'
    ),
    lot_pass AS (
        SELECT p.serial_no, p.station, p.equipment_id, p.ts, p.ts_start, p.import_job_id,
               array_agg(DISTINCT upper(btrim(p.tool_id))) AS tools,
               array_agg(DISTINCT p.source_row) AS rows
        FROM production_events p
        WHERE p.plant_id = :plant AND p.event_type = 'station_pass' AND p.unit_kind = 'lot'
          AND {CURRENT}
        GROUP BY 1, 2, 3, 4, 5, 6
    ),
    machines AS (SELECT DISTINCT station, equipment_id FROM lot_pass),
    lot_ran AS (
        SELECT *, coalesce(ts_start, lag(ts) OVER (
                   PARTITION BY coalesce(equipment_id, station) ORDER BY ts, serial_no
               ), ts) AS began
        FROM lot_pass
    ),
    lot_on AS (
        SELECT r.*, c.other, coalesce(c.other, false) AS shared FROM lot_ran r
        LEFT JOIN LATERAL (
            SELECT bool_or(c.tool_in IS DISTINCT FROM c.tool_out) AS other,
                   bool_or(c.tool_in = :value OR c.tool_out = :value) AS ours
            FROM changes c
            WHERE c.at > r.began AND c.at < r.ts
              AND CASE WHEN c.equipment_id IS NOT NULL AND r.equipment_id IS NOT NULL
                       THEN c.equipment_id = r.equipment_id
                       ELSE c.station = r.station
                        AND (r.equipment_id IS NULL OR (SELECT count(*) FROM machines m
                             WHERE m.station = r.station AND m.equipment_id IS NOT NULL) < 2)
                        AND (c.equipment_id IS NULL OR (SELECT count(DISTINCT x.equipment_id)
                             FROM changes x WHERE x.station = c.station) < 2)
                  END
        ) c ON true
        WHERE (:value = ANY(r.tools) OR c.ours) AND {_IN_TIME.format(ts="r.ts", began="r.began")}
    ),
    ran AS (
        SELECT serial_no, station, ts, import_job_id, rows, shared FROM part_pass
        UNION ALL SELECT serial_no, station, ts, import_job_id, rows, shared FROM lot_on
    ),
    used AS MATERIALIZED (
        SELECT DISTINCT ON (serial_no) serial_no, ts AS used_at,
               (SELECT string_agg(DISTINCT r.station, ', ') FROM ran r
                WHERE r.serial_no = ran.serial_no) AS stations,
               shared, import_job_id AS proof_job, rows AS proof_rows
        FROM ran ORDER BY serial_no, shared DESC, ts
    )""",  # noqa: S608
}

# Where each of them is now. A part is in one place: the last one any export gives (the same rule
# as trace.range_profile). A lot can be in several. A part with no finished record still counts,
# with no place. The dispatch note comes from the row that gives the place, so an older export
# can't add its own.
_MADE = f"""
    part AS (
        SELECT DISTINCT ON (p.serial_no) p.serial_no, p.unit_kind, p.part_no, p.location,
               1 AS pieces, p.ts, p.source_row, p.import_job_id
        FROM production_events p JOIN used USING (serial_no)
        WHERE p.plant_id = :plant AND p.event_type = 'completed' AND p.unit_kind = 'serial'
        ORDER BY p.serial_no, p.location IS NULL, p.ts DESC, p.id DESC
    ),
    lot AS (
        SELECT p.serial_no, p.unit_kind, p.part_no, p.location, p.qty AS pieces, p.ts,
               p.source_row, p.import_job_id
        FROM production_events p JOIN used USING (serial_no)
        WHERE p.plant_id = :plant AND p.event_type = 'completed' AND p.unit_kind = 'lot'
          AND {CURRENT}
    ),
    made AS MATERIALIZED (
        SELECT u.*, coalesce(m.unit_kind, 'serial') AS unit_kind, m.part_no, m.location,
               coalesce(m.pieces, 1) AS pieces, m.ts, m.source_row, m.import_job_id, d.ref AS note,
               d.ts AS note_at
        FROM used u
        LEFT JOIN (SELECT * FROM part UNION ALL SELECT * FROM lot) m USING (serial_no)
        LEFT JOIN LATERAL (
            SELECT max(e.ref) AS ref, max(e.ts) AS ts FROM production_events e
            WHERE e.plant_id = :plant AND e.serial_no = m.serial_no
              AND e.event_type = 'dispatched' AND e.import_job_id = m.import_job_id
              AND e.source_row = m.source_row
        ) d ON true
    )
"""  # noqa: S608

_MADE_COLS = """serial_no, used_at, stations, proof_job, proof_rows, unit_kind, part_no, location,
    pieces, ts, source_row, import_job_id, note, note_at"""


def _asked(kind: str) -> str:
    """CTEs up to `found`: the parts and lots asked about, one row per place."""
    # A newer export can move a part to another note.
    keep = "upper(btrim(note)) = :value" if kind == "note" else "true"
    return f"""{_USED[kind]}, {_MADE},
    found AS MATERIALIZED (SELECT * FROM made WHERE {keep})"""  # noqa: S608


async def units_found(
    session: AsyncSession, plant_id: uuid.UUID, kind: str, params: dict[str, Any]
) -> dict[str, Any] | None:
    """Totals for the parts and lots asked about, or None if there are none."""
    rows = await session.execute(
        text(f"""
            WITH {_asked(kind)}
            SELECT grouping(location) AS total, location, sum(pieces)::int AS pieces,
                   count(DISTINCT serial_no)::int AS units, count(DISTINCT note)::int AS notes,
                   bool_or(unit_kind = 'lot') AS has_lots,
                   array_agg(DISTINCT note_at ORDER BY note_at)
                       FILTER (WHERE note_at IS NOT NULL) AS note_at,
                   coalesce(array_agg(DISTINCT serial_no ORDER BY serial_no)
                            FILTER (WHERE shared), '{{}}') AS shared
            FROM found GROUP BY GROUPING SETS ((), (location))
            ORDER BY total DESC, pieces DESC, location
        """),  # noqa: S608
        params | {"plant": plant_id},
    )
    head, *places = [dict(r._mapping) for r in rows]
    if not head["units"]:
        return None
    keep = ("units", "pieces", "has_lots", "note_at", "shared")
    return {k: head[k] for k in keep} | {
        "places": [{k: p[k] for k in ("location", "pieces", "units", "notes")} for p in places]
    }


async def unit_records(
    session: AsyncSession,
    plant_id: uuid.UUID,
    kind: str,
    params: dict[str, Any],
    limit: int,
    offset: int,
    place: str | None,
) -> list[dict[str, Any]]:
    """Those parts or lots, in the order they were used. One row per place; `place` keeps one."""
    rows = await session.execute(
        text(f"""
            WITH {_asked(kind)},
            page AS (
                SELECT DISTINCT used_at, serial_no FROM found
                WHERE CAST(:place AS text) IS NULL OR location = :place
                ORDER BY used_at, serial_no LIMIT :limit OFFSET :offset
            )
            SELECT {_MADE_COLS} FROM found JOIN page USING (serial_no, used_at)
            WHERE CAST(:place AS text) IS NULL OR location = :place
            ORDER BY used_at, serial_no, pieces DESC, source_row
        """),  # noqa: S608
        params | {"plant": plant_id, "limit": limit, "offset": offset, "place": place},
    )
    return [dict(r._mapping) for r in rows]


_WRITTEN = {
    "lot": "SELECT lot_no AS v FROM material_consumption WHERE plant_id = :plant",
    "unit": """
        SELECT serial_no AS v FROM production_events
        WHERE plant_id = :plant AND serial_no = :value
        UNION ALL SELECT serial_no FROM material_consumption
        WHERE plant_id = :plant AND serial_no = :value
        UNION ALL SELECT serial_no FROM quality_results
        WHERE plant_id = :plant AND serial_no = :value
        UNION ALL SELECT serial_no FROM process_parameters
        WHERE plant_id = :plant AND serial_no = :value""",
    "tool": """
        SELECT tool_id AS v FROM production_events
        WHERE plant_id = :plant AND event_type = 'station_pass'
        UNION ALL SELECT tool_in FROM equipment_events WHERE plant_id = :plant
        UNION ALL SELECT tool_out FROM equipment_events WHERE plant_id = :plant""",
    "station": """
        SELECT station AS v FROM production_events
        WHERE plant_id = :plant AND event_type = 'station_pass'
        UNION ALL SELECT equipment_id FROM production_events WHERE plant_id = :plant
        UNION ALL SELECT station FROM equipment_events WHERE plant_id = :plant
        UNION ALL SELECT equipment_id FROM equipment_events WHERE plant_id = :plant""",
    "note": """
        SELECT ref AS v FROM production_events
        WHERE plant_id = :plant AND event_type = 'dispatched'""",
}


async def as_written(
    session: AsyncSession, plant_id: uuid.UUID, kind: str, value: str
) -> str | None:
    """The plant's own spelling of a number (`value` trimmed, upper case), or None."""
    row = await session.execute(
        text(f"SELECT min(btrim(v)) FROM ({_WRITTEN[kind]}) x WHERE upper(btrim(v)) = :value"),  # noqa: S608
        {"plant": plant_id, "value": value},
    )
    found = row.scalar_one()
    return str(found) if found is not None else None


async def same_letters(
    session: AsyncSession, plant_id: uuid.UUID, kind: str, value: str
) -> str | None:
    """The one number with the same letters and digits as `value`, or None if none or several."""
    row = await session.execute(
        text(f"""
            SELECT min(v), count(*) FROM (SELECT DISTINCT btrim(v) AS v FROM ({_WRITTEN[kind]}) x) y
            WHERE regexp_replace(upper(v), '[^[:alnum:]]', '', 'g')
                  = regexp_replace(upper(:value), '[^[:alnum:]]', '', 'g')"""),  # noqa: S608
        {"plant": plant_id, "value": value},
    )
    found, many = row.one()
    return str(found) if many == 1 else None


async def same_ending(
    session: AsyncSession, plant_id: uuid.UUID, kind: str, digits: str
) -> str | None:
    """The one number whose last block is these digits: "47815" for BRK220-L3-0047815. None if
    none or several."""
    written = (
        "SELECT serial_no AS v FROM production_events WHERE plant_id = :plant"
        if kind == "unit"
        else _WRITTEN[kind]
    )
    row = await session.execute(
        text(f"""
            SELECT min(v), count(*) FROM (SELECT DISTINCT btrim(v) AS v FROM ({written}) x) y
            WHERE ltrim(substring(v FROM '[0-9]+$'), '0') = ltrim(:digits, '0')
              AND v ~ '(^|[^[:alnum:]])[0-9]+$'"""),  # noqa: S608
        {"plant": plant_id, "digits": digits},
    )
    found, many = row.one()
    return str(found) if many == 1 else None


async def containing(
    session: AsyncSession, plant_id: uuid.UUID, typed: str, limit: int
) -> list[tuple[str, str]]:
    """(kind, number) of the plant's numbers that hold these letters and digits. There can be
    thousands of parts, so the other kinds come first. Two of each kind at most: an ending match
    first, then the newest number."""
    kinds = ("lot", "note", "tool", "station", "unit")
    units = "SELECT serial_no AS v FROM production_events WHERE plant_id = :plant"
    union = " UNION ALL ".join(
        f"SELECT {i} AS kind, v FROM ({units if k == 'unit' else _WRITTEN[k]}) k{i}"  # noqa: S608
        for i, k in enumerate(kinds)
    )
    rows = await session.execute(
        text(f"""
            SELECT kind, v FROM (
                SELECT kind, v, row_number() OVER (
                    PARTITION BY kind ORDER BY right(bare, length(:typed)) <> :typed, v DESC
                ) AS n
                FROM (
                    SELECT DISTINCT kind, btrim(v) AS v,
                           translate(upper(v), '-_/. ', '') AS bare FROM ({union}) x
                ) y WHERE bare LIKE '%' || :typed || '%'
            ) found
            WHERE n <= 2 ORDER BY kind, n LIMIT :limit
        """),  # noqa: S608
        {"plant": plant_id, "typed": typed, "limit": limit},
    )
    return [(kinds[r.kind], r.v) for r in rows]


async def places_of(session: AsyncSession, plant_id: uuid.UUID, tool: str) -> list[str]:
    """The stations or machines where a tool went in or came out."""
    rows = await session.execute(
        text("""
            SELECT DISTINCT btrim(coalesce(equipment_id, station)) FROM equipment_events
            WHERE plant_id = :plant AND event_type = 'tool_change'
              AND coalesce(equipment_id, station) IS NOT NULL
              AND :tool IN (upper(btrim(tool_in)), upper(btrim(tool_out)))"""),
        {"plant": plant_id, "tool": tool.strip().upper()},
    )
    return [str(v) for v in rows.scalars()]


async def examples(session: AsyncSession, plant_id: uuid.UUID) -> dict[str, Any]:
    """The newest of each thing a person can ask about. None: the plant has no such records."""
    row = await session.execute(
        text("""
            SELECT m.lot_no AS lot, u.serial_no AS unit,
                   coalesce(u.unit_kind = 'lot', false) AS unit_is_lot, t.tool_id AS tool,
                   coalesce(c.equipment_id, c.station) AS station,
                   c.equipment_id IS NOT NULL AS station_is_machine, f.ts AS failed_at,
                   EXISTS (SELECT 1 FROM quality_results WHERE plant_id = :plant) AS checked,
                   d.ref AS note
            FROM (SELECT 1) one
            LEFT JOIN (SELECT lot_no FROM material_consumption WHERE plant_id = :plant
                       ORDER BY ts DESC, id DESC LIMIT 1) m ON true
            LEFT JOIN (SELECT serial_no, unit_kind FROM production_events
                       WHERE plant_id = :plant AND event_type = 'completed'
                       ORDER BY ts DESC, id DESC LIMIT 1) u ON true
            LEFT JOIN (SELECT tool_id FROM production_events
                       WHERE plant_id = :plant AND event_type = 'station_pass'
                         AND tool_id IS NOT NULL
                       ORDER BY ts DESC, id DESC LIMIT 1) t ON true
            LEFT JOIN (SELECT station, equipment_id FROM equipment_events
                       WHERE plant_id = :plant AND event_type = 'tool_change'
                       ORDER BY ts_start DESC, id DESC LIMIT 1) c ON true
            LEFT JOIN (SELECT ts FROM quality_results WHERE plant_id = :plant AND result = 'fail'
                       ORDER BY ts DESC LIMIT 1) f ON true
            LEFT JOIN (SELECT ref FROM production_events
                       WHERE plant_id = :plant AND event_type = 'dispatched'
                       ORDER BY ts DESC, id DESC LIMIT 1) d ON true
        """),
        {"plant": plant_id},
    )
    return dict(row.one()._mapping)


async def history(
    session: AsyncSession, plant_id: uuid.UUID, number: str, limits: list[dict[str, Any]]
) -> dict[str, Any]:
    """Every row the plant's files hold about one part or lot, oldest first."""
    queries = {
        "made": f"""
            WITH used AS (
                SELECT CAST(:number AS text) AS serial_no, NULL::timestamptz AS used_at,
                       NULL::text AS stations, false AS shared, NULL::uuid AS proof_job,
                       NULL::int[] AS proof_rows
            ), {_MADE}
            SELECT {_MADE_COLS} FROM made WHERE source_row IS NOT NULL
            ORDER BY pieces DESC, source_row
        """,  # noqa: S608
        "passes": f"""
            SELECT p.id, p.station, p.equipment_id, p.tool_id, p.ts, p.source_row, p.import_job_id
            FROM production_events p
            WHERE p.plant_id = :plant AND p.serial_no = :number AND p.event_type = 'station_pass'
              AND {CURRENT}
            ORDER BY p.ts, p.id
        """,  # noqa: S608
        "values": f"""
            WITH serials AS (SELECT CAST(:number AS text) AS serial_no), {LIMITED}
            SELECT * FROM measured ORDER BY ts, id
        """,  # noqa: S608
        "materials": """
            SELECT id, material_type, lot_no, ts, source_row, import_job_id
            FROM material_consumption WHERE plant_id = :plant AND serial_no = :number
            ORDER BY ts, id
        """,
        "checks": """
            SELECT id, station, check_code, result, defect_code, qty_checked, qty_failed, ts,
                   source_row, import_job_id
            FROM quality_results WHERE plant_id = :plant AND serial_no = :number
            ORDER BY ts, id
        """,
    }
    out: dict[str, Any] = {}
    for name, sql in queries.items():
        extra = limit_params(limits) if name == "values" else {}
        rows = await session.execute(text(sql), {"plant": plant_id, "number": number} | extra)
        out[name] = [dict(r._mapping) for r in rows]
    began = await session.execute(
        text(f"""
            SELECT min(coalesce(p.ts_start, p.ts)) FROM production_events p
            WHERE p.plant_id = :plant AND p.serial_no = :number
              AND p.event_type IN ('station_pass', 'completed') AND {CURRENT}
        """),  # noqa: S608
        {"plant": plant_id, "number": number},
    )
    out["made_from"] = began.scalar_one()
    return out


async def changes_at(
    session: AsyncSession, plant_id: uuid.UUID, place: str
) -> list[dict[str, Any]]:
    rows = await session.execute(
        text("""
            SELECT id, station, equipment_id, tool_out, tool_in, ts_start, ts_end, source_row,
                   import_job_id
            FROM equipment_events
            WHERE plant_id = :plant AND event_type = 'tool_change'
              AND (upper(btrim(station)) = :place OR upper(btrim(equipment_id)) = :place)
            ORDER BY ts_start, id
        """),
        {"plant": plant_id, "place": place},
    )
    return [dict(r._mapping) for r in rows]


# `failed`: one row per failed check and defect. A check exported twice is one; the newest file
# gives its counts. A failure any loaded file holds counts, as in the 8D.
_FAILED = f"""
    map AS (SELECT * FROM unnest(CAST(:raw AS text[]), CAST(:code AS text[])) AS x (raw, code)),
    seen AS (
        SELECT q.serial_no, q.station, q.ts, m.code AS defect, q.qty_checked, q.qty_failed,
               q.source_row, q.import_job_id,
               first_value(q.import_job_id) OVER (
                   PARTITION BY q.serial_no, q.station, q.ts, m.code ORDER BY q.id DESC) AS newest
        FROM quality_results q LEFT JOIN map m ON m.raw = q.defect_code
        WHERE q.plant_id = :plant AND q.result = 'fail' AND {_AT}
          AND (CAST(:defect AS text) IS NULL OR m.code = :defect)
    ),
    failed AS MATERIALIZED (
        SELECT serial_no, station, ts, defect, sum(DISTINCT qty_checked)::int AS checked,
               sum(DISTINCT qty_failed)::int AS failed, import_job_id,
               array_agg(DISTINCT source_row) AS rows,
               EXISTS (SELECT 1 FROM production_events p WHERE p.plant_id = :plant
                       AND p.serial_no = seen.serial_no AND p.unit_kind = 'lot') AS is_lot
        FROM seen WHERE import_job_id = newest
        GROUP BY serial_no, station, ts, defect, import_job_id
    )
"""  # noqa: S608


async def failures(
    session: AsyncSession, plant_id: uuid.UUID, params: dict[str, Any]
) -> dict[str, Any]:
    rows = await session.execute(
        text(f"""
            WITH {_FAILED}
            SELECT grouping(defect) AS total, defect, count(*)::int AS checks,
                   count(DISTINCT serial_no)::int AS units,
                   (count(DISTINCT serial_no) FILTER (WHERE NOT is_lot)
                    + coalesce(sum(failed) FILTER (WHERE is_lot), 0))::int AS pieces,
                   coalesce(bool_or(is_lot), false) AS has_lots,
                   (count(DISTINCT serial_no) FILTER (WHERE is_lot AND failed IS NULL))::int
                       AS uncounted
            FROM failed GROUP BY GROUPING SETS ((), (defect))
            ORDER BY total DESC, pieces DESC, defect
        """),  # noqa: S608
        params | {"plant": plant_id},
    )
    head, *by = [dict(r._mapping) for r in rows]
    keep = ("checks", "units", "pieces", "has_lots", "uncounted")
    return {k: head[k] for k in keep} | {
        "by_defect": [{"defect": d["defect"], "pieces": d["pieces"]} for d in by]
    }


async def failure_records(
    session: AsyncSession, plant_id: uuid.UUID, params: dict[str, Any], limit: int, offset: int
) -> list[dict[str, Any]]:
    rows = await session.execute(
        text(f"""
            WITH {_FAILED}
            SELECT serial_no, station, ts, defect, checked, failed, import_job_id, rows
            FROM failed ORDER BY ts, serial_no, station, defect LIMIT :limit OFFSET :offset
        """),  # noqa: S608
        params | {"plant": plant_id, "limit": limit, "offset": offset},
    )
    return [dict(r._mapping) for r in rows]


async def last_check(session: AsyncSession, plant_id: uuid.UUID) -> datetime | None:
    row = await session.execute(
        text("SELECT max(ts) FROM quality_results WHERE plant_id = :plant"), {"plant": plant_id}
    )
    at: datetime | None = row.scalar_one()
    return at


async def any_checks(
    session: AsyncSession, plant_id: uuid.UUID, start: datetime | None, end: datetime | None
) -> bool:
    row = await session.execute(
        text(f"SELECT EXISTS (SELECT 1 FROM quality_results WHERE plant_id = :plant AND {_AT})"),  # noqa: S608
        {"plant": plant_id, "start": start, "end": end},
    )
    return bool(row.scalar_one())
