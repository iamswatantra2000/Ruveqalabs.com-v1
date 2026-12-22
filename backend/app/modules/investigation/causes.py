"""Find cause (Slice 3): rank what separates the bad parts from the good ones. Numbers from code.

Pure functions over the rows `mesdata.service.window` returns, so the ranking is reproducible and
unit-testable without a database.

Method (D-003, `.dev-squad/build-plan.md` Slice 3):
- Window: the suspect range plus the same length before it, so the comparison holds parts made
  before whatever changed.
- Returned = the NCR's affected serials. Bad = returned plus in-house rejects of the same defect.
  Good = every other part in the window.
- Occurrence factors (why it happened): a parameter outside its limit, the tool at a station,
  a material lot, the operator at a station. Score = share of returned parts that have it minus
  share of good parts that have it.
- Confound check: a factor is ruled out when, without a stronger factor, at least MIN_PARTS
  parts had it and none of them was bad. This is what clears a coil that also ran clean before a
  die change.
- Chance check (parts): a factor is ranked only if a share of bad parts this high would come up by
  chance less than MAX_CHANCE of the time, given how common the factor is among good parts. With
  few returned parts, most from one shift can be chance (1 in 22 in an eval); real causes are far
  below 1 in 1,000.
- Escape factors (why it wasn't caught): an inspector whose share of passed bad parts (passed at
  inspection, found later) is higher than the other inspectors' at the same station, beyond what
  chance gives (MAX_ESCAPE_CHANCE). Relative, not a fixed gap: when most bad parts are caught
  in-house, every miss rate is small, and a fixed 30-point gap never fires.
- Lots: a lot is one observation, however many pieces it holds. Below MIN_LOTS the differences are
  listed but neither scored nor ruled out (`counts.too_few`): with two bad lots out of five, a
  factor on both of them is often chance.
"""

import math
from collections import defaultdict
from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any
from urllib.parse import quote, unquote

from app.core.times import plant_time

MIN_COVERAGE = 0.5  # the factor must be on at least half of the returned parts
MIN_SCORE = 0.2
MIN_PARTS = 30  # parts needed before "had it and none was bad" rules a factor out
MAX_EVIDENCE = 4
# Returned and good lots needed before lots are ranked. With 3 bad and 10 good lots, a factor that
# splits them exactly does so by chance 1 time in 286; with 2 and 5 it is 1 in 21, and a file
# holds dozens of factors.
MIN_LOTS = (3, 10)
COMMON = 0.98  # on (nearly) every part in the window: says nothing, so not shown at all
ALWAYS_SHOWN = 0.9  # on this share of returned parts: if not ranked, say why it was ruled out
KIND_ORDER = {"parameter": 0, "tool": 1, "machine": 2, "lot": 3, "operator": 4}
# Chance limits. A file holds dozens of factors, so 1 in 20 would find a false cause in most NCRs.
MAX_CHANCE = 0.001  # occurrence factors on parts (evals: real causes < 1e-15, a chance split 0.046)
MAX_ESCAPE_CHANCE = 0.01  # inspectors (evals: real escapes <= 0.0006, ordinary inspectors >= 0.036)
MIN_ESCAPED = 3  # returned parts an inspector passed before they can be named


def _log_comb(n: int, k: int) -> float:
    return math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)


def _binom_tail(n: int, k: int, p: float) -> float:
    """P(at least k of n) when each has the factor with probability p."""
    if k <= 0:
        return 1.0
    if p <= 0.0:
        return 0.0
    if p >= 1.0:
        return 1.0
    lp, lq = math.log(p), math.log1p(-p)
    return min(1.0, sum(math.exp(_log_comb(n, i) + i * lp + (n - i) * lq) for i in range(k, n + 1)))


def _hyper_tail(total: int, marked: int, drawn: int, k: int) -> float:
    """P(at least k marked) when `drawn` are picked from `total`, of which `marked` are marked."""
    hi = min(marked, drawn)
    if k <= 0:
        return 1.0
    if k > hi:
        return 0.0
    base = _log_comb(total, drawn)
    return min(
        1.0,
        sum(
            math.exp(_log_comb(marked, i) + _log_comb(total - marked, drawn - i) - base)
            for i in range(k, hi + 1)
        ),
    )


def _n(x: float) -> str:
    return f"{x:,.1f}".rstrip("0").rstrip(".") if isinstance(x, float) else f"{x:,}"


def _low(label: str) -> str:
    """First letter lower-case, IDs untouched: "Tool T-42 at ST20" -> "tool T-42 at ST20"."""
    return label[:1].lower() + label[1:]


def _pct(x: float) -> str:
    return f"{round(x * 100)}%"


def _key(*parts: str) -> str:
    """A factor's key. Plants name their own machines and lots, and a name may contain ":"."""
    return ":".join(quote(p, safe=" /") if set(p) & {":", "%"} else p for p in parts)


def _unkey(key: str) -> list[str]:
    return [unquote(p) for p in key.split(":")]


@dataclass(slots=True)
class Feature:
    key: str
    kind: str
    label: str
    station: str | None
    parts: set[str]


def _features(rows: dict[str, list[dict[str, Any]]]) -> dict[str, Feature]:
    feats: dict[str, Feature] = {}

    def add(key: str, kind: str, label: str, station: str | None, serial: str) -> None:
        f = feats.get(key)
        if f is None:
            f = feats[key] = Feature(key, kind, label, station, set())
        f.parts.add(serial)

    for p in rows["passes"]:
        if machine := p.get("equipment_id"):
            at = "" if machine == p["station"] else f" at {p['station']}"
            add(
                _key("machine", p["station"], machine),
                "machine",
                f"Machine {machine}{at}",
                p["station"],
                p["serial_no"],
            )
        if p["tool_id"]:
            add(
                _key("tool", p["station"], p["tool_id"]),
                "tool",
                f"Tool {p['tool_id']} at {p['station']}",
                p["station"],
                p["serial_no"],
            )
        for tool in _changed_during(p, rows["events"]):
            add(
                _key("tool", p["station"], tool),
                "tool",
                f"Tool {tool} at {p['station']}",
                p["station"],
                p["serial_no"],
            )
        if p["operator_id"] and p["operator_id"] != "AUTO":
            add(
                _key("operator", p["station"], p["operator_id"]),
                "operator",
                f"Operator {p['operator_id']} at {p['station']}",
                p["station"],
                p["serial_no"],
            )
    for m in rows["lots"]:
        add(
            _key("lot", m["material_type"], m["lot_no"]),
            "lot",
            f"{m['material_type'].title()} lot {m['lot_no']}",
            None,
            m["serial_no"],
        )
    for pp in rows["params"]:
        what = pp["parameter"].replace("_", " ")
        unit = f" {pp['unit']}" if pp["unit"] else ""
        if pp["usl"] is not None and pp["value"] > pp["usl"]:
            add(
                _key("param", pp["station"], pp["parameter"], "above"),
                "parameter",
                f"{what.capitalize()} at {pp['station']} above {_n(pp['usl'])}{unit}",
                pp["station"],
                pp["serial_no"],
            )
        elif pp["lsl"] is not None and pp["value"] < pp["lsl"]:
            add(
                _key("param", pp["station"], pp["parameter"], "below"),
                "parameter",
                f"{what.capitalize()} at {pp['station']} below {_n(pp['lsl'])}{unit}",
                pp["station"],
                pp["serial_no"],
            )
    return feats


def _changed_during(p: dict[str, Any], events: list[dict[str, Any]]) -> list[str]:
    """Tools put into the machine while this lot ran on it. Its row names one tool, usually the
    first, but part of the lot was made with the next one."""
    if not p.get("ts_start"):
        return []
    return [
        e["tool_in"]
        for e in events
        if e["event_type"] == "tool_change"
        and e["tool_in"]
        and e["tool_in"] != p["tool_id"]
        and (e.get("equipment_id") or e["station"]) == (p.get("equipment_id") or p["station"])
        and p["ts_start"] < (e["ts_end"] or e["ts_start"]) < p["ts"]
    ]


def _cite(table: str, row: dict[str, Any], summary: str) -> dict[str, Any]:
    return {
        "table": table,
        "source_row": row["source_row"],
        "import_job_id": str(row["import_job_id"]),
        "summary": summary,
    }


def _evidence(
    f: Feature,
    rows: dict[str, list[dict[str, Any]]],
    returned: set[str],
    time_zone: str,
) -> list[dict[str, Any]]:
    """Source rows that show the factor on the returned parts (and the change that started it)."""
    out: list[dict[str, Any]] = []
    if f.kind == "parameter":
        _, station, parameter, side = _unkey(f.key)
        hits = sorted(
            (
                pp
                for pp in rows["params"]
                if pp["serial_no"] in returned
                and pp["station"] == station
                and pp["parameter"] == parameter
                and (pp["value"] > pp["usl"] if side == "above" else pp["value"] < pp["lsl"])
            ),
            key=lambda r: r["ts"],
        )
        for pp in hits[:2] + hits[-1:] if len(hits) > 2 else hits:
            lim = pp["usl"] if side == "above" else pp["lsl"]
            unit = f" {pp['unit']}" if pp["unit"] else ""
            out.append(
                _cite(
                    "process_parameters",
                    pp,
                    f"{pp['serial_no']}: {parameter.replace('_', ' ')} {_n(pp['value'])}{unit} "
                    f"at {station}, {plant_time(pp['ts'], time_zone)} (limit {_n(lim)}{unit})",
                )
            )
    elif f.kind == "machine":
        _, station, machine = _unkey(f.key)
        ran = sorted(
            (
                p
                for p in rows["passes"]
                if p["serial_no"] in returned
                and p["station"] == station
                and p.get("equipment_id") == machine
            ),
            key=lambda r: r["ts"],
        )
        for p in ran[:2]:
            out.append(
                _cite(
                    "production_events",
                    p,
                    f"{p['serial_no']} ran on {machine}, {plant_time(p['ts'], time_zone)}",
                )
            )
    elif f.kind == "tool":
        _, station, tool = _unkey(f.key)
        for e in rows["events"]:
            if (
                e["event_type"] == "tool_change"
                and e["station"] == station
                and e["tool_in"] == tool
            ):
                was = f"{e['tool_out']} → {tool}" if e["tool_out"] != tool else f"{tool} refitted"
                out.append(
                    _cite(
                        "equipment_events",
                        e,
                        f"Tool change at {station}: {was}, "
                        f"{plant_time(e['ts_end'] or e['ts_start'], time_zone)}",
                    )
                )
    elif f.kind == "lot":
        _, mtype, lot = _unkey(f.key)
        first = min(
            (m for m in rows["lots"] if m["serial_no"] in returned and m["lot_no"] == lot),
            key=lambda r: r["ts"],
            default=None,
        )
        if first:
            out.append(
                _cite(
                    "material_consumption",
                    first,
                    f"{first['serial_no']} used {mtype.lower()} lot {lot}, "
                    f"{plant_time(first['ts'], time_zone)}",
                )
            )
    elif f.kind in ("operator", "inspector"):
        _, station, who = _unkey(f.key)
        table, src = ("quality_results", rows["checks"]) if f.kind == "inspector" else (None, [])
        if table:
            passed = sorted(
                (
                    q
                    for q in src
                    if q["serial_no"] in returned
                    and q["station"] == station
                    and q["inspector_id"] == who
                    and q["result"].lower() == "pass"
                ),
                key=lambda r: r["ts"],
            )
            for q in passed[: MAX_EVIDENCE - 1]:
                out.append(
                    _cite(
                        table,
                        q,
                        f"{q['serial_no']}: {q['check_code'] or 'check'} OK by {who} at "
                        f"{station}, {plant_time(q['ts'], time_zone)}",
                    )
                )
    return out[:MAX_EVIDENCE]


def _escapes(
    rows: dict[str, list[dict[str, Any]]],
    bad: set[str],
    returned: set[str],
    defect_name: str,
    unit: str,
) -> list[dict[str, Any]]:
    """Inspectors who passed bad parts much more often than the others at their station."""
    by: dict[tuple[str, str], dict[str, set[str]]] = defaultdict(
        lambda: {"seen": set(), "passed": set(), "returned_passed": set()}
    )
    for q in rows["checks"]:
        if q["serial_no"] not in bad or not q["inspector_id"]:
            continue
        b = by[(q["station"], q["inspector_id"])]
        b["seen"].add(q["serial_no"])
        if q["result"].lower() == "pass":
            b["passed"].add(q["serial_no"])
            if q["serial_no"] in returned:
                b["returned_passed"].add(q["serial_no"])
    out = []
    for (station, who), b in by.items():
        others = [v for (st, w), v in by.items() if st == station and w != who]
        o_seen = sum(len(v["seen"]) for v in others)
        o_passed = sum(len(v["passed"]) for v in others)
        miss = len(b["passed"]) / len(b["seen"])
        o_miss = o_passed / o_seen if o_seen else 0.0
        if len(b["returned_passed"]) < MIN_ESCAPED or miss <= o_miss or not o_seen:
            continue
        chance = _hyper_tail(
            len(b["seen"]) + o_seen, len(b["passed"]) + o_passed, len(b["seen"]), len(b["passed"])
        )
        if chance > MAX_ESCAPE_CHANCE:
            continue
        out.append(
            {
                "key": _key("inspector", station, who),
                "kind": "inspector",
                "group": "escape",
                "label": f"Inspection by {who} at {station} let {unit}s with {defect_name} through",
                "station": station,
                "score": round(miss - o_miss, 3),
                "why": (
                    f"{who} passed {len(b['passed'])} of the {len(b['seen'])} bad {unit}s they "
                    f"inspected at {station} ({_pct(miss)}), including "
                    f"{len(b['returned_passed'])} of the {len(returned)} returned {unit}s. The "
                    f"other inspectors there passed {o_passed} of {o_seen} ({_pct(o_miss)})."
                ),
                "stats": {
                    "bad_seen": len(b["seen"]),
                    "bad_passed": len(b["passed"]),
                    "returned_passed": len(b["returned_passed"]),
                    "others_seen": o_seen,
                    "others_passed": o_passed,
                },
            }
        )
    return sorted(out, key=lambda e: -e["score"])


def rank(
    rows: dict[str, list[dict[str, Any]]],
    returned_serials: Iterable[str],
    defect_code: str | None,
    time_zone: str,
    defect_name: str = "the defect",
    unit: str = "part",
) -> dict[str, Any]:
    """The ranked findings: occurrence and escape factors, ruled-out factors, and the timeline.
    `unit`: what one observation is, "part" or "lot"."""
    parts = {r["serial_no"] for r in rows["parts"]}
    returned = set(returned_serials) & parts
    bad = returned | {
        q["serial_no"]
        for q in rows["checks"]
        if q["result"].lower() == "fail" and defect_code and q["defect_code"] == defect_code
    }
    good = parts - bad
    too_few = unit == "lot" and (len(returned) < MIN_LOTS[0] or len(good) < MIN_LOTS[1])
    min_clean = MIN_LOTS[1] if unit == "lot" else MIN_PARTS
    feats = _features(rows)
    scored = []
    for f in feats.values():
        if not returned:
            break
        share_r = len(f.parts & returned) / len(returned)
        share_g = len(f.parts & good) / len(good) if good else 0.0
        if share_r >= MIN_COVERAGE and share_g < COMMON:
            scored.append((share_r - share_g, share_r, share_g, f))
    # Unranked: in a fixed order that says nothing about which is likelier.
    scored.sort(key=lambda x: (0 if too_few else -round(x[0], 3), KIND_ORDER[x[3].kind], x[3].key))

    kept: list[tuple[float, float, float, Feature]] = []
    ruled_out: list[dict[str, Any]] = []
    for item in scored:
        score, share_r, share_g, f = item
        if too_few:
            if score >= MIN_SCORE:
                kept.append(item)
            continue
        if score < MIN_SCORE and share_r < ALWAYS_SHOWN:
            continue
        chance = 0.0 if unit == "lot" else _binom_tail(len(bad), len(f.parts & bad), share_g)
        if chance > MAX_CHANCE and share_r < ALWAYS_SHOWN:
            continue
        reason, status = None, "not_proven"
        for _, _, _, y in kept:
            without = f.parts - y.parts
            if len(without) >= min_clean and not (without & bad):
                reason = (
                    f"{len(without):,} {unit}s had {_low(f.label)} without "
                    f"{_low(y.label)}, and none of them had {defect_name}."
                )
                status = "ruled_out"
                break
        if reason is None and chance > MAX_CHANCE:
            reason = (
                f"On {len(f.parts & bad)} of the {len(bad)} bad {unit}s, but it is on "
                f"{_pct(share_g)} of the good {unit}s too, so this many could be chance. "
                f"To settle it, check {unit}s made with it and {unit}s made without it."
            )
        if reason is None and score < MIN_SCORE:
            reason = (
                f"On every returned {unit}, but also on {_pct(share_g)} of the good {unit}s "
                f"made in the same window, so it doesn't tell bad {unit}s from good ones."
            )
        if reason:
            ruled_out.append(
                {
                    "key": f.key,
                    "kind": f.kind,
                    "label": f.label,
                    "score": round(score, 3),
                    "status": status,  # ruled_out: the data clears it; not_proven: it can't tell
                    "why": reason,
                }
            )
        else:
            kept.append(item)

    occurrence = []
    for score, share_r, share_g, f in kept:
        n_r = len(f.parts & returned)
        n_g = len(f.parts & good)
        occurrence.append(
            {
                "key": f.key,
                "kind": f.kind,
                "group": "occurrence",
                "label": f.label,
                "station": f.station,
                "score": None if too_few else round(score, 3),
                "why": (
                    f"{n_r} of the {len(returned)} returned {unit}s ({_pct(share_r)}) against "
                    f"{n_g:,} of {len(good):,} good {unit}s ({_pct(share_g)}) in the same window."
                ),
                "stats": {
                    "returned_with": n_r,
                    "returned": len(returned),
                    "good_with": n_g,
                    "good": len(good),
                    "bad_with": len(f.parts & bad),
                    "bad": len(bad),
                },
            }
        )
    escape = [] if too_few else _escapes(rows, bad, returned, defect_name, unit)
    factors = occurrence + escape
    for i, fac in enumerate(factors, start=1):
        fac["id"] = f"F{i}"
        f = feats.get(fac["key"]) or Feature(fac["key"], fac["kind"], fac["label"], None, set())
        ev = _evidence(f, rows, returned, time_zone)
        fac["evidence"] = [{"id": f"F{i}.E{j}", **e} for j, e in enumerate(ev, start=1)]
        fac["decision"] = None  # confirmed | dismissed, by the QE
    timeline = [
        {
            "at": (e["ts_end"] or e["ts_start"]).isoformat(),
            "label": (
                f"Tool change at {e.get('equipment_id') or e['station']}: "
                f"{e['tool_out']} → {e['tool_in']}"
                if e["event_type"] == "tool_change"
                else f"{e['event_type'].replace('_', ' ').capitalize()} at {e['station']}"
                + (f" ({e['code']})" if e["code"] else "")
            ),
            "station": e["station"],
            "source_row": e["source_row"],
            "import_job_id": str(e["import_job_id"]),
        }
        for e in rows["events"]
    ]
    return {
        "factors": factors,
        "ruled_out": ruled_out,
        "timeline": timeline,
        "counts": {
            "parts": len(parts),
            "returned": len(returned),
            "bad": len(bad),
            "good": len(good),
            "unit": unit,
            "too_few": too_few,
        },
    }
