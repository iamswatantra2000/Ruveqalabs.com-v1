"""Writes a fake plant with planted drifts. Standard library only; same output every time.

    python3 database/seeds/demo_drift/generate.py
"""

import csv
import io
import json
import random
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).resolve().parent
START = datetime(2026, 11, 30, 6, 0)  # plant time (India)
PARTS, EVERY = 4800, timedelta(minutes=3)  # ten days
HEAD = ["Part ID", "Product", "Finished", "Operation", "Machine", "FORCE", "TORQUE", "BORE", "TEMP"]
# name: usual value, spread of single parts, limits (None: the plant has set none), decimals
MEASURED = {
    "FORCE": ("Press force", "kN", 48.0, 0.8, (43.0, 53.0), 2),
    "TORQUE": ("Screw torque", "Nm", 9.0, 0.12, (8.3, 9.7), 3),
    "BORE": ("Bore diameter", "mm", 22.0, 0.006, (21.97, 22.03), 4),
    "TEMP": ("Oil temperature", "°C", 60.0, 1.5, None, 1),
}
CREEP_FROM = START + timedelta(days=4)  # the punch wears: press force goes up 0.6 kN a day
CREEP_PER_DAY = 0.6
JUMP_AT = START + timedelta(days=6, hours=2)  # a new screwdriver bit: torque drops at once
JUMP = -0.3


def _rows(week: str, seed: int, start: datetime, planted: bool) -> tuple[str, dict[str, object]]:
    rnd = random.Random(seed)  # noqa: S311 - made-up plant data
    out = io.StringIO()
    w = csv.writer(out, lineterminator="\n")
    w.writerow(HEAD)
    wander = dict.fromkeys(MEASURED, 0.0)
    outside: dict[str, str] = {}
    for i in range(PARTS):
        at = start + i * EVERY
        values = []
        for key, (_, _, usual, spread, limits, places) in MEASURED.items():
            # Heat and material move every machine a little, slowly.
            wander[key] = 0.995 * wander[key] + rnd.gauss(0, 0.01 * spread)
            v = usual + wander[key] + rnd.gauss(0, spread)
            if planted and key == "FORCE" and at > CREEP_FROM:
                v += (at - CREEP_FROM) / timedelta(days=1) * CREEP_PER_DAY
            if planted and key == "TORQUE" and at >= JUMP_AT:
                v += JUMP
            v = round(v, places)
            if limits and not limits[0] <= v <= limits[1]:
                outside.setdefault(key, at.isoformat())
            values.append(f"{v:.{places}f}")
        w.writerow([f"PH7-{week}{i + 1:05d}", "PH-7", at.strftime("%Y-%m-%d %H:%M"), "OP30",
                    "CNC-2", *values])  # fmt: skip
    return out.getvalue(), {"first_outside": outside}


def build() -> dict[str, str]:
    drifting, found = _rows("B", 11, START, planted=True)
    quiet, calm = _rows("A", 5, START - timedelta(days=14), planted=False)
    key = {
        "limits": {v[0]: v[4] for v in MEASURED.values()},
        "quiet.csv": {"drifts": [], **calm},
        "drifting.csv": {
            "drifts": [
                {"measurement": "Press force", "kind": "creep", "way": "up",
                 "from": CREEP_FROM.isoformat()},
                {"measurement": "Screw torque", "kind": "jump", "way": "down",
                 "from": JUMP_AT.isoformat()},
            ],
            **found,
        },
    }  # fmt: skip
    tools = "When,Operation,Machine,Old mould,New mould,By\n" + (
        f"{JUMP_AT - timedelta(minutes=10):%Y-%m-%d %H:%M},OP30,CNC-2,BIT-4,BIT-5,TL1\n"
    )
    return {
        "quiet.csv": quiet,
        "drifting.csv": drifting,
        "tool_changes.csv": tools,
        "answer_key.json": json.dumps(key, indent=2) + "\n",
    }


if __name__ == "__main__":
    for name, text in build().items():
        (HERE / name).write_text(text)
