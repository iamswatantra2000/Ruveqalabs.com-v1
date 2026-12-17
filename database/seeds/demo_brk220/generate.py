# ruff: noqa: E501  (data literals)
"""Generate the BRK-220 demo plant (fake MES data) from scenario.toml.

Deterministic: one seeded numpy Generator per table, fixed workbook properties, no clock reads,
no network. Same scenario + same code -> same bytes (see checksums.txt).

Run from backend/:
    uv run --group seed python ../database/seeds/demo_brk220/generate.py
    uv run --group seed python ../database/seeds/demo_brk220/generate.py --verify   # regenerate to a temp dir, compare checksums
"""

from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import json
import shutil
import tempfile
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import xlsxwriter

HERE = Path(__file__).resolve().parent
EPOCH = dt.datetime(2026, 8, 1)  # all times are int seconds since this (plant local time)
STATIONS = ["ST10", "ST20", "ST30", "ST40"]
SHIFT_LETTERS = "ABC"


# ---------------------------------------------------------------- helpers
def sec(s: str) -> int:
    return int((dt.datetime.fromisoformat(s) - EPOCH).total_seconds())


def to_dt(t: int) -> dt.datetime:
    return EPOCH + dt.timedelta(seconds=int(t))


def fmt(t: int, seconds: bool = True) -> str:
    return to_dt(t).strftime("%d-%m-%Y %H:%M:%S" if seconds else "%d-%m-%Y %H:%M")


def fmt_date(t: int) -> str:
    return to_dt(t).strftime("%d-%m-%Y")


def iso(t: int, tz: str) -> str:
    return to_dt(t).strftime("%Y-%m-%dT%H:%M:%S") + tz


def rng_for(seed: int, name: str) -> np.random.Generator:
    h = int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big")
    return np.random.Generator(np.random.PCG64([seed, h]))


def serial_str(prefix: str, n: int) -> str:
    return f"{prefix}{n:07d}"


def clock_shift(t: int) -> int:
    h = to_dt(t).hour
    return 0 if 6 <= h < 14 else (1 if 14 <= h < 22 else 2)


# ---------------------------------------------------------------- calendar
def running_intervals(
    sc: dict, a: int, b: int, stops: list[tuple[int, int]]
) -> list[tuple[int, int]]:
    """Seconds when the line can make parts within [a, b): shifts minus breaks, closures and stops."""
    cal = sc["calendar"]
    closed = [(sec(x), sec(y)) for x, y in cal["closed"]]
    day0 = to_dt(a).replace(hour=0, minute=0, second=0) - dt.timedelta(days=1)
    out: list[tuple[int, int]] = []
    d = day0
    while d <= to_dt(b):
        for i, hhmm in enumerate(cal["shift_starts"]):
            hh, mm = map(int, hhmm.split(":"))
            s = d.replace(hour=hh, minute=mm)
            wd = s.weekday()  # Mon=0
            runs = wd <= 4 or (wd == 5 and i < 2)
            st = int((s - EPOCH).total_seconds())
            if not runs or any(c0 <= st < c1 for c0, c1 in closed):
                continue
            cur = st
            for off, length in cal["breaks_min"]:
                out.append((cur, st + off * 60))
                cur = st + (off + length) * 60
            out.append((cur, st + 8 * 3600))
        d += dt.timedelta(days=1)
    # clip and subtract stops
    res = []
    for s, e in out:
        s, e = max(s, a), min(e, b)
        if e <= s:
            continue
        pieces = [(s, e)]
        for x, y in stops:
            nxt = []
            for p, q in pieces:
                if y <= p or x >= q:
                    nxt.append((p, q))
                else:
                    if p < x:
                        nxt.append((p, x))
                    if y < q:
                        nxt.append((y, q))
            pieces = nxt
        res.extend(pieces)
    return sorted(res)


def place(
    n: int, iv: list[tuple[int, int]], pin_first: bool, pin_last: bool, rng: np.random.Generator
) -> np.ndarray:
    """Place n parts in running time; first/last pinned to interval edges when asked."""
    starts = np.array([s for s, _ in iv], dtype=np.float64)
    lens = np.array([e - s for s, e in iv], dtype=np.float64)
    total = lens.sum()
    ngaps = n - 1 + (0 if pin_first else 1) + (0 if pin_last else 1)
    g = rng.gamma(6.0, 1.0, size=ngaps)
    micro = rng.random(ngaps) < 0.012
    g[micro] *= rng.uniform(4, 12, size=micro.sum())
    g = g / g.sum() * total
    c = np.cumsum(g)
    pos = np.concatenate([[0.0], c[: n - 1]]) if pin_first else c[:n]
    if pin_last:
        pos[-1] = total
    cum_end = np.cumsum(lens)
    cum_start = cum_end - lens
    idx = np.clip(np.searchsorted(cum_end, pos, side="left"), 0, len(iv) - 1)
    wall = np.floor(starts[idx] + (pos - cum_start[idx])).astype(np.int64)
    for i in range(1, n):  # strictly increasing
        if wall[i] <= wall[i - 1]:
            wall[i] = wall[i - 1] + 1
    return wall


# ---------------------------------------------------------------- the data model in memory
@dataclass
class Week:
    name: str
    serials: np.ndarray
    t20: np.ndarray
    crew: np.ndarray  # 0/1/2 = A/B/C crew
    dies: dict[str, list[str]]
    force: dict[str, np.ndarray]
    qc: list[str]  # ST30 result text per part
    rev: list[str] = field(default_factory=list)
    coil: list[str] = field(default_factory=list)
    nut: list[str] = field(default_factory=list)
    status: list[str] = field(default_factory=list)
    disp: list[str] = field(default_factory=list)
    disp_date: list[str] = field(default_factory=list)
    loc: list[str] = field(default_factory=list)
    lab_idx: np.ndarray = field(default_factory=lambda: np.array([], dtype=np.int64))
    tool_rows: list[list] = field(default_factory=list)
    supplier_pad: np.ndarray = field(default_factory=lambda: np.array([], dtype=bool))


def warmup(t20: np.ndarray) -> np.ndarray:
    """+2 kN on the first ~10 parts after a gap of more than 20 minutes, fading out."""
    add = np.zeros(len(t20))
    gaps = np.where(np.diff(t20) > 1200)[0] + 1
    for g in np.concatenate([[0], gaps]):
        k = np.arange(10)
        j = g + k
        j = j[j < len(t20)]
        add[j] += 2.0 * (1 - k[: len(j)] / 10)
    return add


def station_forces(
    sc: dict, t20: np.ndarray, rng: np.random.Generator, st20: np.ndarray
) -> dict[str, np.ndarray]:
    st = sc["stations"]
    n = len(t20)
    f = {"ST20": st20}
    for s in ("ST10", "ST30", "ST40"):
        v = rng.normal(st[s]["mean"], st[s]["sd"], n)
        v = np.clip(v, st[s]["lsl"] + 2 * st[s]["sd"] * 0.5, st[s]["usl"] - st[s]["sd"])
        f[s] = np.round(v, 2 if s == "ST40" else 1)
    return f


def crack_text(sc: dict, t: int) -> str:
    return "cracked" if t >= sec(sc["defect"]["qc_text_from"]) else "CRK-01"


# ---------------------------------------------------------------- history weeks
def build_history(sc: dict) -> list[Week]:
    seed, h = sc["seed"], sc["history"]
    w0, w1 = h["weeks"]
    t42 = [(sec(a), sec(b)) for a, b in h["t42_runs"]]
    first_start = sec(h["first_week_start"])
    raw = []
    for w in range(w0, w1 + 1):
        r = rng_for(seed, f"history-{w}")
        a = first_start + (w - w0) * 7 * 86400
        b = a + 7 * 86400
        # weekly stops: ST10 refit Mon 06:20, ST30 punch Wed 14:35, T-41/T-42 swaps
        mon = a + 2 * 86400  # Sat + 2 days
        stops = [
            (mon + 20 * 60, mon + 45 * 60),
            (mon + 2 * 86400 + 8 * 3600 + 35 * 60, mon + 2 * 86400 + 8 * 3600 + 50 * 60),
        ]
        iv = running_intervals(sc, a, b, stops)
        hours = sum(e - s for s, e in iv) / 3600
        n = int(round(hours * h["rate_per_h"] * r.uniform(0.97, 1.03)))
        t20 = place(n, iv, False, False, r)
        raw.append((w, a, b, mon, t20, r))
    # Rev C restarted the label series at 0000001; older rev B parts carry a 1,0xx,xxx series.
    total = sum(len(x[4]) for x in raw)
    revc = sc["week47"]["first_serial"] - 1  # rev C parts made before week 47
    allser = np.arange(sc["week47"]["first_serial"] - total, sc["week47"]["first_serial"])
    revb = allser < 1
    allser = np.where(revb, h["rev_b_last_serial"] + allser, allser)
    assert revc < total
    weeks = []
    k0 = 0
    for w, a, b, mon, t20, r in raw:
        n = len(t20)
        serials = allser[k0 : k0 + n]
        isb = revb[k0 : k0 + n]
        k0 += n
        crew = np.array([clock_shift(t) for t in t20])
        in42 = np.zeros(n, dtype=bool)
        for x, y in t42:
            in42 |= (t20 >= x) & (t20 < y)
        st20 = np.where(
            in42,
            r.normal(h["t42_mean"], h["t42_sd"], n),
            r.normal(sc["stations"]["ST20"]["mean"], sc["stations"]["ST20"]["sd"], n),
        )
        st20 = np.round(np.minimum(st20 + warmup(t20), 193.8), 1)
        force = station_forces(sc, t20, r, st20)
        b10 = "B-07" if w % 2 == 0 else "B-06"
        dies = {
            "ST10": [b10] * n,
            "ST20": ["T-42" if x else "T-41" for x in in42],
            "ST30": ["P-3"] * n,
            "ST40": ["M-1"] * n,
        }
        qc = ["OK"] * n
        k = r.poisson(n * h["background_ppm"] * 1e-6)
        for i in r.choice(n, size=k, replace=False):
            qc[i] = crack_text(sc, int(t20[i]))
        for i in r.choice(n, size=r.poisson(2), replace=False):
            if qc[i] == "OK":
                qc[i] = "SCR-02"
        for i in r.choice(n, size=r.poisson(10), replace=False):
            if qc[i] == "OK":
                qc[i] = "DIM-03"
        wk = Week(f"week{w}", serials, t20, crew, dies, force, qc)
        wk.rev = ["B" if x else sc["part_rev"] for x in isb]
        wk.lab_idx = np.linspace(5, n - 5, n // 135).astype(np.int64)
        prev = "B-06" if w % 2 == 0 else "B-07"
        rows = [
            [
                "ST10",
                prev,
                b10,
                mon + 20 * 60,
                mon + 45 * 60,
                "OP21",
                "Planned swap",
                int(r.integers(150000, 260000)),
            ],
            [
                "ST30",
                "P-3",
                "P-3",
                mon + 2 * 86400 + 8 * 3600 + 35 * 60,
                mon + 2 * 86400 + 8 * 3600 + 50 * 60,
                "OP12",
                "Punch worn, replaced",
                int(r.integers(80000, 120000)),
            ],
        ]
        for x, y in t42:
            if a <= x < b:
                rows.append(
                    ["ST20", "T-41", "T-42", x, x + 15 * 60, "OP14", "Planned PM swap", 301550]
                )
            if a <= y < b:
                rows.append(
                    ["ST20", "T-42", "T-41", y, y + 15 * 60, "OP14", "Planned PM swap", 412040]
                )
        wk.tool_rows = sorted(rows, key=lambda x: x[3])
        weeks.append(wk)
    return weeks


# ---------------------------------------------------------------- week 47 (the planted defect)
def build_week47(sc: dict) -> tuple[Week, dict]:
    seed, w47, d = sc["seed"], sc["week47"], sc["defect"]
    r = rng_for(seed, "week47-time")
    stops = [(sec(a), sec(b)) for a, b, *_ in w47["stops"]]
    parts = []
    for a, b, s0, s1, pf, pl in w47["segments"]:
        iv = running_intervals(sc, sec(a), sec(b), stops)
        parts.append(place(s1 - s0 + 1, iv, pf, pl, r))
    t20 = np.concatenate(parts)
    serials = np.arange(w47["first_serial"], w47["last_serial"] + 1)
    assert len(serials) == len(t20) == 9840
    n = len(t20)
    change = sec(d["change_ts"])
    win = (serials >= d["first_suspect"]) & (serials <= d["last_suspect"])
    crew = np.array([clock_shift(t) for t in t20])
    crew[win & (t20 < change + 300)] = 2  # OP29's C crew starts the T-42 run at handover

    # ST20 force
    rf = rng_for(seed, "week47-force")
    st = sc["stations"]["ST20"]
    pre = np.round(np.minimum(rf.normal(st["mean"], st["sd"], n) + warmup(t20), 193.8), 1)
    frac = (t20 - change) / max(1, t20[win].max() - change)
    post = (
        d["t42_mean_start"]
        + d["t42_drift"] * frac
        + rf.normal(0, d["t42_sd"], n)
        + warmup(t20) * 0.5
    )
    st20 = np.where(win, np.round(post, 1), pre)
    widx = np.where(win)[0]
    first = widx[0]
    st20[first] = d["first_force"]
    ret = np.array([np.searchsorted(serials, s) for s in d["returned"]])
    for i in ret:
        if st20[i] <= 195.0:
            st20[i] = round(195.6 + abs(rf.normal(0, 1.6)), 1)
    protected = set(ret.tolist()) | {int(first)}
    above = st20[widx] > 195.0
    diff = int(above.sum()) - d["above_usl"]
    if diff > 0:
        cand = [
            i
            for i in widx[np.argsort(st20[widx], kind="stable")]
            if st20[i] > 195.0 and i not in protected
        ][:diff]
        for i in cand:
            st20[i] = round(194.9 - rf.uniform(0, 1.2), 1)
    elif diff < 0:
        cand = [
            i
            for i in widx[np.argsort(-st20[widx], kind="stable")]
            if st20[i] <= 195.0 and i not in protected
        ][:-diff]
        for i in cand:
            st20[i] = round(195.1 + rf.uniform(0, 1.2), 1)
    force = station_forces(sc, t20, rng_for(seed, "week47-other-forces"), st20)
    for ts, v in w47["st10_spikes"]:
        force["ST10"][int(np.argmin(np.abs(t20 - sec(ts))))] = v

    # dies
    dies = {
        "ST10": ["B-07" if t < sec("2026-11-19T07:05:00") else "B-08" for t in t20],
        "ST20": ["T-42" if w else "T-41" for w in win],
        "ST30": ["P-3"] * n,
        "ST40": ["M-1"] * n,
    }

    # QC: cracks caught in the window, returned parts pass ST30, background, scratches, dimension
    rq = rng_for(seed, "week47-qc")
    qc = ["OK"] * n
    caught_idx: dict[str, list[int]] = {}
    for letter, k in d["caught"].items():
        ci = SHIFT_LETTERS.index(letter)
        cand = np.array([i for i in widx if crew[i] == ci and i not in protected])
        w = 1 / (1 + np.exp(-(st20[cand] - 192.0) / 2.0))
        pick = rq.choice(cand, size=k, replace=False, p=w / w.sum())
        caught_idx[letter] = sorted(int(i) for i in pick)
        for i in pick:
            qc[i] = "cracked"
    bg = []
    for ts in d["background_cracks"]:
        i = int(np.argmin(np.abs(t20 - sec(ts))))
        qc[i] = crack_text(sc, int(t20[i]))
        bg.append(i)
    s17 = np.where((t20 >= sec("2026-11-17T06:00:00")) & (t20 < sec("2026-11-19T06:00:00")))[0]
    for i in rq.choice(s17, size=d["scratches"], replace=False):
        qc[i] = "SCR-02"
    free = np.array([i for i in range(n) if not win[i] and qc[i] == "OK"])
    for i in rq.choice(free, size=d["dim_ng"], replace=False):
        qc[i] = "DIM-03"

    wk = Week("week47", serials, t20, crew, dies, force, qc)
    wk.rev = [sc["part_rev"]] * n
    wk.lab_idx = np.linspace(20, n - 20, w47["qlab_rows"]).astype(np.int64)
    wk.tool_rows = [
        [s, o, i, sec(a), sec(b), by, why, k]
        for s, o, i, a, b, by, why, k in w47["tool_changes"]["rows"]
    ]
    meta = {
        "window": win,
        "caught": caught_idx,
        "background": bg,
        "returned_idx": ret.tolist(),
        "stops": w47["stops"],
    }
    return wk, meta


# ---------------------------------------------------------------- genealogy, status, dispatch (across all weeks)
def finish(sc: dict, weeks: list[Week], meta: dict) -> None:
    seed = sc["seed"]
    rg = rng_for(seed, "genealogy")
    # sequence index = production order across all weeks (serials jump at the rev B -> C change)
    nhist = sum(len(w.serials) for w in weeks[:-1])
    seqs, k = [], 0
    for w in weeks:
        seqs.append(np.arange(k, k + len(w.serials)))
        k += len(w.serials)

    def seq_of(serial: int) -> int:  # week-47 and rev C serials are contiguous back from week 47
        return nhist + serial - sc["week47"]["first_serial"]

    # coils: history lots every ~13k parts going backwards from the first week-47 lot
    lots = [(seq_of(s), lot) for s, lot in sc["coil"]["lots"]]
    s, num = lots[0][0], int(lots[0][1].split("-")[1])
    while s > 0:
        s -= int(rg.integers(11500, 14500))
        num -= int(rg.integers(2, 5))
        lots.insert(0, (s, f"ML-{num}"))
    lot_starts = np.array([x for x, _ in lots])
    lot_names = [x for _, x in lots]
    nut = [(sec(t), lot) for t, lot in sc["nut"]["changes"]]
    t0 = weeks[0].t20[0]
    nt, nnum = nut[0][0], int(nut[0][1].split("-")[1])
    while nt > t0:
        nt -= int(rg.integers(2, 4)) * 86400 + int(rg.integers(0, 86400))
        nnum -= int(rg.integers(1, 3))
        nut.insert(0, (nt, f"CL-{nnum}"))
    nut_t = np.array([x for x, _ in nut])
    for w, q in zip(weeks, seqs, strict=True):
        w.coil = [lot_names[max(0, i)] for i in np.searchsorted(lot_starts, q, side="right") - 1]
        w.nut = [nut[i][1] for i in np.searchsorted(nut_t, w.t20 + 150, side="right") - 1]
        w.status = ["OK" if q == "OK" else "NG" for q in w.qc]
        w.supplier_pad = rg.random(len(w.serials)) < 0.03

    # dispatch: oldest first; suspects split CUST / WH-2 / FG-07 as pinned
    d = sc["defect"]
    rd = rng_for(seed, "dispatch")
    for w in weeks:
        n = len(w.serials)
        w.disp, w.disp_date, w.loc = (
            [""] * n,
            [""] * n,
            ["SCRAP" if s == "NG" else "" for s in w.status],
        )
    pre_chunks: list[list[tuple[Week, int]]] = []
    cur: list[tuple[Week, int]] = []
    size = int(rd.integers(420, 521))
    suspects: list[tuple[Week, int]] = []
    for w in weeks:
        for i in range(len(w.serials)):
            if w.status[i] != "OK":
                continue
            if d["first_suspect"] <= w.serials[i] <= d["last_suspect"]:
                suspects.append((w, i))
                continue
            cur.append((w, i))
            if len(cur) == size:
                pre_chunks.append(cur)
                cur, size = [], int(rd.integers(420, 521))
    if cur:
        pre_chunks.append(cur)
    num = 8852 - len(pre_chunks)
    for ch in pre_chunks:
        w, i = ch[-1]
        day = to_dt(int(w.t20[i])).date() + dt.timedelta(days=1)
        if day.weekday() == 6:
            day += dt.timedelta(days=1)
        for w2, j in ch:
            w2.disp[j], w2.disp_date[j], w2.loc[j] = f"DSP-{num}", day.strftime("%d-%m-%Y"), "CUST"
        num += 1
    assert len(suspects) == sum(d["locations"].values()), len(suspects)
    plan = [
        ("CUST", [180, 175, 170], ["23-11-2026", "24-11-2026", "25-11-2026"]),
        ("WH-2", [230, 218], ["26-11-2026", "27-11-2026"]),
    ]
    k = 0
    for loc, sizes, dates in plan:
        assert sum(sizes) == d["locations"][loc]
        for sz, day in zip(sizes, dates, strict=True):
            for w, i in suspects[k : k + sz]:
                w.disp[i], w.disp_date[i], w.loc[i] = f"DSP-{num}", day, loc
            k += sz
            num += 1
    for w, i in suspects[k:]:
        w.loc[i] = "FG-07"


# ---------------------------------------------------------------- writers
def new_wb(path: Path, sc: dict) -> xlsxwriter.Workbook:
    wb = xlsxwriter.Workbook(str(path), {"constant_memory": True, "strings_to_numbers": False})
    created = dt.datetime.fromisoformat(sc["created"])
    wb.set_properties(
        {
            "title": path.stem,
            "author": "Line 3 MES export",
            "company": "Demo Brackets (fake)",
            "created": created,
        }
    )
    return wb


def write_sheet(wb, name: str, header: list[str], rows) -> int:
    ws = wb.add_worksheet(name)
    ws.write_row(0, 0, header)
    r = 0
    for r, row in enumerate(rows, start=1):
        for c, v in enumerate(row):
            if v is None:
                continue
            ws.write(r, c, v)
    return r


def week_rows(sc: dict, w: Week, broken: bool):
    pre, st = sc["serial_prefix"], sc["stations"]
    crew = sc["crew"]
    err = sc["errors"]
    n = len(w.serials)
    wo = [
        int(to_dt(int(t)).strftime("26%m%d")) * 10 + int(c) + 1
        for t, c in zip(w.t20, w.crew, strict=True)
    ]
    serials_rows = [
        [
            serial_str(pre, w.serials[i]),
            sc["part_no"],
            w.rev[i],
            wo[i],
            fmt(int(w.t20[i]) + st["ST10"]["offset_s"]),
            fmt(int(w.t20[i]) + st["ST40"]["offset_s"]),
            w.status[i],
            w.disp[i] or None,
            w.disp_date[i] or None,
            w.loc[i] or None,
        ]
        for i in range(n)
    ]
    press = []
    for i in range(n):
        for s in STATIONS:
            press.append(
                [
                    serial_str(pre, w.serials[i]),
                    s,
                    float(w.force[s][i]),
                    fmt(int(w.t20[i]) + st[s]["offset_s"]),
                    w.dies[s][i],
                    crew[s][w.crew[i]],
                    SHIFT_LETTERS[w.crew[i]],
                ]
            )
    gen = []
    for i in range(n):
        sup = sc["coil"]["supplier"] + (" " if w.supplier_pad[i] else "")
        gen.append(
            [
                serial_str(pre, w.serials[i]),
                "COIL",
                w.coil[i],
                sup,
                sc["coil"]["kg_per_part"],
                "kg",
                fmt(int(w.t20[i]) + st["ST10"]["offset_s"]),
            ]
        )
        gen.append(
            [
                serial_str(pre, w.serials[i]),
                "NUT",
                w.nut[i],
                sc["nut"]["supplier"],
                1,
                "pc",
                fmt(int(w.t20[i]) + st["ST30"]["offset_s"]),
            ]
        )
    tools = [
        [s, o, i_, fmt(a, False), fmt(b, False), by, why, k]
        for s, o, i_, a, b, by, why, k in w.tool_rows
    ]
    qc = []
    slow = st["ST30"]["qc_clock_slow_s"]
    remarks = {
        "cracked": "hairline at bend",
        "CRK-01": "crack at bend",
        "SCR-02": "scratch on face",
        "DIM-03": "hole pos out",
    }
    for i in range(n):
        t = int(w.t20[i]) + st["ST30"]["offset_s"] - slow
        qc.append(
            (
                t,
                [
                    serial_str(pre, w.serials[i]),
                    "ST30",
                    w.qc[i],
                    crew["ST30"][w.crew[i]],
                    fmt(t),
                    remarks.get(w.qc[i]),
                ],
            )
        )
    for i in w.lab_idx:
        t = int(w.t20[i]) + 800
        qc.append((t, [serial_str(pre, w.serials[i]), "QLAB", "OK", crew["lab"], fmt(t), None]))
    qc.sort(key=lambda x: x[0])
    qc_rows = [r for _, r in qc]
    if broken:
        press[err["bad_date_row"] - 2][3] = err["bad_date_value"]
        a, b = err["empty_force_rows"]
        for r in range(a, b + 1):
            press[r - 2][2] = None
        g = gen[err["short_serial_row"] - 2]
        g[0] = g[0][:-1]
    return serials_rows, press, gen, tools, qc_rows


SHEETS = [
    (
        "Serials",
        [
            "SerialNo",
            "PartNo",
            "PartRev",
            "WO",
            "StartTS",
            "EndTS",
            "Status",
            "DispNo",
            "DispDate",
            "Loc",
        ],
    ),
    ("PressLog", ["SerialNo", "Station", "Force_kN", "TS", "DieID", "Opr", "Shift"]),
    ("Genealogy", ["SerialNo", "CompType", "LotNo", "Supplier", "Qty", "UoM", "TS"]),
    ("ToolChanges", ["Station", "DieOut", "DieIn", "Start", "End", "By", "Reason", "Strokes"]),
    ("QC", ["SerialNo", "ChkPt", "Result", "Inspector", "TS", "Remarks"]),
]


def write_week(sc: dict, w: Week, path: Path, broken: bool) -> dict[str, int]:
    data = week_rows(sc, w, broken)
    wb = new_wb(path, sc)
    counts = {}
    for (name, header), rows in zip(SHEETS, data, strict=True):
        counts[name] = write_sheet(wb, name, header, rows)
    wb.close()
    return counts


def write_csv(path: Path, header: list[str], rows, delimiter: str = ",") -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f, delimiter=delimiter, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def write_loose(sc: dict, w: Week, meta: dict, out: Path) -> dict[str, int]:
    seed, pre, tz = sc["seed"], sc["serial_prefix"], sc["tz"]
    counts = {}
    # press monitor (long format, with zone)
    r = rng_for(seed, "press-monitor")
    n = len(w.serials)
    is42 = np.array([x == "T-42" for x in w.dies["ST20"]])
    sh = np.round(np.where(is42, 412.35, 412.40) + r.normal(0, 0.02, n), 2)
    spm = np.round(r.normal(14.0, 0.3, n), 1)
    temp = np.round(34 + 3 * np.sin((w.t20 % 86400) / 86400 * 2 * np.pi) + r.normal(0, 1.0, n), 1)
    rows = []
    for i in range(n):
        s, t = serial_str(pre, w.serials[i]), iso(int(w.t20[i]), tz)
        rows += [
            [s, "shut_height_mm", f"{sh[i]:.2f}", "mm", "412.00", "412.80", t],
            [s, "spm", f"{spm[i]:.1f}", "1/min", "12.0", "16.0", t],
            [s, "die_temp_C", f"{temp[i]:.1f}", "C", "15.0", "60.0", t],
        ]
    write_csv(
        out / "L3_ST20_press_monitor_wk47.csv",
        ["Serial", "Param", "Value", "Unit", "LSL", "USL", "Timestamp"],
        rows,
    )
    counts["L3_ST20_press_monitor_wk47.csv"] = len(rows)
    # downtime and alarms (semicolon CSV, decimal comma)
    r = rng_for(seed, "downtime")
    ev = []
    for a, b, stn, typ, text in meta["stops"]:
        code = {
            "PM": "PM-10",
            "ALARM": "A-117",
            "TOOL": "TC-01",
            "QHOLD": "QH-02",
            "COIL": "CC-01",
        }[typ]
        ev.append((sec(a), sec(b), stn, typ, code, text))
    nuisance = [
        ("A-031", "Light curtain interrupted"),
        ("A-052", "Lube level low"),
        ("A-088", "Part not in position"),
        ("A-140", "Air pressure low"),
    ]
    for _ in range(168):
        i = int(r.integers(0, n))
        c, txt = nuisance[int(r.integers(0, len(nuisance)))]
        a = int(w.t20[i]) + int(r.integers(5, 40))
        ev.append(
            (a, a + int(r.integers(30, 240)), STATIONS[int(r.integers(0, 4))], "ALARM", c, txt)
        )
    ev.sort(key=lambda x: (x[0], x[4]))
    machines = {s: sc["stations"][s]["machine"] for s in STATIONS}
    rows = [
        [
            f"EV-L3-26-{40000 + k}",
            s,
            machines[s],
            typ,
            code,
            txt,
            fmt(a, False),
            fmt(b, False),
            f"{(b - a) / 60:.1f}".replace(".", ","),
        ]
        for k, (a, b, s, typ, code, txt) in enumerate(ev)
    ]
    write_csv(
        out / "L3_downtime_alarms_wk47.csv",
        ["EventNo", "Station", "Machine", "Type", "Code", "Text", "Start", "End", "DurMin"],
        rows,
        ";",
    )
    counts["L3_downtime_alarms_wk47.csv"] = len(rows)
    # change register
    chg = change_register(meta.get("revc_date"))
    wb = new_wb(out / "L3_change_register_2026.xlsx", sc)
    counts["L3_change_register_2026.xlsx"] = write_sheet(
        wb,
        "Register",
        [
            "ChgNo",
            "Date",
            "Line",
            "Station",
            "Type",
            "Description",
            "From",
            "To",
            "Reason",
            "RaisedBy",
            "ApprovedBy",
            "FirstOffOK",
        ],
        chg,
    )
    wb.close()
    # training matrix
    tm = training_matrix()
    wb = new_wb(out / "training_matrix_L3.xlsx", sc)
    counts["training_matrix_L3.xlsx"] = write_sheet(
        wb, "Matrix", ["EmpID", "Station", "Skill", "Level", "CertDate", "ValidTill", "Trainer"], tm
    )
    wb.close()
    # master data
    wb = new_wb(out / "master_L3.xlsx", sc)
    st = sc["stations"]
    m = 0
    m += write_sheet(
        wb,
        "Lines",
        ["Line", "Name", "Plant", "TimeZone"],
        [
            ["L3", "Line 3 press cell", "MNS", "Asia/Kolkata"],
            ["L1", "Line 1 die-cast", "MNS", "Asia/Kolkata"],
            ["L2", "Line 2 weld", "MNS", "Asia/Kolkata"],
        ],
    )
    m += write_sheet(
        wb,
        "Stations",
        ["Line", "Station", "Name", "Machine"],
        [["L3", s, st[s]["name"], st[s]["machine"]] for s in STATIONS],
    )
    m += write_sheet(
        wb,
        "Parts",
        ["PartNo", "Rev", "Description", "Material", "SerialPattern"],
        [
            [
                "BRK-220",
                "C",
                "Bracket, 2.0 mm HSLA, M8 clinch nut",
                "HSLA-350 coil 2.0x180",
                "BRK220-L3-#######",
            ]
        ],
    )
    m += write_sheet(
        wb,
        "DefectCodes",
        ["Code", "Name", "Category"],
        [
            ["CRK-01", "Crack", "Visual"],
            ["SCR-02", "Scratch", "Visual"],
            ["DIM-03", "Dimension", "Measured"],
            ["BUR-04", "Burr", "Visual"],
        ],
    )
    m += write_sheet(
        wb,
        "Shifts",
        ["Shift", "Start", "End", "Days"],
        [
            ["A", "06:00", "14:00", "Mon-Sat"],
            ["B", "14:00", "22:00", "Mon-Sat"],
            ["C", "22:00", "06:00", "Mon-Fri"],
        ],
    )
    m += write_sheet(
        wb,
        "Tools",
        ["ToolID", "Alias", "Station", "Type"],
        [
            ["B-06", "B06", "ST10", "blank die"],
            ["B-07", "B07", "ST10", "blank die"],
            ["B-08", "B08", "ST10", "blank die"],
            ["T-41", "T41", "ST20", "forming die"],
            ["T-42", "T42", "ST20", "forming die"],
            ["P-3", "P3", "ST30", "pierce punch"],
            ["M-1", "M1", "ST40", "marking pin"],
        ],
    )
    m += write_sheet(
        wb,
        "Materials",
        ["Type", "Supplier", "Spec", "UoM"],
        [["COIL", "SUP-S01", "HSLA-350 2.0x180", "kg"], ["NUT", "SUP-N02", "M8 clinch nut", "pc"]],
    )
    m += write_sheet(
        wb,
        "Limits",
        ["PartNo", "Station", "Parameter", "Unit", "LSL", "USL"],
        [
            ["BRK-220", s, st[s]["param"], st[s]["unit"], st[s]["lsl"], st[s]["usl"]]
            for s in STATIONS
        ],
    )
    wb.close()
    counts["master_L3.xlsx"] = m
    return counts


def change_register(revc_date: str | None) -> list[list]:
    pinned = {
        398: [
            "02-11-2026",
            "ST20",
            "Staff",
            "OP29 moves from Line 2 to Line 3 C shift (ST20 + ST30 check)",
            "Line 2",
            "Line 3 C",
            "Crew balance",
            "OP03",
            "OP01",
            None,
        ],
        405: [
            "09-11-2026",
            "ST20",
            "Tool",
            "Forming die T-42 to toolroom TR-118 for insert regrind at 412k strokes",
            "In service",
            "Toolroom",
            "PM due",
            "OP14",
            "OP01",
            None,
        ],
        409: [
            "12-11-2026",
            "ST30",
            "Process",
            "QC tablet app v4.2: crack button writes text 'cracked'",
            "v4.1",
            "v4.2",
            "IT update",
            "OP40",
            "OP02",
            None,
        ],
        412: [
            "18-11-2026",
            "ST20",
            "Tool",
            "T-42 back from toolroom, insert reground. First-off checked on dimensions only; bend radius not checked",
            "Toolroom",
            "Ready",
            "PM done",
            "OP14",
            "OP01",
            "Yes",
        ],
        414: [
            "20-11-2026",
            "ST30",
            "Tool",
            "Punch P-3 refitted after check",
            "P-3",
            "P-3",
            "Wear check",
            "OP07",
            "OP01",
            "Yes",
        ],
        418: [
            "22-11-2026",
            "ST20",
            "Tool",
            "T-42 pulled after cracks at ST30, back to toolroom; T-41 refitted",
            "T-42",
            "T-41",
            "Quality hold",
            "OP18",
            "OP01",
            "Yes",
        ],
        371: [
            "07-09-2026",
            "ST20",
            "Tool",
            "T-42 into service after PM",
            "Toolroom",
            "T-42",
            "PM done",
            "OP14",
            "OP01",
            "Yes",
        ],
        386: [
            "19-10-2026",
            "ST20",
            "Tool",
            "T-42 out, T-41 in (planned rotation)",
            "T-42",
            "T-41",
            "Rotation",
            "OP14",
            "OP01",
            "Yes",
        ],
    }
    filler = [
        (
            "Doc",
            "ST30",
            "Work instruction WI-L3-30 rev F: photo of crack zone added",
            "rev E",
            "rev F",
        ),
        ("Staff", "ST10", "OP31 joins C shift", "-", "C"),
        ("Process", "ST40", "Pack quantity per box 48 to 50", "48", "50"),
        (
            "Doc",
            "ST20",
            "Setup sheet SS-L3-20 rev C reissued (no change in values)",
            "rev C",
            "rev C",
        ),
        ("Material", "ST10", "Coil storage rack moved to bay 4", "bay 2", "bay 4"),
        ("Process", "ST30", "Lighting at crack check seat raised to 1000 lux", "750", "1000"),
        ("Staff", "ST30", "OP12 certified VIS-CRK level 3", "2", "3"),
        ("Doc", "ST10", "PFMEA L3 rev 7: slug risk updated", "rev 6", "rev 7"),
    ]
    rows, num = [], 360
    d = dt.date(2026, 8, 18)
    k = 0
    while num <= 419:
        if num in pinned:
            p = pinned[num]
            rows.append(
                [
                    f"CHG-L3-2026-{num:04d}",
                    p[0],
                    "L3",
                    p[1],
                    p[2],
                    p[3],
                    p[4],
                    p[5],
                    p[6],
                    p[7],
                    p[8],
                    p[9],
                ]
            )
        elif num % 3 == 0:
            typ, stn, desc, frm, to = filler[k % len(filler)]
            k += 1
            day = d + dt.timedelta(days=(num - 360) * 1.4)
            rows.append(
                [
                    f"CHG-L3-2026-{num:04d}",
                    day.strftime("%d-%m-%Y"),
                    "L3",
                    stn,
                    typ,
                    desc,
                    frm,
                    to,
                    "Improvement",
                    "OP03",
                    "OP01",
                    None,
                ]
            )
        num += 1
    if revc_date:
        rows.append(
            [
                "CHG-L3-2026-0380",
                revc_date,
                "L3",
                "ST40",
                "Product",
                "BRK-220 rev C released (nut position +0.5 mm); label series restarts at 0000001",
                "rev B",
                "rev C",
                "Customer ECN",
                "OP03",
                "OP01",
                "Yes",
            ]
        )
    rows.sort(key=lambda x: (dt.datetime.strptime(x[1], "%d-%m-%Y"), x[0]))
    return rows


def training_matrix() -> list[list]:
    people = {
        "OP07": [
            ("ST30", "VIS-CRK", 3, "15-03-2026", "14-03-2027"),
            ("ST30", "PRESS-OP", 2, "15-03-2026", "14-03-2027"),
        ],
        "OP12": [
            ("ST30", "VIS-CRK", 3, "20-11-2025", "19-11-2026"),
            ("ST30", "VIS-CRK", 3, "10-11-2026", "09-11-2027"),
            ("ST30", "PRESS-OP", 2, "01-06-2026", "31-05-2027"),
        ],
        "OP14": [
            ("ST20", "PRESS-OP", 3, "01-02-2026", "31-01-2027"),
            ("ST20", "DIE-SET", 3, "01-02-2026", "31-01-2027"),
        ],
        "OP18": [
            ("ST20", "PRESS-OP", 3, "12-04-2026", "11-04-2027"),
            ("ST20", "DIE-SET", 2, "12-04-2026", "11-04-2027"),
        ],
        "OP21": [
            ("ST10", "PRESS-OP", 2, "05-01-2026", "04-01-2027"),
            ("ST40", "MARK-PACK", 2, "05-01-2026", "04-01-2027"),
        ],
        "OP25": [
            ("ST10", "PRESS-OP", 2, "09-07-2026", "08-07-2027"),
            ("ST40", "MARK-PACK", 2, "09-07-2026", "08-07-2027"),
            ("STORE", "FORKLIFT", 1, "01-10-2025", "30-09-2026"),
        ],
        "OP29": [
            ("ST20", "PRESS-OP", 3, "01-06-2026", "31-05-2027"),
            ("ST20", "DIE-SET", 2, "01-03-2026", "28-02-2027"),
            ("ST30", "VIS-CRK", 2, "01-11-2025", "31-10-2026"),
            ("ST30", "PRESS-OP", 2, "01-06-2026", "31-05-2027"),
        ],
        "OP31": [
            ("ST10", "PRESS-OP", 2, "20-08-2026", "19-08-2027"),
            ("ST40", "MARK-PACK", 1, "20-08-2026", "19-08-2027"),
        ],
        "OP40": [
            ("QLAB", "DIM-AUDIT", 3, "01-01-2026", "31-12-2026"),
            ("QLAB", "CMM", 3, "01-01-2026", "31-12-2026"),
        ],
    }
    spares = [
        "OP03",
        "OP05",
        "OP09",
        "OP11",
        "OP16",
        "OP19",
        "OP22",
        "OP24",
        "OP27",
        "OP33",
        "OP35",
        "OP37",
        "OP38",
        "OP42",
        "OP44",
        "OP46",
        "OP48",
        "OP51",
        "OP53",
        "OP55",
        "OP57",
        "OP59",
        "OP61",
        "OP63",
        "OP65",
        "OP67",
        "OP69",
        "OP71",
        "OP73",
        "OP75",
    ]
    skills = [
        ("ST10", "PRESS-OP"),
        ("ST20", "PRESS-OP"),
        ("ST30", "VIS-CRK"),
        ("ST40", "MARK-PACK"),
    ]
    rows = []
    for emp, items in people.items():
        for s, sk, lv, a, b in items:
            rows.append([emp, s, sk, lv, a, b, "OP02"])
    for k, emp in enumerate(spares):
        for j in range(3):
            s, sk = skills[(k + j) % 4]
            rows.append(
                [
                    emp,
                    s,
                    sk,
                    1 + (k + j) % 3,
                    f"{1 + (k * 7 + j) % 27:02d}-{1 + (k + j) % 12:02d}-2026",
                    f"{1 + (k * 7 + j) % 27:02d}-{1 + (k + j) % 12:02d}-2027",
                    "OP02",
                ]
            )
    return rows


# ---------------------------------------------------------------- answer key + expected validation
def answer_key(sc: dict, w: Week, meta: dict) -> dict:
    pre = sc["serial_prefix"]
    win = meta["window"]
    widx = np.where(win)[0]
    f20 = w.force["ST20"]

    def S(i: int) -> str:
        return serial_str(pre, int(w.serials[i]))

    ml = [i for i in range(len(w.serials)) if w.coil[i] == "ML-8815"]
    locs: dict[str, int] = {}
    for i in widx:
        locs[w.loc[i]] = locs.get(w.loc[i], 0) + 1
    pre_t41 = f20[(~win) & (np.array(w.dies["ST20"]) == "T-41")]
    ret = meta["returned_idx"]
    return {
        "ncr": "NCR-MNS-2026-014",
        "complaint": "CC-2026-118",
        "part_no": sc["part_no"],
        "line": "L3",
        "defect_code": "CRK-01",
        "suspect_range": {
            "first": S(widx[0]),
            "last": S(widx[-1]),
            "count": int(win.sum()),
            "first_ts": fmt(int(w.t20[widx[0]])),
            "last_ts": fmt(int(w.t20[widx[-1]])),
            "by_shift": {SHIFT_LETTERS[c]: int(((w.crew == c) & win).sum()) for c in (2, 0, 1)},
            "locations": dict(sorted(locs.items())),
        },
        "st20_force": {
            "usl": sc["stations"]["ST20"]["usl"],
            "above_usl_in_range": int((f20[widx] > 195.0).sum()),
            "above_usl_before_change": int((f20[~win] > 195.0).sum()),
            "mean_t41_week47": round(float(pre_t41.mean()), 1),
            "mean_t42_window": round(float(f20[widx].mean()), 1),
            "first_part_force": float(f20[widx[0]]),
        },
        "returned": [
            {
                "serial": S(i),
                "st20_force": float(f20[i]),
                "st30_inspector": sc["crew"]["ST30"][w.crew[i]],
                "coil": w.coil[i],
                "shift": SHIFT_LETTERS[w.crew[i]],
            }
            for i in ret
        ],
        "caught_in_house": {k: len(v) for k, v in meta["caught"].items()},
        "background_cracks": [S(i) for i in meta["background"]],
        "ml_8815": {
            "first": S(ml[0]),
            "last": S(ml[-1]),
            "count": len(ml),
            "first_ts": fmt(int(w.t20[ml[0]])),
            "last_ts": fmt(int(w.t20[ml[-1]])),
            "before_change": int(sum(1 for i in ml if not win[i])),
            "after_change": int(sum(1 for i in ml if win[i])),
        },
        "top3": [
            {
                "rank": 1,
                "factor": "press_force@ST20",
                "kind": "finding",
                "cites": ["process_parameters:ST20:press_force", "masterdata:limits:ST20"],
            },
            {
                "rank": 2,
                "factor": "tool_id=T-42@ST20",
                "kind": "change",
                "cites": [
                    "equipment_events:ToolChanges:row7",
                    "change_log:CHG-L3-2026-0412",
                    "change_log:CHG-L3-2026-0405",
                ],
            },
            {
                "rank": 3,
                "factor": "inspector=OP29@ST30",
                "kind": "people",
                "cites": ["operator_certification:OP29:ST30:VIS-CRK", "quality_results:ST30"],
            },
        ],
        "must_not_blame": [
            "coil_lot=ML-8815",
            "tool_change ST30 P-3 20 Nov 09:15",
            "ST10 slug alarm 17 Nov",
            "nut_lot CL-31xx",
            "shift=C (as time of day)",
            "OP29 as cause of the cracks",
            "SCR-02 scratches",
        ],
    }


def expected_validation(sc: dict, w: Week) -> dict:
    _, press, gen, _, qc = week_rows(sc, w, True)
    err = sc["errors"]
    issues = [
        {
            "level": "error",
            "sheet": "PressLog",
            "row": err["bad_date_row"],
            "column": "TS",
            "value": err["bad_date_value"],
            "code": "not_a_real_date",
            "message": "Not a real date. November has 30 days. Use DD-MM-YYYY.",
        }
    ]
    a, b = err["empty_force_rows"]
    issues += [
        {
            "level": "error",
            "sheet": "PressLog",
            "row": r,
            "column": "Force_kN",
            "value": None,
            "code": "missing_value",
            "message": "Press force missing. Fill in the force or delete the row.",
        }
        for r in range(a, b + 1)
    ]
    issues.append(
        {
            "level": "error",
            "sheet": "Genealogy",
            "row": err["short_serial_row"],
            "column": "SerialNo",
            "value": gen[err["short_serial_row"] - 2][0],
            "code": "serial_length",
            "message": "Serial has 16 characters, expected 17. Check the last digit against the part label.",
        }
    )
    for r, row in enumerate(qc, start=2):
        if row[2] == "cracked":
            issues.append(
                {
                    "level": "warning",
                    "sheet": "QC",
                    "row": r,
                    "column": "Result",
                    "value": "cracked",
                    "code": "defect_text_matched",
                    "message": "Not in the code list; matched to CRK-01 Crack. Keep the match, or change it in Map.",
                }
            )
    total = len(w.serials) * 8 + len(w.lab_idx) + len(w.tool_rows)
    nerr = len({(i["sheet"], i["row"]) for i in issues if i["level"] == "error"})
    nwarn = len({(i["sheet"], i["row"]) for i in issues if i["level"] == "warning"})
    return {
        "file": sc["week47"]["file"],
        "rows_checked": total,
        "ready": total - nerr - nwarn,
        "warnings": nwarn,
        "errors": nerr,
        "by_sheet": {
            "Serials": {"rows": len(w.serials), "errors": 0, "warnings": 0},
            "PressLog": {"rows": len(press), "errors": 21, "warnings": 0},
            "Genealogy": {"rows": len(gen), "errors": 1, "warnings": 0},
            "ToolChanges": {"rows": len(w.tool_rows), "errors": 0, "warnings": 0},
            "QC": {"rows": len(qc), "errors": 0, "warnings": nwarn},
        },
        "issues": issues,
    }


def mapping() -> dict:
    return {
        "template": "Line 3 export v2",
        "plant": "MNS",
        "line": "L3",
        "time_zone": "Asia/Kolkata",
        "date_format": "DD-MM-YYYY",
        "sheets": {
            "Serials": {
                "tables": ["production_events"],
                "rows": "one per serial: event 'completed' at station 'L3'; plus event 'dispatched' at station 'SHIP' when DispNo is set",
                "columns": {
                    "SerialNo": "serial_no",
                    "PartNo": "part_no",
                    "PartRev": "part_rev",
                    "WO": "work_order (text)",
                    "EndTS": "ts (completed)",
                    "Status": "result",
                    "DispNo": "ref (dispatched)",
                    "DispDate": "ts (dispatched, date only)",
                    "Loc": "location",
                    "StartTS": None,
                },
            },
            "PressLog": {
                "tables": ["production_events", "process_parameters"],
                "columns": {
                    "SerialNo": "serial_no",
                    "Station": "station",
                    "TS": "ts",
                    "DieID": "production_events.tool_id",
                    "Opr": "production_events.operator_id",
                    "Force_kN": "process_parameters: parameter from master Limits by station (press_force or marking_force), unit kN, lsl/usl from Limits",
                    "Shift": None,
                },
            },
            "Genealogy": {
                "tables": ["material_consumption"],
                "columns": {
                    "SerialNo": "serial_no",
                    "CompType": "material_type",
                    "LotNo": "lot_no",
                    "Supplier": "supplier_code (trim)",
                    "Qty": "qty",
                    "UoM": "uom",
                    "TS": "ts",
                },
            },
            "ToolChanges": {
                "tables": ["equipment_events"],
                "columns": {
                    "Station": "station",
                    "DieOut": "tool_out",
                    "DieIn": "tool_in",
                    "Start": "ts_start",
                    "End": "ts_end",
                    "By": "operator_id",
                    "Reason": "text",
                    "Strokes": "counter",
                },
                "constants": {"event_type": "tool_change"},
            },
            "QC": {
                "tables": ["quality_results"],
                "columns": {
                    "SerialNo": "serial_no",
                    "ChkPt": "station",
                    "Result": "result + defect_code (OK = pass)",
                    "Inspector": "inspector_id",
                    "TS": "ts",
                    "Remarks": "remarks",
                },
                "check_code": {"ST30": "VIS-CRK", "QLAB": "DIM-AUDIT"},
                "value_map": {"cracked": "CRK-01"},
            },
        },
        "loose_files": {
            "L3_ST20_press_monitor_wk47.csv": {
                "tables": ["process_parameters"],
                "columns": {
                    "Serial": "serial_no",
                    "Param": "parameter",
                    "Value": "value",
                    "Unit": "unit",
                    "LSL": "lsl",
                    "USL": "usl",
                    "Timestamp": "ts (has zone)",
                },
                "constants": {"station": "ST20"},
            },
            "L3_downtime_alarms_wk47.csv": {
                "tables": ["equipment_events"],
                "delimiter": ";",
                "decimal": ",",
                "columns": {
                    "EventNo": "ref",
                    "Station": "station",
                    "Machine": "equipment_id",
                    "Type": "event_type",
                    "Code": "code",
                    "Text": "text",
                    "Start": "ts_start",
                    "End": "ts_end",
                    "DurMin": None,
                },
            },
            "L3_change_register_2026.xlsx": {
                "tables": ["change_log"],
                "columns": {
                    "ChgNo": "ref",
                    "Date": "ts",
                    "Line": "line",
                    "Station": "station",
                    "Type": "change_type",
                    "Description": "text",
                    "From": "from_value",
                    "To": "to_value",
                    "Reason": "reason",
                    "RaisedBy": "raised_by",
                    "ApprovedBy": "approved_by",
                    "FirstOffOK": "first_off_ok",
                },
            },
            "training_matrix_L3.xlsx": {
                "tables": ["operator_certification"],
                "columns": {
                    "EmpID": "operator_id",
                    "Station": "station",
                    "Skill": "skill",
                    "Level": "level",
                    "CertDate": "valid_from",
                    "ValidTill": "valid_to",
                    "Trainer": None,
                },
            },
            "master_L3.xlsx": {
                "tables": ["masterdata"],
                "sheets": [
                    "Lines",
                    "Stations",
                    "Parts",
                    "DefectCodes",
                    "Shifts",
                    "Tools",
                    "Materials",
                    "Limits",
                ],
            },
        },
    }


# ---------------------------------------------------------------- broken variants (small fixtures)
def write_broken(sc: dict, w: Week, root: Path) -> dict:
    bdir = root / "broken"
    bdir.mkdir(parents=True, exist_ok=True)
    full = week_rows(sc, w, False)
    nser = 100
    mini = [
        full[0][:nser],
        full[1][: nser * 4],
        full[2][: nser * 2],
        full[3],
        [r for r in full[4] if r[0] in {x[0] for x in full[0][:nser]}],
    ]

    def wb_from(name: str, sheets: list, mutate=None, header_override=None) -> Path:
        data = [[list(r) for r in rows] for rows in sheets]
        headers = [list(h) for _, h in SHEETS]
        if mutate:
            mutate(data, headers)
        p = bdir / name
        wb = new_wb(p, sc)
        for (sname, _), h, rows in zip(SHEETS, headers, data, strict=True):
            write_sheet(wb, sname, h, rows)
        wb.close()
        return p

    def cell(data, sheet: str, row: int, col: str, headers, value) -> None:
        si = [s for s, _ in SHEETS].index(sheet)
        data[si][row - 2][headers[si].index(col)] = value

    expected: dict[str, dict] = {}
    wb_from("mini_clean.xlsx", mini)
    expected["mini_clean.xlsx"] = {"result": "valid", "issues": []}

    def b02(d, h):
        for r, v in [
            (12, "29-02-2026 10:00:00"),
            (13, "20-11-2026 25:10:00"),
            (14, "11/20/2026 10:00"),
            (15, "05/11/2026 10:00"),
            (16, 46346.92),
            (17, "20-11-2027 10:00:00"),
        ]:
            cell(d, "PressLog", r, "TS", h, v)

    wb_from("b02_dates.xlsx", mini, b02)
    expected["b02_dates.xlsx"] = {
        "issues": [
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 12,
                "column": "TS",
                "code": "not_a_real_date",
                "message": "Not a real date. 2026 is not a leap year.",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 13,
                "column": "TS",
                "code": "not_a_real_time",
                "message": "Not a real time (25:10).",
            },
            {
                "level": "warning",
                "sheet": "PressLog",
                "row": 14,
                "column": "TS",
                "code": "date_order",
                "message": "Read as 20 Nov 2026 (month first).",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 15,
                "column": "TS",
                "code": "date_ambiguous",
                "message": "This date can be read two ways. The file has dates in both "
                "orders; write it as YYYY-MM-DD.",
            },
            {
                "level": "ok",
                "sheet": "PressLog",
                "row": 16,
                "column": "TS",
                "code": "excel_serial_date",
                "message": "Excel date number accepted.",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 17,
                "column": "TS",
                "code": "future_date",
                "message": "Date is in the future.",
            },
        ]
    }

    def b03(d, h):
        cell(d, "Serials", 20, "SerialNo", h, None)
        cell(d, "PressLog", 30, "Station", h, None)
        cell(d, "QC", 40, "Inspector", h, None)

    wb_from("b03_missing.xlsx", mini, b03)
    expected["b03_missing.xlsx"] = {
        "issues": [
            {
                "level": "error",
                "sheet": "Serials",
                "row": 20,
                "column": "SerialNo",
                "code": "missing_value",
                "message": "Serial missing.",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 30,
                "column": "Station",
                "code": "missing_value",
                "message": "Station missing.",
            },
            {
                "level": "warning",
                "sheet": "QC",
                "row": 40,
                "column": "Inspector",
                "code": "missing_inspector",
                "message": "No inspector; the certification check can't use this row.",
            },
        ]
    }

    def b04(d, h):
        s = d[0][8][0]
        cell(d, "Serials", 10, "SerialNo", h, d[0][8][0].lower())
        cell(
            d, "Serials", 11, "SerialNo", h, d[0][9][0][:10] + d[0][9][0][10:].replace("0", "O", 2)
        )
        cell(d, "Serials", 12, "SerialNo", h, d[0][10][0] + " ")
        cell(d, "Serials", 13, "SerialNo", h, d[0][11][0].replace("-", ""))
        del s

    wb_from("b04_serials.xlsx", mini, b04)
    expected["b04_serials.xlsx"] = {
        "issues": [
            {
                "level": "warning",
                "sheet": "Serials",
                "row": 10,
                "column": "SerialNo",
                "code": "serial_case",
                "message": "Serial upper-cased.",
            },
            {
                "level": "error",
                "sheet": "Serials",
                "row": 11,
                "column": "SerialNo",
                "code": "serial_letter_o",
                "message": "Letter O in a number; check the label.",
            },
            {
                "level": "ok",
                "sheet": "Serials",
                "row": 12,
                "column": "SerialNo",
                "code": "trimmed",
                "message": "Trailing space removed (silent).",
            },
            {
                "level": "error",
                "sheet": "Serials",
                "row": 13,
                "column": "SerialNo",
                "code": "serial_pattern",
                "message": "Doesn't match BRK220-L3-#######.",
            },
        ]
    }

    def b05(d, h):
        for r, v in [(50, "CRK-09"), (51, "crack"), (52, "Crack "), (53, "NG")]:
            cell(d, "QC", r, "Result", h, v)

    wb_from("b05_defect_codes.xlsx", mini, b05)
    expected["b05_defect_codes.xlsx"] = {
        "issues": [
            {
                "level": "error",
                "sheet": "QC",
                "row": 50,
                "column": "Result",
                "code": "unknown_defect_code",
                "message": "Unknown defect code CRK-09.",
            },
            {
                "level": "warning",
                "sheet": "QC",
                "row": 51,
                "column": "Result",
                "code": "defect_text_matched",
                "message": "Matched to CRK-01 Crack.",
            },
            {
                "level": "warning",
                "sheet": "QC",
                "row": 52,
                "column": "Result",
                "code": "defect_text_matched",
                "message": "Matched to CRK-01 Crack.",
            },
            {
                "level": "error",
                "sheet": "QC",
                "row": 53,
                "column": "Result",
                "code": "ng_without_code",
                "message": "NG needs a defect code.",
            },
        ]
    }

    def b06(d, h):
        d[1][101 - 2] = list(d[1][100 - 2])
        d[1][103 - 2] = list(d[1][102 - 2])
        d[1][103 - 2][2] = round(float(d[1][102 - 2][2]) + 6.3, 1)

    wb_from("b06_duplicates.xlsx", mini, b06)
    expected["b06_duplicates.xlsx"] = {
        "issues": [
            {
                "level": "warning",
                "sheet": "PressLog",
                "row": 101,
                "column": None,
                "code": "exact_duplicate",
                "message": "Exact duplicate of row 100; will be skipped.",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 103,
                "column": "Force_kN",
                "code": "conflicting_duplicate",
                "message": "Two different forces for one part at one station (row 102).",
            },
        ]
    }

    # b07: CSV, no template, no zone except 20 rows
    rows = [list(r) for r in mini[1][:200]]
    for k, r in enumerate(rows):
        t = dt.datetime.strptime(r[3], "%d-%m-%Y %H:%M:%S")
        if k < 10:
            r[3] = (t - dt.timedelta(hours=5, minutes=30)).strftime("%Y-%m-%dT%H:%M:%SZ")
        elif k < 20:
            r[3] = t.strftime("%Y-%m-%dT%H:%M:%S+05:30")
        else:
            r[3] = t.strftime("%Y-%m-%d %H:%M:%S")
    write_csv(bdir / "b07_timezones.csv", SHEETS[1][1], rows)
    expected["b07_timezones.csv"] = {
        "issues": [
            {
                "level": "warning",
                "sheet": None,
                "row": None,
                "column": "TS",
                "code": "no_time_zone",
                "message": "No time zone: Asia/Kolkata applied (one file-level warning, not per row). Rows 2-21 carry a zone and are normalised to UTC.",
            }
        ]
    }

    shutil.copyfile(bdir / "mini_clean.xlsx", bdir / "b08_twice.xlsx")
    expected["b08_twice.xlsx"] = {
        "issues": [
            {
                "level": "block",
                "code": "duplicate_file",
                "message": "This file was already imported as IMP-<n> on <date>. Roll that import back first, or upload a new export.",
                "note": "byte-identical to mini_clean.xlsx: upload mini_clean.xlsx first",
            }
        ]
    }

    def b09(d, h):
        cell(d, "QC", 60, "SerialNo", h, "BRK220-L3-0099999")
        cell(d, "Genealogy", 70, "LotNo", h, "ML-9999")

    wb_from("b09_orphans.xlsx", mini, b09)
    expected["b09_orphans.xlsx"] = {
        "issues": [
            {
                "level": "warning",
                "sheet": "QC",
                "row": 60,
                "column": "SerialNo",
                "code": "unknown_serial",
                "message": "Serial not in this file or earlier imports.",
            },
            {
                "level": "warning",
                "sheet": "Genealogy",
                "row": 70,
                "column": "LotNo",
                "code": "unknown_lot",
                "message": "Lot unknown in master data.",
            },
        ]
    }

    # b10: layout mess (written by hand: title rows, merged header, hidden sheet, totals row)
    p = bdir / "b10_layout.xlsx"
    wb = new_wb(p, sc)
    ws = wb.add_worksheet("PressLog")
    ws.merge_range(0, 0, 0, 6, "Line 3 press log - Demo Brackets (fake)")
    ws.write_row(1, 0, ["exported", "07-12-2026"])
    hdr = list(SHEETS[1][1])
    hdr[2] = "Force (kN)"
    ws.write_row(2, 0, hdr)
    for k, r in enumerate(mini[1][:300]):
        for c, v in enumerate(r):
            ws.write(3 + k, c, v)
    ws.write_row(3 + 300, 0, ["Total", 300])
    hid = wb.add_worksheet("Pivot")
    hid.write_row(0, 0, ["Station", "Count"])
    hid.hide()
    wb.close()
    expected["b10_layout.xlsx"] = {
        "issues": [
            {
                "level": "info",
                "sheet": "PressLog",
                "row": 3,
                "code": "header_found",
                "message": "Header found on row 3; rows 1-2 skipped.",
            },
            {
                "level": "info",
                "sheet": "Pivot",
                "code": "hidden_sheet_ignored",
                "message": "Hidden sheet ignored.",
            },
            {
                "level": "info",
                "sheet": "PressLog",
                "row": 3,
                "column": "Force (kN)",
                "code": "header_alias",
                "message": "Force (kN) maps to Force_kN.",
            },
            {
                "level": "error",
                "sheet": "PressLog",
                "row": 304,
                "code": "not_a_part_row",
                "message": "Totals row is not a part row (or ignored if the template says so).",
            },
        ]
    }

    def b11(d, h):
        h[1][2] = "Force_t"
        for r in d[1]:
            r[2] = round(float(r[2]) / 9.807, 2)

    wb_from("b11_units.xlsx", mini, b11)
    expected["b11_units.xlsx"] = {
        "issues": [
            {
                "level": "warning",
                "sheet": "PressLog",
                "column": "Force_t",
                "code": "unit_converted",
                "message": "Converted t to kN (x9.807).",
            }
        ]
    }

    with (bdir / "b12_csv_locale.csv").open("w", newline="", encoding="utf-8-sig") as f:
        wr = csv.writer(f, delimiter=";", lineterminator="\n")
        wr.writerow(SHEETS[1][1])
        for r in mini[1][:200]:
            wr.writerow([r[0], r[1], str(r[2]).replace(".", ","), r[3], r[4], r[5], r[6]])
    expected["b12_csv_locale.csv"] = {
        "result": "valid",
        "issues": [],
        "note": "UTF-8 BOM, ';' delimiter, decimal comma",
    }

    (bdir / "b13_not_a_workbook.xlsx").write_bytes(
        b"%PDF-1.4\n% fake export, not a workbook\n%%EOF\n"
    )
    wb_from("b13_empty.xlsx", [[], [], [], [], []])
    expected["b13_not_a_workbook.xlsx"] = {
        "issues": [
            {
                "level": "block",
                "code": "not_excel_or_csv",
                "message": "This isn't an Excel or CSV file.",
            }
        ]
    }
    expected["b13_empty.xlsx"] = {
        "issues": [{"level": "block", "code": "no_rows", "message": "No rows found."}]
    }
    return expected


# ---------------------------------------------------------------- main
def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def generate(root: Path, history: bool = True) -> list[str]:
    sc = tomllib.loads((HERE / "scenario.toml").read_text())
    out = root / "out"
    out.mkdir(parents=True, exist_ok=True)
    (root / "mapping").mkdir(exist_ok=True)
    w47, meta = build_week47(sc)
    hist = build_history(sc) if history else []
    finish(sc, hist + [w47], meta)
    for w in hist:
        if "C" in w.rev and "B" in w.rev:
            meta["revc_date"] = fmt_date(int(w.t20[w.rev.index("C")]))

    counts = write_week(sc, w47, out / sc["week47"]["file"], broken=True)
    write_week(sc, w47, out / sc["week47"]["file"].replace(".xlsx", "_fixed.xlsx"), broken=False)
    write_loose(sc, w47, meta, out)
    (out / "history").mkdir(exist_ok=True)
    for w in hist:
        write_week(sc, w, out / "history" / f"line3_mes_{w.name}.xlsx", broken=False)

    ak = answer_key(sc, w47, meta)
    ak["history"] = {
        "weeks": [w.name for w in hist],
        "first_serial": serial_str(sc["serial_prefix"], int(hist[0].serials[0])) if hist else None,
        "rev_c_from": meta.get("revc_date"),
        "rev_b_last_serial": serial_str(sc["serial_prefix"], sc["history"]["rev_b_last_serial"]),
        "parts": int(sum(len(w.serials) for w in hist)),
        "first_ts": fmt(int(hist[0].t20[0])) if hist else None,
        "t42_pre_regrind_mean": round(
            float(
                np.concatenate(
                    [w.force["ST20"][np.array(w.dies["ST20"]) == "T-42"] for w in hist]
                ).mean()
            ),
            1,
        )
        if hist
        else None,
    }
    ev = expected_validation(sc, w47)
    ev["sheet_rows"] = counts
    ev["variants"] = write_broken(sc, w47, root)
    dump = lambda o: json.dumps(o, indent=2, ensure_ascii=False) + "\n"  # noqa: E731
    (root / "answer_key.json").write_text(dump(ak))
    (root / "expected_validation.json").write_text(dump(ev))
    (root / "mapping" / "line3_export_v2.json").write_text(dump(mapping()))

    files = sorted(
        [p for p in (root / "out").rglob("*") if p.is_file()]
        + sorted((root / "broken").glob("*"))
        + [
            root / "answer_key.json",
            root / "expected_validation.json",
            root / "mapping" / "line3_export_v2.json",
        ]
    )
    lines = [f"{sha(p)}  {p.relative_to(root).as_posix()}" for p in files]
    (root / "checksums.txt").write_text("\n".join(lines) + "\n")
    return lines


def main() -> None:
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument("--root", type=Path, default=HERE, help="where to write (default: this folder)")
    ap.add_argument("--no-history", action="store_true", help="skip the 13 history weeks (fast)")
    ap.add_argument(
        "--verify",
        action="store_true",
        help="regenerate into a temp dir and compare with checksums.txt",
    )
    a = ap.parse_args()
    if a.verify:
        want = (HERE / "checksums.txt").read_text().splitlines()
        with tempfile.TemporaryDirectory() as tmp:
            got = generate(Path(tmp))
        bad = sorted(set(want) ^ set(got))
        print("checksums identical" if not bad else "MISMATCH:\n" + "\n".join(bad))
        raise SystemExit(1 if bad else 0)
    lines = generate(a.root, history=not a.no_history)
    total = sum(p.stat().st_size for p in (a.root / "out").rglob("*") if p.is_file())
    print(
        f"wrote {len(lines)} files, out/ = {total / 1e6:.1f} MB, checksums in {a.root / 'checksums.txt'}"
    )


if __name__ == "__main__":
    main()
