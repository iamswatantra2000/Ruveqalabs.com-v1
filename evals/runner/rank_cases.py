"""Scores Find cause (`investigation.causes.rank`) on every simulated case in evals/cases/.

No database, no AI, no cost: the ranking is code, so this runs in a second and in CI
(backend/tests/unit/test_eval_cases.py). Case 001 is the full BRK-220 plant, which needs the
database and has no runner yet. The AI wording on top of the ranking (D4 sentences with
citations) is not scored here; that needs the real model.

    cd backend && uv run python ../evals/runner/rank_cases.py --out ../evals/reports/find-cause.md
"""

import argparse
import json
import sys
from datetime import date
from pathlib import Path
from typing import Any

sys.path[:0] = [
    str(Path(__file__).resolve().parent),
    str(Path(__file__).resolve().parents[2] / "backend"),
]
from plant_sim import build  # noqa: E402

from app.modules.investigation import causes  # noqa: E402

CASES = Path(__file__).resolve().parents[1] / "cases"
GATE = 0.8  # README: right cause in the top 3 for at least 8 of 10 cases


def sim_cases() -> list[dict[str, Any]]:
    out = []
    for f in sorted(CASES.glob("*.json")):
        c = json.loads(f.read_text())
        if c.get("kind") == "sim":
            out.append(c)
    return out


def judge(case: dict[str, Any]) -> tuple[list[str], dict[str, Any]]:
    """What is wrong with the ranking for this case (empty = right), and the ranking."""
    rows, returned = build(case)
    found = causes.rank(rows, returned, case["defect"]["code"], "Asia/Kolkata", unit=case["unit"])
    want = case["expected"]
    occ = [f for f in found["factors"] if f["group"] == "occurrence"]
    top3 = [f["key"] for f in occ[:3]]
    esc = [f["key"] for f in found["factors"] if f["group"] == "escape"]
    out = [f["key"] for f in found["ruled_out"]]
    wrong = []
    if len(returned) < case["returned"]:
        wrong.append(f"case gave only {len(returned)} returned parts")
    if want.get("too_few"):
        if not found["counts"]["too_few"] or any(f["score"] is not None for f in occ):
            wrong.append("ranked lots although there were too few")
    if want.get("nothing") and occ:
        wrong.append(f"made up a cause: {top3}")
    for k in want.get("top3", []):
        if k not in top3:
            wrong.append(f"{k} not in top 3")
    if "first" in want and (not top3 or top3[0] != want["first"]):
        wrong.append(f"first is {top3[0] if top3 else 'nothing'}, not {want['first']}")
    if "first_of" in want and (not top3 or top3[0] not in want["first_of"]):
        wrong.append(f"first is {top3[0] if top3 else 'nothing'}")
    for k in want.get("not_top3", []):
        if k in top3:
            wrong.append(f"decoy {k} in top 3")
    for k in want.get("ruled_out", []):
        if k not in out:
            wrong.append(f"{k} not ruled out")
    for k in want.get("escape", []):
        if k not in esc:
            wrong.append(f"escape {k} missed")
    for k in esc:
        if k not in want.get("escape", []):
            wrong.append(f"blamed {k}")
    return wrong, found


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--out")
    args = a.parse_args()
    results = []
    for c in sim_cases():
        wrong, found = judge(c)
        top = [f["key"] for f in found["factors"]][:4]
        results.append((c, wrong, top))
        print(
            f"{'ok  ' if not wrong else 'FAIL'} {c['id']}: {'; '.join(wrong) or ', '.join(top) or 'nothing ranked'}"
        )
    right = sum(1 for _, w, _ in results if not w)
    passed = right >= GATE * len(results)
    print(f"\n{right} of {len(results)} right; gate {GATE:.0%}: {'passed' if passed else 'FAILED'}")
    if args.out:
        lines = [
            f"# Find cause on the simulated cases, {date.today().isoformat()}",
            "",
            f"**{'Passed' if passed else 'Failed'}: {right} of {len(results)} right** (gate: "
            f"{GATE:.0%}). Fake plants with one planted cause each; the expected answer was written "
            "from the planted cause. Ranking only (code, no AI).",
            "",
            "| Case | Result | Ranked first (up to 4) |",
            "|---|---|---|",
        ]
        for c, w, top in results:
            res = "right" if not w else "wrong: " + "; ".join(w)
            lines.append(f"| {c['id']} | {res} | {', '.join(f'`{t}`' for t in top) or 'nothing'} |")
        Path(args.out).write_text("\n".join(lines) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
