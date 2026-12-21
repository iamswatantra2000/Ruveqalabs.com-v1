"""Supplier quality answer key (docs/plans/supplier-quality.md, task 1). Owner: Tanvi, checked by Ingrid.

Reads the plant files themselves (weeks 47-50), not the app, and prints what the supplier page
must show once the NCR pack's complaints are raised and CC-2026-135 is marked as SUP-N02's:

- parts built with each supplier's lots (each serial once, supplier codes trimmed: the files
  carry trailing spaces on purpose), and how many lots;
- supplier-cause NCRs: only CC-2026-135 (nut lot CL-3129, SUP-N02). CC-2026-118's trace passes
  coil lot ML-8815 (SUP-S01), but its cause is die T-42: SUP-S01 must show no NCR.

Run from backend/:  uv run --group seed python ../database/seeds/ncr_pack/supplier_key.py
"""

import json
from collections import defaultdict
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
FILES = [ROOT / "demo_brk220" / "out" / "line3_mes_week47_fixed.xlsx"] + [
    ROOT / "ncr_pack" / "out" / f"line3_mes_week{w}.xlsx" for w in (48, 49, 50)
]
SUPPLIER_CAUSE = {"CC-2026-135": "SUP-N02"}


def expected() -> dict[str, dict[str, object]]:
    serials: dict[str, set[str]] = defaultdict(set)
    lots: dict[str, set[str]] = defaultdict(set)
    for f in FILES:
        ws = openpyxl.load_workbook(f, read_only=True)["Genealogy"]
        rows = ws.iter_rows(values_only=True)
        head = next(rows)
        at = {h: i for i, h in enumerate(head)}
        for r in rows:
            sup = (r[at["Supplier"]] or "").strip()
            if sup:
                serials[sup].add(str(r[at["SerialNo"]]).strip())
                lots[sup].add(str(r[at["LotNo"]]).strip())
    key = json.loads((ROOT / "ncr_pack" / "out" / "answer_key.json").read_text())
    returned = {c["no"]: len(c["serials"]) for c in key["complaints"]}
    out: dict[str, dict[str, object]] = {}
    for sup in sorted(serials):
        ncrs = [no for no, s in SUPPLIER_CAUSE.items() if s == sup]
        bad = sum(returned[no] for no in ncrs)
        built = len(serials[sup])
        out[sup] = {
            "parts_built": built,
            "lots": len(lots[sup]),
            "ncrs": ncrs,
            "parts_reported": bad,
            "ppm": round(bad / built * 1_000_000) if built else None,
        }
    return out


if __name__ == "__main__":
    print(json.dumps(expected(), indent=2))
