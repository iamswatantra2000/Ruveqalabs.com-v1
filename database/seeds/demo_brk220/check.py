# ruff: noqa: E501  (long check messages)
"""Check the generated BRK-220 files by reading them back (independent of generate.py's internals).

1. Validates out/line3_mes_week47.xlsx with simple rules -> must be exactly 78,612 ready / 164 warnings / 22 errors,
   and the issue list must equal expected_validation.json.
2. Recomputes the answer key from out/line3_mes_week47_fixed.xlsx and the loose files, and asserts the pinned numbers.

Run from backend/:
    uv run --group seed python ../database/seeds/demo_brk220/check.py
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import tomllib
from collections import Counter, defaultdict
from pathlib import Path

from openpyxl import load_workbook

HERE = Path(__file__).resolve().parent
SERIAL = re.compile(r"^BRK220-L3-\d{7}$")
CODES = {"OK", "CRK-01", "SCR-02", "DIM-03", "BUR-04"}
TEXT_MAP = {"cracked": "CRK-01"}
FAILS: list[str] = []


def check(cond: bool, what: str) -> None:
    print(("  ok   " if cond else "  FAIL ") + what)
    if not cond:
        FAILS.append(what)


def parse_ts(v) -> dt.datetime | None:
    if isinstance(v, dt.datetime):
        return v
    if not isinstance(v, str):
        return None
    for f in ("%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%d-%m-%Y"):
        try:
            return dt.datetime.strptime(v, f)
        except ValueError:
            pass
    return None


def rows(path: Path, sheet: str):
    wb = load_workbook(path, read_only=True)
    ws = wb[sheet]
    it = ws.iter_rows(values_only=True)
    header = list(next(it))
    for r, vals in enumerate(it, start=2):
        yield r, dict(zip(header, vals, strict=False))
    wb.close()


# ---------------------------------------------------------------- 1. validation
def validate(path: Path) -> dict:
    issues = []

    def add(level, sheet, row, col, value, code):
        issues.append(
            {
                "level": level,
                "sheet": sheet,
                "row": row,
                "column": col,
                "value": value,
                "code": code,
            }
        )

    def serial(sheet, r, v):
        if not isinstance(v, str) or not SERIAL.match(v):
            add(
                "error",
                sheet,
                r,
                "SerialNo",
                v,
                "serial_length" if isinstance(v, str) and len(v) != 17 else "serial_pattern",
            )

    def ts(sheet, r, col, v):
        if parse_ts(v) is None:
            add("error", sheet, r, col, v, "not_a_real_date")

    total = 0
    for r, d in rows(path, "Serials"):
        total += 1
        serial("Serials", r, d["SerialNo"])
        ts("Serials", r, "EndTS", d["EndTS"])
    for r, d in rows(path, "PressLog"):
        total += 1
        serial("PressLog", r, d["SerialNo"])
        ts("PressLog", r, "TS", d["TS"])
        if not isinstance(d["Force_kN"], (int, float)):
            add("error", "PressLog", r, "Force_kN", d["Force_kN"], "missing_value")
    for r, d in rows(path, "Genealogy"):
        total += 1
        serial("Genealogy", r, d["SerialNo"])
        ts("Genealogy", r, "TS", d["TS"])
    for r, d in rows(path, "ToolChanges"):
        total += 1
        ts("ToolChanges", r, "Start", d["Start"])
    for r, d in rows(path, "QC"):
        total += 1
        serial("QC", r, d["SerialNo"])
        ts("QC", r, "TS", d["TS"])
        v = d["Result"]
        if v in TEXT_MAP:
            add("warning", "QC", r, "Result", v, "defect_text_matched")
        elif v not in CODES:  # read as written; the plant names it after the import (ADR-015)
            add("info", "QC", r, "Result", v, "new_defect_code")
    err_rows = {(i["sheet"], i["row"]) for i in issues if i["level"] == "error"}
    warn_rows = {(i["sheet"], i["row"]) for i in issues if i["level"] == "warning"} - err_rows
    return {
        "rows_checked": total,
        "errors": len(err_rows),
        "warnings": len(warn_rows),
        "ready": total - len(err_rows) - len(warn_rows),
        "issues": issues,
    }


# ---------------------------------------------------------------- 2. answer key
def answer(root: Path, sc: dict, ak: dict) -> None:
    d = sc["defect"]
    fixed = root / "out" / sc["week47"]["file"].replace(".xlsx", "_fixed.xlsx")
    press = defaultdict(dict)
    for _, r in rows(fixed, "PressLog"):
        press[r["SerialNo"]][r["Station"]] = r
    ser = {r["SerialNo"]: r for _, r in rows(fixed, "Serials")}
    gen = defaultdict(dict)
    for _, r in rows(fixed, "Genealogy"):
        gen[r["SerialNo"]][r["CompType"]] = r
    qc = {r["SerialNo"]: r for _, r in rows(fixed, "QC") if r["ChkPt"] == "ST30"}
    tools = [r for _, r in rows(fixed, "ToolChanges")]

    t42 = sorted(s for s, st in press.items() if st["ST20"]["DieID"] == "T-42")
    num = [int(s[-7:]) for s in t42]
    S = lambda n: f"BRK220-L3-{n:07d}"  # noqa: E731
    print("answer key (from the fixed workbook):")
    check(
        len(t42) == d["suspect_count"] == 1246, f"suspect parts on T-42 = {len(t42)} (want 1,246)"
    )
    check(
        num == list(range(d["first_suspect"], d["last_suspect"] + 1)),
        f"suspect range {t42[0]} - {t42[-1]}, no gaps",
    )
    first = press[S(d["first_suspect"])]["ST20"]
    check(
        (first["TS"], first["Force_kN"], first["Opr"], first["Shift"])
        == ("20-11-2026 21:55:07", 196.4, "OP29", "C"),
        f"first T-42 row = {first['TS']} {first['Force_kN']} kN {first['Opr']} shift {first['Shift']} (Map screen sample)",
    )
    above = sum(1 for s in t42 if press[s]["ST20"]["Force_kN"] > 195.0)
    check(above == d["above_usl"] == 529, f"ST20 force > 195 kN in range = {above} (want 529)")
    before = sum(
        1
        for s, st in press.items()
        if st["ST20"]["DieID"] != "T-42" and st["ST20"]["Force_kN"] > 195.0
    )
    check(before == 0, f"ST20 force > 195 kN before the change = {before} (want 0)")
    tc = [t for t in tools if t["Station"] == "ST20"]
    check(
        len(tools) == 6
        and len(tc) == 1
        and (tc[0]["DieOut"], tc[0]["DieIn"], tc[0]["End"]) == ("T-41", "T-42", "20-11-2026 21:55"),
        "ToolChanges: 6 rows, ST20 T-41 -> T-42 ending 21:55",
    )

    ret = [S(n) for n in d["returned"]]
    check(
        len(ret) == 14 and all(ser[s]["Loc"] == "CUST" for s in ret),
        "14 returned serials, all at the customer",
    )
    check(all(qc[s]["Result"] == "OK" for s in ret), "all 14 passed the ST30 crack check")
    by_insp = Counter(qc[s]["Inspector"] for s in ret)
    check(
        by_insp == Counter({"OP29": 12, "OP07": 2}),
        f"returned by ST30 inspector = {dict(by_insp)} (want OP29 12, OP07 2)",
    )
    caught = Counter(qc[s]["Inspector"] for s in t42 if qc[s]["Result"] == "cracked")
    check(
        caught == Counter({"OP29": 9, "OP07": 79, "OP12": 73}),
        f"in-house cracks in range by inspector = {dict(caught)}",
    )
    locs = Counter(ser[s]["Loc"] for s in t42)
    check(
        locs == Counter({"CUST": 525, "WH-2": 448, "FG-07": 112, "SCRAP": 161}),
        f"locations of suspects = {dict(locs)}",
    )
    bg = [s for s, r in qc.items() if r["Result"] == "cracked" and s not in set(t42)]
    check(len(bg) == 3, f"background cracks outside the range = {len(bg)} (want 3)")

    ml = sorted(s for s, g in gen.items() if g["COIL"]["LotNo"] == "ML-8815")
    check(
        (ml[0], ml[-1], len(ml)) == ("BRK220-L3-0043542", "BRK220-L3-0048415", 4874),
        f"ML-8815 = {ml[0]} - {ml[-1]}, {len(ml)} parts",
    )
    win = set(t42)

    def rate(sel):
        sel = list(sel)
        bad = sum(1 for s in sel if qc[s]["Result"] == "cracked" or s in set(ret))
        return bad / max(1, len(sel)), len(sel)

    r_pre, n_pre = rate(s for s in ml if s not in win)
    # Compare coils on the same shift and inspector (A shift, OP07): the naive comparison is confounded,
    # because most post-change ML-8815 parts were checked by OP29, who caught few cracks.
    a_shift = {s for s in t42 if qc[s]["Inspector"] == "OP07"}
    r_a15, n15 = rate(s for s in ml if s in a_shift)
    r_a22, n22 = rate(s for s in a_shift if gen[s]["COIL"]["LotNo"] == "ML-8822")
    print(
        f"       crack rate: ML-8815 before change {r_pre:.2%} (n={n_pre}); A shift after change: ML-8815 {r_a15:.2%} (n={n15}), ML-8822 {r_a22:.2%} (n={n22})"
    )
    check(
        r_pre < 0.001 and 0.5 < r_a15 / r_a22 < 2.0,
        "ML-8815 is not a cause: clean before the change, same rate as ML-8822 on the same shift after it",
    )
    t41 = [press[s]["ST20"]["Force_kN"] for s in press if s not in win]
    t42f = [press[s]["ST20"]["Force_kN"] for s in t42]
    m41, m42 = sum(t41) / len(t41), sum(t42f) / len(t42f)
    check(m42 - m41 > 10, f"mean ST20 force T-41 {m41:.1f} -> T-42 {m42:.1f} kN")

    cert = [
        r
        for _, r in rows(root / "out" / "training_matrix_L3.xlsx", "Matrix")
        if (r["EmpID"], r["Station"], r["Skill"]) == ("OP29", "ST30", "VIS-CRK")
    ]
    check(
        len(cert) == 1 and parse_ts(cert[0]["ValidTill"]) < dt.datetime(2026, 11, 20),
        "OP29 ST30 VIS-CRK cert expired before 20 Nov",
    )
    chg = {r["ChgNo"] for _, r in rows(root / "out" / "L3_change_register_2026.xlsx", "Register")}
    check(
        {"CHG-L3-2026-0405", "CHG-L3-2026-0409", "CHG-L3-2026-0412", "CHG-L3-2026-0418"} <= chg,
        "change register has the regrind, app update and pull records",
    )

    a = ak["suspect_range"]
    check(
        (
            a["first"],
            a["last"],
            a["count"],
            ak["st20_force"]["above_usl_in_range"],
            len(ak["returned"]),
            ak["ml_8815"]["count"],
        )
        == (t42[0], t42[-1], 1246, 529, 14, 4874),
        "answer_key.json agrees with the workbook",
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", type=Path, default=HERE)
    a = ap.parse_args()
    sc = tomllib.loads((HERE / "scenario.toml").read_text())
    ev = json.loads((a.root / "expected_validation.json").read_text())
    ak = json.loads((a.root / "answer_key.json").read_text())

    print("validation of the screen workbook:")
    v = validate(a.root / "out" / sc["week47"]["file"])
    check(
        (v["rows_checked"], v["ready"], v["warnings"], v["errors"]) == (78798, 78612, 164, 22),
        f"rows {v['rows_checked']:,} -> ready {v['ready']:,} / warnings {v['warnings']} / errors {v['errors']} (want 78,798 -> 78,612 / 164 / 22)",
    )
    key = lambda i: (i["level"], i["sheet"], i["row"], i["column"])  # noqa: E731
    check(
        sorted(map(key, v["issues"])) == sorted(map(key, ev["issues"])),
        "issue list equals expected_validation.json (level, sheet, row, column)",
    )
    byt = Counter((i["sheet"], i["level"]) for i in v["issues"])
    check(
        byt
        == Counter({("PressLog", "error"): 21, ("Genealogy", "error"): 1, ("QC", "warning"): 164}),
        f"by sheet: {dict(byt)}",
    )
    fv = validate(a.root / "out" / sc["week47"]["file"].replace(".xlsx", "_fixed.xlsx"))
    check(
        (fv["errors"], fv["warnings"], fv["rows_checked"]) == (0, 164, 78798),
        f"fixed file: {fv['errors']} errors, {fv['warnings']} warnings, {fv['rows_checked']:,} rows",
    )

    answer(a.root, sc, ak)
    print(f"\n{'ALL CHECKS PASSED' if not FAILS else f'{len(FAILS)} CHECK(S) FAILED'}")
    raise SystemExit(1 if FAILS else 0)


if __name__ == "__main__":
    main()
