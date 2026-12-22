"""Answer key for process capability on the BRK-220 demo plant, from the planted settings.

Reads `database/seeds/demo_brk220/scenario.toml` (what the fake plant was generated with) and
works out Cp and Cpk with the textbook formulas. It never runs the app's code, so the app is
checked against what was planted, not against itself. Tolerance ±0.10: the generator clips
values one standard deviation inside the limits, which narrows the spread a little.

ST20 on T-42 drifts up through its window, so its key uses the window's mean, and its spread
adds the drift (a straight rise over the window adds drift / sqrt(12)) for Ppk only.

    python3 evals/runner/capability_key.py            # prints the table
    python3 evals/runner/capability_key.py --write    # also writes evals/capability/answer_key.json
"""

import json
import sys
import tomllib
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCENARIO = ROOT / "database/seeds/demo_brk220/scenario.toml"
OUT = ROOT / "evals/capability/answer_key.json"
TOLERANCE = 0.10


def cp_cpk(mean: float, sd: float, lsl: float, usl: float) -> tuple[float, float]:
    return (usl - lsl) / (6 * sd), min(usl - mean, mean - lsl) / (3 * sd)


def colour(cpk: float) -> str:
    return "good" if cpk >= 1.67 else "fair" if cpk >= 1.33 else "poor"


def rows() -> list[dict[str, object]]:
    sc = tomllib.loads(SCENARIO.read_text())
    out: list[dict[str, object]] = []
    for name, st in sc["stations"].items():
        label = f"{name} on T-41" if name == "ST20" else name
        cp, cpk = cp_cpk(st["mean"], st["sd"], st["lsl"], st["usl"])
        out.append(
            {
                "row": label,
                "station": name,
                "parameter": st["param"],
                "lsl": st["lsl"],
                "usl": st["usl"],
                "mean": st["mean"],
                "sd": st["sd"],
                "cp": round(cp, 2),
                "cpk": round(cpk, 2),
                "ppk": round(cpk, 2),
            }
        )
    d, st = sc["defect"], sc["stations"]["ST20"]
    mean = d["t42_mean_start"] + d["t42_drift"] / 2
    cp, cpk = cp_cpk(mean, d["t42_sd"], st["lsl"], st["usl"])
    _, ppk = cp_cpk(mean, sqrt(d["t42_sd"] ** 2 + d["t42_drift"] ** 2 / 12), st["lsl"], st["usl"])
    out.append(
        {
            "row": "ST20 on T-42 (after regrind, week 47 window)",
            "station": "ST20",
            "parameter": st["param"],
            "lsl": st["lsl"],
            "usl": st["usl"],
            "mean": round(mean, 2),
            "sd": d["t42_sd"],
            "drift": d["t42_drift"],
            "cp": round(cp, 2),
            "cpk": round(cpk, 2),
            "ppk": round(ppk, 2),
        }
    )
    for r in out:
        cpk_v = r["cpk"]
        assert isinstance(cpk_v, float)
        # A colour within 0.05 of a target can flip on sampling alone: not checked there.
        r["colour"] = colour(cpk_v)
        r["colour_checked"] = min(abs(cpk_v - 1.67), abs(cpk_v - 1.33)) > 0.05
    return out


def main() -> int:
    key = rows()
    print(f"{'Row':48} {'Cp':>5} {'Cpk':>5} {'Ppk':>5}  colour")
    for r in key:
        flag = "" if r["colour_checked"] else " (borderline, not checked)"
        print(f"{r['row']:48} {r['cp']:5.2f} {r['cpk']:5.2f} {r['ppk']:5.2f}  {r['colour']}{flag}")
    if "--write" in sys.argv:
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(
            json.dumps(
                {
                    "source": "database/seeds/demo_brk220/scenario.toml",
                    "tolerance": TOLERANCE,
                    "rows": key,
                },
                indent=2,
            )
            + "\n"
        )
        print(f"\nwrote {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
