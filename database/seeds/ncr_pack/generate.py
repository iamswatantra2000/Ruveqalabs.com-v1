# ruff: noqa: E501  (data literals)
"""NCR test pack: three more weeks of the fake BRK-220 plant (Line 3) plus a customer-complaint
register, so NCRs can be raised and traced end to end on data that looks like a real export.

Continues demo_brk220 (week 47, NCR-MNS-2026-014) without touching it:
  week 48 (23-28 Nov)  normal running after T-42 was pulled; a scratch complaint with no clean cause
  week 49 (30 Nov-5 Dec) burrs: blank die B-07 refitted without its regrind -> ST10 force high
  week 50 (7-12 Dec)   clinch-nut lot CL-3129 with undersize threads (supplier material)

Deterministic (seeded, fixed workbook dates). Writes out/ (git-ignored). All data is fake.

Run from backend/:
    uv run --group seed python ../database/seeds/ncr_pack/generate.py
"""

from __future__ import annotations

import copy
import datetime as dt
import hashlib
import importlib.util
import json
import sys
import tomllib
from pathlib import Path

import numpy as np
import xlsxwriter

HERE = Path(__file__).resolve().parent
DEMO = HERE.parent / "demo_brk220"
_spec = importlib.util.spec_from_file_location("demo_gen", DEMO / "generate.py")
g = importlib.util.module_from_spec(_spec)
sys.modules["demo_gen"] = g
_spec.loader.exec_module(g)

sec, fmt, to_dt, rng_for = g.sec, g.fmt, g.to_dt, g.rng_for
SEED = 20261213
PRE = "BRK220-L3-"
RATE_PER_H = 76.0
ADD_S = 120  # stops run 2 min past a change so no station pass sits inside the change

# Week-47 state at the end of 21 Nov: ST10 B-08, ST20 T-42, ST30 P-3, ST40 M-1, coil ML-8822, nut CL-3109.
WEEKS = [
    {
        "name": "week48",
        "file": "line3_mes_week48.xlsx",
        "start": "2026-11-23T06:00:00",
        "end": "2026-11-28T22:00:00",
        "export": "2026-11-30T07:10:00",
        "tools": [
            # station, out, in, start, end, by, reason, strokes
            [
                "ST20",
                "T-42",
                "T-41",
                "2026-11-22T10:00:00",
                "2026-11-22T10:40:00",
                "TR03",
                "T-42 pulled to toolroom (NCR-MNS-2026-014)",
                499456,
            ],
            [
                "ST30",
                "P-3",
                "P-3",
                "2026-11-25T15:10:00",
                "2026-11-25T15:25:00",
                "OP12",
                "Punch sharpened",
                41280,
            ],
            [
                "ST40",
                "M-1",
                "M-1",
                "2026-11-27T02:30:00",
                "2026-11-27T02:40:00",
                "OP31",
                "Marking pin replaced",
                61904,
            ],
        ],
        "coil": [["2026-11-25T11:05:00", "2026-11-25T11:20:00", "ML-8826"]],
        "nut": [["2026-11-24T09:30:00", "CL-3112"], ["2026-11-26T16:45:00", "CL-3115"]],
        "crack_bg": ["2026-11-24T03:12:00", "2026-11-26T19:40:00"],
        "scratch": 9,
        "dim_ng": 11,
    },
    {
        "name": "week49",
        "file": "line3_mes_week49.xlsx",
        "start": "2026-11-30T06:00:00",
        "end": "2026-12-05T22:00:00",
        "export": "2026-12-07T07:05:00",
        "tools": [
            [
                "ST30",
                "P-3",
                "P-3",
                "2026-12-01T08:10:00",
                "2026-12-01T08:25:00",
                "OP07",
                "Punch refitted after check",
                59860,
            ],
            [
                "ST10",
                "B-08",
                "B-07",
                "2026-12-02T14:20:00",
                "2026-12-02T14:45:00",
                "OP25",
                "Planned swap, B-07 back from toolroom",
                131182,
            ],
            [
                "ST10",
                "B-07",
                "B-08",
                "2026-12-04T16:30:00",
                "2026-12-04T16:55:00",
                "OP25",
                "Burrs at ST30, B-07 to toolroom",
                217310,
            ],
        ],
        "coil": [["2026-12-03T09:45:00", "2026-12-03T10:00:00", "ML-8831"]],
        "nut": [
            ["2026-11-30T13:00:00", "CL-3118"],
            ["2026-12-02T22:40:00", "CL-3121"],
            ["2026-12-05T07:30:00", "CL-3124"],
        ],
        "crack_bg": ["2026-12-01T11:25:00"],
        "scratch": 3,
        "dim_ng": 12,
        "burr": {
            "from": "2026-12-02T14:45:00",
            "to": "2026-12-04T16:30:00",
            "f0": 323.0,
            "f1": 337.5,
            "sd": 5.2,
            "caught": {"A": 22, "B": 31, "C": 7},
            "returned": 9,
        },
    },
    {
        "name": "week50",
        "file": "line3_mes_week50.xlsx",
        "start": "2026-12-07T06:00:00",
        "end": "2026-12-12T22:00:00",
        "export": "2026-12-13T07:00:00",
        "tools": [
            [
                "ST30",
                "P-3",
                "P-4",
                "2026-12-08T13:00:00",
                "2026-12-08T13:20:00",
                "OP07",
                "Punch P-3 worn, new punch P-4",
                72015,
            ],
            [
                "ST40",
                "M-1",
                "M-1",
                "2026-12-11T03:15:00",
                "2026-12-11T03:25:00",
                "OP31",
                "Marking pin replaced",
                19077,
            ],
        ],
        "coil": [["2026-12-09T09:45:00", "2026-12-09T10:00:00", "ML-8837"]],
        "nut": [
            ["2026-12-07T18:00:00", "CL-3127"],
            ["2026-12-08T14:20:00", "CL-3129"],
            ["2026-12-10T11:05:00", "CL-3131"],
        ],
        "crack_bg": ["2026-12-09T15:05:00"],
        "scratch": 2,
        "dim_ng": 10,
        "nutlot": {"lot": "CL-3129", "lab_fail": "2026-12-10T10:28:00", "returned": 6},
    },
]
START_STATE = {
    "ST10": "B-08",
    "ST20": "T-42",
    "ST30": "P-3",
    "ST40": "M-1",
    "coil": "ML-8822",
    "nut": "CL-3109",
}
FIRST_SERIAL = 49058
FIRST_DSP = 8857


def build_week(
    sc: dict, spec: dict, first_serial: int, state: dict, r: np.random.Generator
) -> g.Week:
    a, b = sec(spec["start"]), sec(spec["end"])
    stops = [(sec(t[3]) - 60, sec(t[4]) + ADD_S) for t in spec["tools"]]
    stops += [(sec(x), sec(y) + ADD_S) for x, y, _ in spec["coil"]]
    iv = g.running_intervals(sc, a, b, stops)
    run_s = sum(e - s for s, e in iv)
    n = int(run_s * RATE_PER_H / 3600 * r.uniform(0.965, 0.99))
    t20 = g.place(n, iv, False, False, r)
    serials = np.arange(first_serial, first_serial + n)
    crew = np.array([g.clock_shift(int(t)) for t in t20])

    # tools in use per station, from the ToolChanges rows (change counts at its end time)
    dies = {}
    for s in g.STATIONS:
        off = sc["stations"][s]["offset_s"]
        chg = sorted((sec(t[4]), t[2]) for t in spec["tools"] if t[0] == s)
        cur, out, k = state[s], [], 0
        for t in t20 + off:
            while k < len(chg) and chg[k][0] <= t:
                cur = chg[k][1]
                k += 1
            out.append(cur)
        dies[s] = out
        state[s] = cur

    st = sc["stations"]["ST20"]
    st20 = np.round(np.minimum(r.normal(st["mean"], st["sd"], n) + g.warmup(t20), 193.8), 1)
    force = g.station_forces(sc, t20, r, st20)
    qc = ["OK"] * n

    w = g.Week(spec["name"], serials, t20, crew, dies, force, qc)
    w.rev = ["C"] * n
    w.lab_idx = np.linspace(20, n - 20, 72).astype(np.int64)
    w.tool_rows = [
        [s, o, i, sec(x), sec(y), by, why, k] for s, o, i, x, y, by, why, k in spec["tools"]
    ]

    # coil by ST10 time, nut by ST30 time
    coil_chg = [(sec(y), lot) for _, y, lot in spec["coil"]]
    nut_chg = [(sec(t), lot) for t, lot in spec["nut"]]

    def lots(times, chg, cur):
        out, k = [], 0
        for t in times:
            while k < len(chg) and chg[k][0] <= t:
                cur = chg[k][1]
                k += 1
            out.append(cur)
        return out, cur

    w.coil, state["coil"] = lots(t20 + sc["stations"]["ST10"]["offset_s"], coil_chg, state["coil"])
    w.nut, state["nut"] = lots(t20 + sc["stations"]["ST30"]["offset_s"], nut_chg, state["nut"])
    w.supplier_pad = r.random(n) < 0.03
    return w


def plant_defects(spec: dict, w: g.Week, r: np.random.Generator) -> dict:
    n = len(w.serials)
    meta: dict = {"returned": [], "caught": {}}
    for ts in spec["crack_bg"]:
        w.qc[int(np.argmin(np.abs(w.t20 - sec(ts))))] = "cracked"  # QC tablet v4.2 text
    if "burr" in spec:
        bz = spec["burr"]
        lo, hi = sec(bz["from"]), sec(bz["to"])
        t10 = w.t20 + (-40)
        win = (t10 >= lo) & (t10 < hi)
        idx = np.where(win)[0]
        frac = (w.t20[idx] - w.t20[idx[0]]) / max(1, w.t20[idx[-1]] - w.t20[idx[0]])
        f = (
            bz["f0"]
            + (bz["f1"] - bz["f0"]) * frac
            + r.normal(0, bz["sd"], len(idx))
            + g.warmup(w.t20[idx]) * 0.5
        )
        w.force["ST10"][idx] = np.round(f, 1)
        for letter, k in bz["caught"].items():
            ci = "ABC".index(letter)
            cand = idx[w.crew[idx] == ci]
            p = 1 / (1 + np.exp(-(w.force["ST10"][cand] - 334.0) / 2.5))
            pick = r.choice(cand, size=k, replace=False, p=p / p.sum())
            meta["caught"][letter] = len(pick)
            for i in pick:
                w.qc[i] = "BUR-04"
        meta["window"] = idx
    if "nutlot" in spec:
        nz = spec["nutlot"]
        idx = np.array([i for i in range(n) if w.nut[i] == nz["lot"]])
        meta["window"] = idx
        # lab audit closest to the fail time, inside the lot, fails the thread gauge
        lab_t = w.t20[w.lab_idx] + 800
        j = int(np.argmin(np.abs(lab_t - sec(nz["lab_fail"]))))
        meta["lab_fail_idx"] = int(w.lab_idx[j])
        assert w.nut[meta["lab_fail_idx"]] == nz["lot"]
    # scratches and dimension NG away from any window, spread over the week
    taken = set(meta.get("window", np.array([], dtype=np.int64)).tolist())
    free = np.array([i for i in range(n) if w.qc[i] == "OK" and i not in taken])
    for i in r.choice(free, size=spec["scratch"] + spec["dim_ng"], replace=False)[
        : spec["scratch"]
    ]:
        w.qc[i] = "SCR-02"
    free = np.array([i for i in range(n) if w.qc[i] == "OK" and i not in taken])
    for i in r.choice(free, size=spec["dim_ng"], replace=False):
        w.qc[i] = "DIM-03"
    w.status = ["OK" if q == "OK" else "NG" for q in w.qc]
    if "lab_fail_idx" in meta:  # the failed audit part is held and scrapped
        w.status[meta["lab_fail_idx"]] = "NG"
    return meta


def dispatch(spec: dict, w: g.Week, r: np.random.Generator, num: int) -> int:
    """Oldest first in lots of 420-520; shipped on the next Mon/Wed/Fri truck if before the export.
    Not shipped by the export: the last day's parts in FG-07, older ones in WH-2."""
    n = len(w.serials)
    w.disp, w.disp_date = [""] * n, [""] * n
    w.loc = ["SCRAP" if s == "NG" else "" for s in w.status]
    export = to_dt(sec(spec["export"]))
    ok = [i for i in range(n) if w.status[i] == "OK"]
    k = 0
    while k < len(ok):
        size = int(r.integers(420, 521))
        chunk = ok[k : k + size]
        day = to_dt(int(w.t20[chunk[-1]])).date() + dt.timedelta(days=1)
        while day.weekday() not in (0, 2, 4):  # OEM-A call-offs: trucks Mon, Wed, Fri
            day += dt.timedelta(days=1)
        if len(chunk) < size or dt.datetime.combine(day, dt.time(10)) >= export:
            break
        for i in chunk:
            w.disp[i], w.disp_date[i], w.loc[i] = f"DSP-{num}", day.strftime("%d-%m-%Y"), "CUST"
        num += 1
        k += size
    last_day = to_dt(int(w.t20[-1])).date()
    for i in ok[k:]:
        w.loc[i] = "FG-07" if to_dt(int(w.t20[i])).date() == last_day else "WH-2"
    return num


def pick_returned(spec: dict, w: g.Week, meta: dict, r: np.random.Generator) -> list[int]:
    n_ret = spec.get("burr", spec.get("nutlot", {})).get("returned", 0)
    if not n_ret:
        return []
    idx = meta["window"]
    cand = [int(i) for i in idx if w.loc[i] == "CUST" and w.qc[i] == "OK"]
    if "burr" in spec:  # the escapes are the worst burrs: high ST10 force
        cand = [i for i in cand if w.force["ST10"][i] >= 326.0]
    # spread over the window so they cross shifts, the coil change and nut changes
    cand = np.array(sorted(cand))
    pos = np.linspace(len(cand) * 0.03, len(cand) * 0.97, n_ret).astype(int)
    jit = r.integers(-25, 26, size=n_ret)
    out = sorted(
        {int(cand[int(np.clip(p + j, 0, len(cand) - 1))]) for p, j in zip(pos, jit, strict=True)}
    )
    assert len(out) == n_ret
    if (
        "burr" in spec
    ):  # must span the window's coil and nut changes, or a lot would be a shorter run
        assert len({w.coil[i] for i in out}) > 1 and len({w.nut[i] for i in out}) > 1
    if "nutlot" in spec:
        assert len({w.coil[i] for i in out}) > 1
    return out


def write_week(sc: dict, spec: dict, w: g.Week, meta: dict, path: Path) -> dict[str, int]:
    s2 = copy.deepcopy(sc)
    s2["created"] = spec["export"]
    serials_rows, press, gen, tools, qc_rows = g.week_rows(s2, w, False)
    remarks = {"BUR-04": "burr on blank edge", "SCR-02": "scratch on face"}
    for row in qc_rows:
        if row[1] == "ST30" and row[2] in remarks:
            row[5] = remarks[row[2]]
    if "lab_fail_idx" in meta:
        s = PRE + f"{w.serials[meta['lab_fail_idx']]:07d}"
        for row in qc_rows:
            if row[0] == s and row[1] == "QLAB":
                row[2], row[5] = (
                    "DIM-03",
                    "M8 GO gauge does not enter nut thread; lot CL-3129 put on hold",
                )
    wb = g.new_wb(path, s2)
    counts = {}
    for (name, header), rows in zip(
        g.SHEETS, (serials_rows, press, gen, tools, qc_rows), strict=True
    ):
        counts[name] = g.write_sheet(wb, name, header, rows)
    wb.close()
    return counts


# ---------------------------------------------------------------- expected trace (mirrors mesdata/trace.py)
def runs(weeks: list[g.Week], sc: dict, specs: list[dict]) -> list[dict]:
    """Every unbroken tool run (per station) and lot run (per material) across weeks 48-50.
    A run that starts at the first week-48 part is marked open_start (it began in week 47)."""
    serial = np.concatenate([w.serials for w in weeks])
    out = []
    for s in g.STATIONS:
        off = sc["stations"][s]["offset_s"]
        ts = np.concatenate([w.t20 for w in weeks]) + off
        chg = sorted(sec(t[4]) for sp in specs for t in sp["tools"] if t[0] == s)
        seg = np.searchsorted(np.array(chg), ts, side="right")
        tool = sum((w.dies[s] for w in weeks), [])
        for k in np.unique(seg):
            m = np.where(seg == k)[0]
            out.append(
                {
                    "kind": "tool",
                    "key": s,
                    "value": tool[m[0]],
                    "members": set(serial[m].tolist()),
                    "open_start": m[0] == 0,
                }
            )
    for mat in ("COIL", "NUT"):
        lot = sum(((w.coil if mat == "COIL" else w.nut) for w in weeks), [])
        start = 0
        for i in range(1, len(lot) + 1):
            if i == len(lot) or lot[i] != lot[start]:
                out.append(
                    {
                        "kind": "lot",
                        "key": mat,
                        "value": lot[start],
                        "members": set(serial[start:i].tolist()),
                        "open_start": start == 0,
                    }
                )
                start = i
    return out


def expected(
    weeks, sc, specs, returned: list[int], code: str | None, lab_fail: set[int], strict: bool = True
) -> dict:
    allw = {int(s): (w, i) for w in weeks for i, s in enumerate(w.serials)}
    hits = [c for c in runs(weeks, sc, specs) if set(returned) <= c["members"]]
    hits.sort(key=lambda c: len(c["members"]))
    best = hits[0]
    assert not (strict and best["open_start"]), (
        "shortest run started before week 48: extend the check"
    )
    mem = sorted(best["members"])
    lim = {s: (v["lsl"], v["usl"]) for s, v in sc["stations"].items()}
    ool, caught, locs = 0, 0, {}
    for s in mem:
        w, i = allw[s]
        if any(not (lim[st][0] <= w.force[st][i] <= lim[st][1]) for st in g.STATIONS):
            ool += 1
        res = w.qc[i]
        res = "CRK-01" if res == "cracked" else res
        if (res != "OK" and (code is None or res == code)) or (
            s in lab_fail and code in (None, "DIM-03")
        ):
            caught += 1
        locs[w.loc[i]] = locs.get(w.loc[i], 0) + 1
    off = (
        sc["stations"][best["key"]]["offset_s"]
        if best["kind"] == "tool"
        else {"COIL": -40, "NUT": 150}[best["key"]]
    )
    first_w, fi = allw[mem[0]]
    last_w, li = allw[mem[-1]]
    others = [f"{c['key']} {c['value']} ({len(c['members'])} parts)" for c in hits[1:6]]
    return {
        "started_before_week48": bool(best["open_start"]),
        "suggested_run": f"{best['kind']} {best['key']} = {best['value']}",
        "first_serial": PRE + f"{mem[0]:07d}",
        "last_serial": PRE + f"{mem[-1]:07d}",
        "from": fmt(
            int(first_w.t20[fi]) + off
        ),  # the run's own times (station or material), as the trace shows
        "to": fmt(int(last_w.t20[li]) + off),
        "parts": len(mem),
        "out_of_limit": ool,
        "caught_in_house": caught,
        "locations": dict(sorted(locs.items(), key=lambda x: -x[1])),
        "other_candidates_longer": others,
    }


# ---------------------------------------------------------------- complaint register
def complaints_workbook(path: Path, cases: list[dict], weeks_meta: list[dict]) -> None:
    wb = xlsxwriter.Workbook(str(path))
    wb.set_properties(
        {
            "title": "Customer complaints Dec 2026",
            "author": "Quality - Manesar (fake)",
            "company": "Demo Brackets (fake)",
            "created": dt.datetime(2026, 12, 13, 8, 0),
        }
    )
    bold = wb.add_format({"bold": True})
    wrap = wb.add_format({"text_wrap": True, "valign": "top"})
    head = wb.add_format(
        {"bold": True, "bg_color": "#DDDDDD", "border": 1, "text_wrap": True, "valign": "top"}
    )

    ws = wb.add_worksheet("Read me")
    ws.set_column(0, 0, 110)
    lines = [
        ("NCR test pack: customer complaints for BRK-220 (Line 3, Manesar plant)", bold),
        (
            "Everything here is fake: company, customer OEM-A, people (OP## IDs), serials, lots. Built by the MES team for testing Ruveqalabs.",
            None,
        ),
        ("", None),
        ("How to test one complaint", bold),
        (
            "1. Load the plant data first: line3_mes_week47_fixed.xlsx, then week48, week49, week50 (Quality hub > MES data, or inside Raise an NCR, step 2).",
            None,
        ),
        (
            "2. Raise an NCR. Step 1: copy Customer, ComplaintNo, PartNo, DefectCode and the customer's words from the Complaints sheet.",
            None,
        ),
        (
            "3. Step 3: paste that complaint's serials from the ReturnedParts sheet exactly as written (some are messy on purpose).",
            None,
        ),
        ("4. Create and investigate, open the trace, and compare with the Expected sheet.", None),
        ("", None),
        ("What each complaint tests", bold),
    ]
    for c in cases:
        lines.append((f"{c['no']}: {c['tests']}", None))
    for r, (t, f) in enumerate(lines):
        ws.write(r, 0, t, f or wrap)

    cols = [
        "ComplaintNo",
        "Received",
        "Customer",
        "CustomerPlant",
        "PartNo",
        "CustomerPartNo",
        "PartRev",
        "CustomerDescription",
        "DefectCode",
        "QtyReturned",
        "QtySuspectAtCustomer",
        "Severity",
        "ContainmentDue",
        "Response8DDue",
        "Plant",
        "SuggestedNcrTitle",
    ]
    ws = wb.add_worksheet("Complaints")
    ws.write_row(0, 0, cols, head)
    widths = [14, 17, 10, 14, 10, 15, 8, 60, 11, 12, 14, 10, 17, 14, 8, 50]
    for i, wdt in enumerate(widths):
        ws.set_column(i, i, wdt)
    for r, c in enumerate(cases, start=1):
        ws.write_row(
            r,
            0,
            [
                c["no"],
                c["received"],
                "OEM-A",
                c["cust_plant"],
                "BRK-220",
                "OA-77120-C",
                "C",
                c["words"],
                c["code"],
                len(c["serials"]),
                c["at_cust"],
                c["severity"],
                c["d3_due"],
                c["d8_due"],
                "MNS",
                c["title"],
            ],
            wrap,
        )
    ws.freeze_panes(1, 0)

    ws = wb.add_worksheet("ReturnedParts")
    ws.write_row(0, 0, ["ComplaintNo", "SerialNo", "Condition", "FoundAt"], head)
    ws.set_column(0, 0, 14)
    ws.set_column(1, 1, 22)
    ws.set_column(2, 2, 50)
    ws.set_column(3, 3, 22)
    r = 1
    for c in cases:
        for s, cond in zip(c["serials"], c["conditions"], strict=True):
            ws.write_row(r, 0, [c["no"], s, cond, c["found_at"]])
            r += 1
    ws.freeze_panes(1, 0)

    ws = wb.add_worksheet("Expected")
    ecols = [
        "ComplaintNo",
        "Step 3 result",
        "Suggested suspect range",
        "From serial",
        "To serial",
        "From",
        "To",
        "Parts",
        "Out of limit",
        "Caught in house (same defect)",
        "Where now",
        "True cause (for the 8D)",
        "Must NOT be blamed",
        "Longer candidates the trace also shows",
    ]
    ws.write_row(0, 0, ecols, head)
    for i, wdt in enumerate([14, 36, 26, 20, 20, 19, 19, 8, 10, 12, 34, 60, 60, 60]):
        ws.set_column(i, i, wdt)
    for r, c in enumerate(cases, start=1):
        e = c.get("expected") or {}
        ws.write_row(
            r,
            0,
            [
                c["no"],
                c["step3"],
                e.get("suggested_run", "-"),
                e.get("first_serial", "-"),
                e.get("last_serial", "-"),
                e.get("from", "-"),
                e.get("to", "-"),
                e.get("parts", "-"),
                e.get("out_of_limit", "-"),
                e.get("caught_in_house", "-"),
                ", ".join(f"{k} {v}" for k, v in e.get("locations", {}).items()) or "-",
                c["cause"],
                c["not_cause"],
                "; ".join(e.get("other_candidates_longer", [])) or "-",
            ],
            wrap,
        )
    ws.freeze_panes(1, 1)

    ws = wb.add_worksheet("PlantFiles")
    ws.write_row(
        0,
        0,
        [
            "File",
            "Covers",
            "Parts",
            "Serials",
            "Exported",
            "Rows by sheet",
            "What happened that week",
        ],
        head,
    )
    for i, wdt in enumerate([26, 26, 8, 40, 17, 60, 80]):
        ws.set_column(i, i, wdt)
    ws.write_row(
        1,
        0,
        [
            "line3_mes_week47_fixed.xlsx",
            "14-21 Nov 2026",
            9840,
            "BRK220-L3-0039218 to 0049057",
            "07-12-2026 10:30",
            "from demo_brk220",
            "Die T-42 after regrind: cracks (NCR-MNS-2026-014, the main demo)",
        ],
        wrap,
    )
    for r, m in enumerate(weeks_meta, start=2):
        ws.write_row(
            r,
            0,
            [
                m["file"],
                m["covers"],
                m["parts"],
                m["serials"],
                m["exported"],
                m["rows"],
                m["story"],
            ],
            wrap,
        )
    wb.close()


def main() -> None:
    sc = tomllib.loads((DEMO / "scenario.toml").read_text())
    sc["crew"]["ST30"] = [
        "OP07",
        "OP12",
        "OP33",
    ]  # CAPA of NCR-014: certified OP33 checks ST30 on C shift
    sc["crew"]["ST20"] = ["OP14", "OP18", "OP29"]
    out = HERE / "out"
    out.mkdir(exist_ok=True)
    state = dict(START_STATE)
    first, num = FIRST_SERIAL, FIRST_DSP
    weeks, metas, wmeta = [], [], []
    for spec in WEEKS:
        r = rng_for(SEED, spec["name"])
        w = build_week(sc, spec, first, state, r)
        meta = plant_defects(spec, w, r)
        num = dispatch(spec, w, r, num)
        meta["returned"] = pick_returned(spec, w, meta, r)
        weeks.append(w)
        metas.append(meta)
        first = int(w.serials[-1]) + 1
    for spec, w, meta in zip(WEEKS, weeks, metas, strict=True):
        counts = write_week(sc, spec, w, meta, out / spec["file"])
        wmeta.append(
            {
                "file": spec["file"],
                "covers": f"{to_dt(sec(spec['start'])):%d %b} - {to_dt(sec(spec['end'])):%d %b %Y}",
                "parts": len(w.serials),
                "serials": f"{PRE}{w.serials[0]:07d} to {w.serials[-1]:07d}",
                "exported": fmt(sec(spec["export"]), False),
                "rows": ", ".join(f"{k} {v:,}" for k, v in counts.items())
                + f" = {sum(counts.values()):,}",
                "counts": counts,
                "story": {
                    "week48": "Normal running on T-41 after T-42 was pulled; OP33 (certified) now checks ST30 on C shift; a few scratches.",
                    "week49": "2 Dec 14:45 blank die B-07 refitted without its regrind; ST10 force climbs to 340+ kN; burrs until B-07 is pulled 4 Dec 16:30.",
                    "week50": "8 Dec 14:20 clinch-nut lot CL-3129 (SUP-N02) loaded: undersize threads; lab audit fails 10 Dec 10:28; lot swapped 11:05.",
                }[spec["name"]],
            }
        )

    w48, w49, w50 = weeks
    ser = lambda w, i: f"{PRE}{w.serials[i]:07d}"  # noqa: E731
    # scratch complaint on week 48: 4 scratched parts from 3 different days, typed messily
    sc_idx = sorted(
        i for i in range(len(w48.serials)) if w48.loc[i] == "CUST" and w48.qc[i] == "OK"
    )
    pick48 = [sc_idx[int(p)] for p in np.linspace(len(sc_idx) * 0.08, len(sc_idx) * 0.85, 4)]
    messy = [
        ser(w48, pick48[0]).lower(),
        " " + ser(w48, pick48[1]) + " ",
        ser(w48, pick48[2]),
        ser(w48, pick48[3]).replace("BRK220", "brk220"),
    ]
    lab_fail = {int(w50.serials[metas[2]["lab_fail_idx"]])}

    def ret_serials(w, meta):
        return [int(w.serials[i]) for i in meta["returned"]]

    cases = [
        {
            "no": "CC-2026-118",
            "received": "02-12-2026 16:40",
            "cust_plant": "OEM-A Pune",
            "code": "CRK-01",
            "words": "14 brackets cracked at the bend found at our body shop line. Parts from DSP-8853/8854. Please contain and send 8D by 10 Dec.",
            "serials": [
                f"{PRE}{s:07d}"
                for s in [
                    47815,
                    47833,
                    47851,
                    47878,
                    47902,
                    47940,
                    47966,
                    48011,
                    48047,
                    48085,
                    48120,
                    48173,
                    48297,
                    48341,
                ]
            ],
            "conditions": ["crack at bend, visible"] * 14,
            "found_at": "OEM-A body shop, station B12",
            "at_cust": 525,
            "severity": "Major",
            "d3_due": "03-12-2026 16:40",
            "d8_due": "10-12-2026",
            "title": "Cracks at the ST20 bend on BRK-220 (OEM-A CC-2026-118)",
            "tests": "The main demo (already the NCR-MNS-2026-014 story). Needs week 47 loaded.",
            "step3": "All 14 found",
            "expected": {
                "suggested_run": "tool ST20 = T-42",
                "first_serial": f"{PRE}0047812",
                "last_serial": f"{PRE}0049057",
                "from": "20-11-2026 21:55:07",
                "to": "21-11-2026 21:55:30",
                "parts": 1246,
                "out_of_limit": 529,
                "caught_in_house": 161,
                "locations": {"CUST": 525, "WH-2": 448, "FG-07": 112, "SCRAP": 161},
            },
            "cause": "Occurrence: die T-42 regrind left bend radius R1.6 (CHG-L3-2026-0412) -> ST20 force above 195 kN. Escape: OP29 checked ST30 with an expired crack cert.",
            "not_cause": "Coil ML-8815, ST30 punch refit 20 Nov, ST10 slug alarm 17 Nov, nut lots, 'night shift' as such.",
        },
        {
            "no": "CC-2026-129",
            "received": "04-12-2026 11:15",
            "cust_plant": "OEM-A Pune",
            "code": "SCR-02",
            "words": "4 brackets with long scratch on visible face, rejected at paint inspection. Labels attached (handwritten serials typed by our clerk).",
            "serials": messy,
            "conditions": ["scratch 25 mm on face"] * 4,
            "found_at": "OEM-A paint shop inspection",
            "at_cust": None,
            "severity": "Minor",
            "d3_due": "05-12-2026 11:15",
            "d8_due": "14-12-2026",
            "title": "Scratches on BRK-220 face (OEM-A CC-2026-129)",
            "tests": "Messy serials (lower case, spaces) must be cleaned up and found. The data has NO single clear cause: parts are 3 days apart, so the trace offers only long runs. The QE should not contain a whole week on this; Ingrid expects 'no clear range, handle by inspection'.",
            "step3": "All 4 found after clean-up",
            "expected": None,
            "cause": "Not in the MES data (handling damage). Expected: no tight suspect range; QE decides containment by inspection, not by range.",
            "not_cause": "Any tool or lot run the trace offers: they are days long and hold every part of the week.",
        },
        {
            "no": "CC-2026-133",
            "received": "10-12-2026 09:05",
            "cust_plant": "OEM-A Chakan",
            "code": "BUR-04",
            "words": "Sharp burr on blank edge of BRK-220. Operator cut glove during assembly (no injury). 9 parts returned, safety concern, need containment today.",
            "serials": [ser(w49, i) for i in metas[1]["returned"]],
            "conditions": ["sharp burr on outer edge, 0.3-0.5 mm"] * 9,
            "found_at": "OEM-A Chakan, sub-assembly cell 4",
            "at_cust": None,
            "severity": "Major (safety)",
            "d3_due": "10-12-2026 21:05",
            "d8_due": "20-12-2026",
            "title": "Burrs on BRK-220 blank edge (OEM-A CC-2026-133)",
            "tests": "Tool-wear cause at ST10: the trace should suggest the B-07 run (2 Dec 14:45 to 4 Dec 16:30) with many parts above the 340 kN ST10 limit. Needs week 49.",
            "step3": "All 9 found",
            "cause": "Blank die B-07 refitted 2 Dec without its regrind (toolroom tag mix-up): dull cutting edge -> ST10 force rising to 340+ kN -> burrs. Escape: ST30 visual check is set up for cracks, not burrs.",
            "not_cause": "Coil ML-8826 -> ML-8831 change 3 Dec (both sides burr), nut lots CL-3118/CL-3121, ST30 punch refit 1 Dec (before the window).",
        },
        {
            "no": "CC-2026-135",
            "received": "12-12-2026 18:30",
            "cust_plant": "OEM-A Chakan",
            "code": "DIM-03",
            "words": "M8 bolt does not start in the clinch nut on 6 brackets (line stop 25 min). Thread looks small. Suspect nut problem.",
            "serials": [ser(w50, i) for i in metas[2]["returned"]],
            "conditions": ["M8 bolt will not start, GO gauge NG"] * 6,
            "found_at": "OEM-A Chakan, final assembly",
            "at_cust": None,
            "severity": "Major (line stop)",
            "d3_due": "13-12-2026 18:30",
            "d8_due": "22-12-2026",
            "title": "Clinch-nut thread undersize on BRK-220 (OEM-A CC-2026-135)",
            "tests": "Supplier material cause: the trace should suggest the NUT lot CL-3129 run (this time the lot IS the cause, unlike ML-8815 in NCR-014). Needs week 50.",
            "step3": "All 6 found",
            "cause": "Clinch-nut lot CL-3129 from SUP-N02 with undersize threads (lab audit 10 Dec 10:28 failed the M8 GO gauge). Escape: thread was not on the lab audit plan before 10 Dec; no incoming check of nut threads.",
            "not_cause": "ST30 punch change P-3 -> P-4 on 8 Dec 13:00 (1 h before the lot, and its run is longer); coil change 9 Dec; ST30 press force (normal).",
        },
        {
            "no": "CC-2026-136",
            "received": "13-12-2026 07:45",
            "cust_plant": "OEM-A Pune",
            "code": "CRK-01",
            "words": "3 brackets cracked. Serials read from labels by phone, please check.",
            "serials": [
                ser(w50, len(w50.serials) // 2),
                f"{PRE}005123",
                f"{PRE}{int(w50.serials[-1]) + 400:07d}",
            ],
            "conditions": ["crack at bend"] * 3,
            "found_at": "OEM-A Pune incoming",
            "at_cust": None,
            "severity": "Minor",
            "d3_due": "14-12-2026 07:45",
            "d8_due": "23-12-2026",
            "title": "Cracks reported by phone (OEM-A CC-2026-136)",
            "tests": "Bad serials: one is fine, one has a digit missing (16 characters), one has not been made yet. Step 3 must block Continue and say which are not in the plant data. Use Save as draft.",
            "step3": "1 found, 2 not in plant data (Continue blocked)",
            "expected": None,
            "cause": "No investigation yet: go back to the customer for correct labels.",
            "not_cause": "-",
        },
    ]
    # expected trace numbers, computed from the generated data
    cases[2]["expected"] = expected(
        weeks, sc, WEEKS, ret_serials(w49, metas[1]), "BUR-04", lab_fail
    )
    cases[3]["expected"] = expected(
        weeks, sc, WEEKS, ret_serials(w50, metas[2]), "DIM-03", lab_fail
    )
    e48 = expected(
        weeks, sc, WEEKS, [int(w48.serials[i]) for i in pick48], "SCR-02", lab_fail, strict=False
    )
    cases[1]["at_cust"] = None
    for c in cases[2:4]:
        c["at_cust"] = c["expected"]["locations"].get("CUST", 0)
    assert cases[2]["expected"]["suggested_run"] == "tool ST10 = B-07", cases[2]["expected"]
    assert cases[3]["expected"]["suggested_run"] == "lot NUT = CL-3129", cases[3]["expected"]

    complaints_workbook(out / "customer_complaints_dec2026.xlsx", cases, wmeta)

    key = {
        "note": "All data is fake. Expected trace = shortest unbroken tool or lot run holding every returned serial (investigation/service.py rule).",
        "load_order": ["../demo_brk220/out/line3_mes_week47_fixed.xlsx"]
        + [s["file"] for s in WEEKS],
        "weeks": [{k: v for k, v in m.items() if k != "rows"} for m in wmeta],
        "complaints": [
            {k: c[k] for k in ("no", "code", "serials", "step3", "expected", "cause", "not_cause")}
            for c in cases
        ],
        "cc129_shortest_run_for_reference": e48,
        "burr_caught_by_shift": metas[1]["caught"],
    }
    (out / "answer_key.json").write_text(json.dumps(key, indent=2, default=str) + "\n")
    for p in sorted(out.glob("*")):
        print(
            f"{p.name:38s} {p.stat().st_size / 1e6:6.2f} MB  sha256 {hashlib.sha256(p.read_bytes()).hexdigest()[:12]}"
        )
    for c in cases:
        print(c["no"], json.dumps(c.get("expected"), default=str)[:400])


if __name__ == "__main__":
    main()
