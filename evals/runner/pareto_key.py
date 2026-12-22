"""Answer key for the defect Pareto on the BRK-220 demo plant, from the planted settings.

Reads what the fake plant was generated with, never the app's code or output:
- week 47: `database/seeds/demo_brk220/scenario.toml` ([defect] and [week47]);
- weeks 48 to 50: the `WEEKS` specs in `database/seeds/ncr_pack/generate.py` (read as text, so
  numpy is not needed) and the part counts in `ncr_pack/out/answer_key.json`.

Every reject is at ST30's visual check, except week 50's failed lab audit (QLAB, DIM-03).
The week-47 file starts on Saturday 14 Nov, so a few of its 12 dimension rejects fall in ISO
week 46: the key gives that file's total, and exact ISO-week counts only where they are fixed.

Rising (docs/plans/defect-pareto.md, "Done when" 5): the newest week's rate is at least twice
the pooled rate of the earlier weeks, at least 5 parts above what that rate predicts, with at
least two earlier weeks.

    python3 evals/runner/pareto_key.py            # prints the tables
    python3 evals/runner/pareto_key.py --write    # also writes evals/pareto/answer_key.json
"""

import ast
import json
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENARIO = ROOT / "database/seeds/demo_brk220/scenario.toml"
PACK = ROOT / "database/seeds/ncr_pack/generate.py"
PACK_KEY = ROOT / "database/seeds/ncr_pack/out/answer_key.json"
OUT = ROOT / "evals/pareto/answer_key.json"

RISE_RATIO = 2.0
RISE_PARTS = 5
RISE_WEEKS = 2


def _pack_weeks() -> list[dict]:
    tree = ast.parse(PACK.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "WEEKS":
            return ast.literal_eval(node.value)
    raise SystemExit("WEEKS not found in ncr_pack/generate.py")


def weeks() -> list[dict]:
    sc = tomllib.loads(SCENARIO.read_text())
    d, w47 = sc["defect"], sc["week47"]
    out = [
        {
            "file": "line3_mes_week47_fixed.xlsx",
            "iso_weeks": ["2026-W46", "2026-W47"],
            "parts": w47["last_serial"] - w47["first_serial"] + 1,
            "rejects": {
                "CRK-01": {"ST30": sum(d["caught"].values()) + len(d["background_cracks"])},
                "SCR-02": {"ST30": d["scratches"]},
                "DIM-03": {"ST30": d["dim_ng"]},
            },
            # cracks (16 Nov on) and scratches (17-18 Nov) all fall in ISO week 47
            "exact_iso": {"2026-W47": ["CRK-01", "SCR-02"]},
        }
    ]
    parts = {w["file"]: w["parts"] for w in json.loads(PACK_KEY.read_text())["weeks"]}
    for spec in _pack_weeks():
        rej: dict[str, dict[str, int]] = {
            "CRK-01": {"ST30": len(spec["crack_bg"])},
            "SCR-02": {"ST30": spec["scratch"]},
            "DIM-03": {"ST30": spec["dim_ng"]},
        }
        if "burr" in spec:
            rej["BUR-04"] = {"ST30": sum(spec["burr"]["caught"].values())}
        if "nutlot" in spec:
            rej["DIM-03"]["QLAB"] = 1  # the failed thread-gauge audit
        n = int(spec["name"].removeprefix("week"))
        out.append(
            {
                "file": spec["file"],
                "iso_weeks": [f"2026-W{n}"],
                "parts": parts[spec["file"]],
                "rejects": {k: v for k, v in rej.items() if sum(v.values())},
                "exact_iso": {f"2026-W{n}": sorted(rej)},
            }
        )
    return out


def total(w: dict, code: str) -> int:
    return sum(w["rejects"].get(code, {}).values())


def pareto(ws: list[dict]) -> list[dict]:
    codes = sorted({c for w in ws for c in w["rejects"]})
    counts = {c: sum(total(w, c) for w in ws) for c in codes}
    grand = sum(counts.values())
    rows, run = [], 0
    for c in sorted(codes, key=lambda c: (-counts[c], c)):
        run += counts[c]
        rows.append(
            {
                "defect": c,
                "parts": counts[c],
                "share": round(100 * counts[c] / grand, 1),
                "running": round(100 * run / grand, 1),
            }
        )
    return rows


def rising(ws: list[dict]) -> dict:
    """Rising defects in the newest loaded week, judged against the earlier weeks pooled."""
    *before, last = ws
    earlier_weeks = {iw for w in before for iw in w["iso_weeks"]}
    if len(earlier_weeks) < RISE_WEEKS:
        return {"judged": False, "rising": []}
    parts_before = sum(w["parts"] for w in before)
    out = []
    for c in sorted({c for w in ws for c in w["rejects"]}):
        rate = sum(total(w, c) for w in before) / parts_before
        now = total(last, c)
        expected = rate * last["parts"]
        if now >= RISE_PARTS + expected and (rate == 0 or now / last["parts"] >= RISE_RATIO * rate):
            out.append(c)
    return {"judged": True, "rising": out}


def main() -> int:
    ws = weeks()
    for w in ws:
        per = ", ".join(f"{c} {total(w, c)}" for c in sorted(w["rejects"]))
        print(f"{w['file']:30} {w['parts']:6} parts  {per}")
    print()
    for r in pareto(ws):
        print(f"{r['defect']:8} {r['parts']:4}  {r['share']:5.1f}%  running {r['running']:5.1f}%")
    after = []
    for i in range(1, len(ws) + 1):
        r = rising(ws[:i])
        after.append({"loaded": [w["file"] for w in ws[:i]], **r})
        state = ", ".join(r["rising"]) or "none" if r["judged"] else "not judged (too few weeks)"
        print(f"after {ws[i - 1]['file']:30} rising: {state}")
    if "--write" in sys.argv:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        key = {
            "source": [
                "database/seeds/demo_brk220/scenario.toml",
                "database/seeds/ncr_pack/generate.py",
            ],
            "rule": {"ratio": RISE_RATIO, "more_parts": RISE_PARTS, "earlier_weeks": RISE_WEEKS},
            "weeks": ws,
            "pareto_all": pareto(ws),
            "rising_after": after,
        }
        OUT.write_text(json.dumps(key, indent=2) + "\n")
        print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
