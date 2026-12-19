"""The lot-only fake plant: two moulding machines, lots of 5,000 pieces, no serials. Everything is
made up. Writes lots.csv, mould_changes.csv and answer_key.json next to this file (all committed).

    python3 database/seeds/demo_hsg40/generate.py            # write
    python3 database/seeds/demo_hsg40/generate.py --verify   # compare with what is committed

The answer key is worked out here from the planted events, not by the app."""

import csv
import io
import json
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path

HERE = Path(__file__).parent
START, DAYS = datetime(2026, 11, 2, 6), 24
SHIFT = timedelta(hours=8)
CHANGE = datetime(2026, 11, 19, 9, 30)  # mould M-14 goes into IM-1, in the middle of a lot
NEW_RESIN = datetime(2026, 11, 19, 6)  # red herring: the same morning, but on both machines
HEAD = [
    "Lot No", "Product", "Started", "Finished", "Operation", "Machine", "Mould", "Granulate",
    "MT_ACT", "Qty", "Location", "Checked", "Rejected", "RSN",
]  # fmt: skip


def build() -> dict[str, str]:
    rng = random.Random(20261119)
    rows: list[list[object]] = []
    made: list[dict[str, object]] = []
    number = 100
    for slot in range(DAYS * 3):
        start = START + slot * SHIFT
        if start.weekday() == 6:  # closed on Sundays
            continue
        for machine in ("IM-1", "IM-2"):
            number += 1
            lot, end = f"M-{number}", start + SHIFT
            late = machine == "IM-1" and end > CHANGE
            mould = "M-13" if machine == "IM-2" else "M-14" if start >= CHANGE else "M-12"
            resin = "PP-5524" if start >= NEW_RESIN else f"PP-{5518 + slot // 9}"
            rejected, reason = (rng.randint(9, 24), "SN-03") if late else (0, "")
            if not late and rng.random() < 0.1:
                rejected, reason = rng.randint(1, 3), "FL-01"  # flash: another defect
            fixed = [lot, "HSG-40", f"{start:%Y-%m-%d %H:%M}", f"{end:%Y-%m-%d %H:%M}", "Moulding",
                     machine, mould, resin, f"{rng.gauss(243, 1.2):.1f}"]  # fmt: skip
            shipped = 3000 if start < datetime(2026, 11, 20) else 0
            places = [(5000 - shipped, "WH-A"), (shipped, "CUST")]
            for i, (qty, place) in enumerate(p for p in places if p[0]):
                # The inspection belongs to the lot, so it is written once.
                check = [200, rejected, reason] if i == 0 else ["", "", ""]
                rows.append([*fixed, qty, place, *check])
            made.append({"lot": lot, "start": start, "end": end, "machine": machine,
                         "shipped": shipped, "rejected": rejected, "late": late})  # fmt: skip
    changes = [
        ["2026-11-01 14:00", "Moulding", "IM-1", "M-11", "M-12", "TL1"],
        ["2026-11-01 15:00", "Moulding", "IM-2", "M-09", "M-13", "TL1"],
        [f"{CHANGE:%Y-%m-%d %H:%M}", "Moulding", "IM-1", "M-12", "M-14", "TL2"],
    ]
    suspect = [m for m in made if m["late"]]
    back = [m["lot"] for m in suspect if m["shipped"]]
    key = {
        "returned": back,
        "range": {
            "machine": "IM-1",
            "tool_in": "M-14",
            "lots": [m["lot"] for m in suspect],
            "pieces": 5000 * len(suspect),
            "locations": {
                "WH-A": sum(5000 - int(str(m["shipped"])) for m in suspect),
                "CUST": sum(int(str(m["shipped"])) for m in suspect),
            },
            "rejected_in_house": sum(int(str(m["rejected"])) for m in suspect),
        },
        "cause": "Tool M-14 at Moulding",
        "not_a_cause": "PP-5524",
        "plant": {"lots": len(made), "pieces": 5000 * len(made)},
    }
    return {
        "lots.csv": _csv([HEAD, *rows]),
        "mould_changes.csv": _csv(
            [["When", "Operation", "Machine", "Old mould", "New mould", "By"], *changes]
        ),
        "answer_key.json": json.dumps(key, indent=2) + "\n",
    }


def _csv(rows: list[list[object]]) -> str:
    out = io.StringIO()
    csv.writer(out, lineterminator="\n").writerows(rows)
    return out.getvalue()


if __name__ == "__main__":
    files = build()
    if "--verify" in sys.argv:
        stale = [n for n, text in files.items() if (HERE / n).read_text() != text]
        sys.exit(f"Out of date: {', '.join(stale)}" if stale else 0)
    for name, text in files.items():
        (HERE / name).write_text(text)
