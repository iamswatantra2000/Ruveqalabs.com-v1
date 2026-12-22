"""Writes evals/cases/002 to 030: fake plants with one planted cause each (plant_sim.py).

Each case's "expected" is written here from the planted cause, before and apart from any run of
the app, so the app is checked against what really happened. Run after changing a case:

    python3 evals/runner/make_cases.py

Kinds covered: a parameter outside its limit after a tool change, a material lot, one of several
machines, a worn tool, an operator, an inspector letting parts through, decoys that ran clean
before (must be ruled out), lot-only plants, too few lots, and plants with no real cause.
"""

import copy
import json
from pathlib import Path
from typing import Any

OUT = Path(__file__).resolve().parents[1] / "cases"


def plant(prefix: str, parts: int = 3000, **extra: Any) -> dict[str, Any]:
    """A four-station line: ST10 and ST20 measured, ST30 manual, ST40 inspection."""
    p: dict[str, Any] = {
        "prefix": prefix,
        "start": "2026-11-16T06:00:00",
        "parts": parts,
        "cycle_s": 60,
        "stations": [
            {
                "name": "ST10",
                "machines": ["M-10"],
                "tool": "D-11",
                "operators": {"A": "OP11", "B": "OP12", "C": "OP13"},
                "param": {
                    "name": "force",
                    "unit": "kN",
                    "lsl": 280,
                    "usl": 340,
                    "mean": 310,
                    "sd": 6,
                },
            },
            {
                "name": "ST20",
                "machines": ["M-20"],
                "tool": "T-21",
                "operators": {"A": "OP21", "B": "OP22", "C": "OP23"},
                "param": {
                    "name": "force",
                    "unit": "kN",
                    "lsl": 160,
                    "usl": 195,
                    "mean": 180,
                    "sd": 3,
                },
            },
            {"name": "ST30", "operators": {"A": "OP31", "B": "OP32", "C": "OP33"}, "offset_s": 120},
            {"name": "ST40", "operators": {"A": "OP41", "B": "OP42", "C": "OP43"}, "offset_s": 240},
        ],
        "materials": [{"type": "coil", "lots": [[0, "CL-100"], [600, "CL-101"]]}],
        "inspection": {
            "station": "ST40",
            "check_code": "VIS",
            "inspectors": {"A": "QI1", "B": "QI2", "C": "QI3"},
        },
    }
    p.update(extra)
    return p


def st(p: dict[str, Any], name: str) -> dict[str, Any]:
    return next(s for s in p["stations"] if s["name"] == name)


CASES: list[dict[str, Any]] = []


def case(
    id_: str,
    title: str,
    p: dict[str, Any],
    defect: dict[str, Any],
    expected: dict[str, Any],
    returned: int = 12,
    seed: int = 0,
    unit: str = "part",
    why: str = "",
) -> None:
    CASES.append(
        {
            "id": id_,
            "kind": "sim",
            "title": title,
            "why": why,
            "seed": seed or 20261200 + len(CASES),
            "unit": unit,
            "returned": returned,
            "plant": p,
            "defect": defect,
            "expected": expected,
        }
    )


def d(code: str, causes: list[dict[str, Any]], base: float = 0.0002) -> dict[str, Any]:
    return {"code": code, "base_rate": base, "causes": causes}


# A. A parameter goes outside its limit after a tool change (the BRK-220 pattern, new plants).
for id_, title, station, tool, prm, side, shifted, lim_key in [
    (
        "002-press-force-after-die-change",
        "Cracks after die change at ST20, force above limit",
        "ST20",
        "T-22",
        "force",
        "above",
        194,
        "usl",
    ),
    (
        "003-weld-current-after-tip-change",
        "Weak welds after electrode tip change, current below limit",
        "ST10",
        "D-12",
        "current",
        "below",
        9.6,
        "lsl",
    ),
    (
        "004-torque-after-socket-change",
        "Loose joints after nut-runner socket change, torque above limit",
        "ST20",
        "T-23",
        "torque",
        "above",
        27.6,
        "usl",
    ),
    (
        "005-mould-temp-after-mould-change",
        "Short shots after mould change, melt temperature above limit",
        "ST10",
        "D-13",
        "melt_temp",
        "above",
        248,
        "usl",
    ),
]:
    p = plant(f"{id_[:3]}-")
    s = st(p, station)
    if prm == "current":
        s["param"] = {
            "name": "current",
            "unit": "kA",
            "lsl": 10.0,
            "usl": 12.0,
            "mean": 11.0,
            "sd": 0.25,
        }
    elif prm == "torque":
        s["param"] = {"name": "torque", "unit": "Nm", "lsl": 22, "usl": 28, "mean": 25, "sd": 0.6}
    elif prm == "melt_temp":
        s["param"] = {
            "name": "melt_temp",
            "unit": "C",
            "lsl": 220,
            "usl": 250,
            "mean": 235,
            "sd": 2,
        }
    s["tool_changes"] = [[1800, tool]]
    s["param"]["mean_changes"] = [[1800, shifted]]
    pure = id_.startswith("003")  # only parts outside the limit fail
    causes = [{"when": {f"param:{station}": side}, "rate": 0.6}]
    if not pure:
        causes.append({"when": {f"tool:{station}": tool}, "rate": 0.05})
    case(
        id_,
        title,
        p,
        d("DEF-1", causes),
        {
            "top3": [f"param:{station}:{prm}:{side}"]
            + ([] if pure else [f"tool:{station}:{tool}"]),
            "first": f"param:{station}:{prm}:{side}",
            "not_top3": ["lot:coil:CL-101"],
        },
        why="Only parts outside the limit fail; the new tool moved the mean. The coil lot changed "
        "earlier and ran clean on the old tool.",
    )

# B. A material lot is the cause; nothing else changed.
for id_, title, mtype, lots, badlot in [
    (
        "006-coil-lot-hardness",
        "Cracks from one hard coil lot",
        "coil",
        [[0, "CL-200"], [1000, "CL-201"], [1700, "CL-202"], [2400, "CL-203"]],
        "CL-202",
    ),
    (
        "007-resin-lot-moisture",
        "Splay marks from one wet resin lot",
        "resin",
        [[0, "RS-31"], [800, "RS-32"], [1600, "RS-33"], [2300, "RS-34"]],
        "RS-33",
    ),
    (
        "008-fastener-lot-supplier",
        "Stripped threads from one supplier fastener lot",
        "fastener",
        [[0, "FS-7001"], [1200, "FS-7002"], [2000, "FS-7003"]],
        "FS-7002",
    ),
]:
    p = plant(f"{id_[:3]}-", materials=[{"type": mtype, "lots": lots}])
    case(
        id_,
        title,
        p,
        d("DEF-2", [{"when": {f"lot:{mtype}": badlot}, "rate": 0.15}]),
        {"top3": [f"lot:{mtype}:{badlot}"], "first": f"lot:{mtype}:{badlot}"},
    )

# B2. Lot cause with a decoy tool change at the same time that keeps running clean after the lot.
p = plant(
    "009-",
    materials=[{"type": "coil", "lots": [[0, "CL-300"], [1000, "CL-301"], [1800, "CL-302"]]}],
)
st(p, "ST10")["tool_changes"] = [[950, "D-19"]]
case(
    "009-lot-with-decoy-tool-change",
    "Bad coil lot; a die change at ST10 the same hour is a decoy",
    p,
    d("DEF-2", [{"when": {"lot:coil": "CL-301"}, "rate": 0.15}], base=0.0),
    {
        "top3": ["lot:coil:CL-301"],
        "first": "lot:coil:CL-301",
        "not_top3": ["tool:ST10:D-19"],
        "ruled_out": ["tool:ST10:D-19"],
    },
    why="1,200 parts ran with D-19 on the next coil lot and none failed, so the die must be ruled out.",
)

# C. One machine of several.
p = plant("010-")
st(p, "ST20")["machines"] = ["M-20A", "M-20B"]
case(
    "010-one-of-two-presses",
    "Dents only from press M-20B",
    p,
    d("DEF-3", [{"when": {"machine:ST20": "M-20B"}, "rate": 0.05}]),
    {"top3": ["machine:ST20:M-20B"], "first": "machine:ST20:M-20B"},
)
p = plant("011-")
st(p, "ST10")["machines"] = ["IM-1", "IM-2", "IM-3"]
case(
    "011-one-of-three-moulders",
    "Flash only from moulding machine IM-3",
    p,
    d("DEF-3", [{"when": {"machine:ST10": "IM-3"}, "rate": 0.06}]),
    {"top3": ["machine:ST10:IM-3"], "first": "machine:ST10:IM-3"},
)
p = plant("012-")
s = st(p, "ST20")
s["machines"] = ["M-20A", "M-20B"]
s["param"]["mean_when"] = [{"if": "machine:ST20", "is": "M-20B", "mean": 193}]
case(
    "012-machine-runs-hot",
    "Press M-20B runs near the limit; parts over it crack",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST20": "above"}, "rate": 0.6},
            {"when": {"machine:ST20": "M-20B"}, "rate": 0.04},
        ],
    ),
    {"top3": ["param:ST20:force:above", "machine:ST20:M-20B"]},
)

# D. A worn tool with no measured signal.
for id_, title, station, tool in [
    ("013-worn-punch", "Burrs after a refurbished punch went in at ST20", "ST20", "T-27R"),
    ("014-worn-insert", "Rough bore after a new cutting insert batch at ST10", "ST10", "D-14W"),
]:
    p = plant(f"{id_[:3]}-")
    st(p, station)["tool_changes"] = [[1400, tool]]
    case(
        id_,
        title,
        p,
        d("DEF-4", [{"when": {f"tool:{station}": tool}, "rate": 0.05}]),
        {
            "top3": [f"tool:{station}:{tool}"],
            "first": f"tool:{station}:{tool}",
            "not_top3": ["lot:coil:CL-101"],
        },
    )

# E. An operator.
p = plant("015-")
st(p, "ST30")["operator_runs"] = [{"shift": "C", "from": 900, "to": 2100, "op": "OP39"}]
case(
    "015-new-operator-night-shift",
    "Missing clips when OP39 covers ST30 on shift C for a week",
    p,
    d("DEF-5", [{"when": {"operator:ST30": "OP39"}, "rate": 0.12}]),
    {"top3": ["operator:ST30:OP39"], "first": "operator:ST30:OP39"},
)
p = plant("016-")
st(p, "ST30")["operator_runs"] = [{"shift": "B", "from": 1200, "to": 2400, "op": "OP38"}]
case(
    "016-operator-manual-station",
    "Wrong orientation when OP38 covers ST30 on shift B",
    p,
    d("DEF-5", [{"when": {"operator:ST30": "OP38"}, "rate": 0.12}]),
    {"top3": ["operator:ST30:OP38"], "first": "operator:ST30:OP38"},
)

# F. A cause plus an inspector who lets the parts through (escape).
p = plant("017-")
st(p, "ST20")["tool_changes"] = [[1500, "T-24"]]
p["inspection"]["catch"] = {"QI3": 0.2}
case(
    "017-tool-and-inspector-escape",
    "Burrs from tool T-24; inspector QI3 passes most of them",
    p,
    d("DEF-4", [{"when": {"tool:ST20": "T-24"}, "rate": 0.05}]),
    {"top3": ["tool:ST20:T-24"], "escape": ["inspector:ST40:QI3"]},
)
# 25 returned, not 12: with 12, the weak inspector looks like an ordinary one by chance
# (p about 0.04 for both), so no method could name them without blaming innocent inspectors.
p = plant(
    "018-",
    materials=[{"type": "coil", "lots": [[0, "CL-400"], [1000, "CL-401"], [2600, "CL-402"]]}],
)
p["inspection"]["catch"] = {"QI2": 0.2}
case(
    "018-lot-and-inspector-escape",
    "Cracks from coil CL-401; inspector QI2 passes most of them",
    p,
    d("DEF-2", [{"when": {"lot:coil": "CL-401"}, "rate": 0.08}]),
    {"top3": ["lot:coil:CL-401"], "escape": ["inspector:ST40:QI2"]},
    returned=25,
)
p = plant("019-")
s = st(p, "ST10")
s["tool_changes"] = [[1600, "D-15"]]
s["param"]["mean_changes"] = [[1600, 338]]
p["inspection"]["catch"] = {"QI1": 0.25}
# 25 returned, as 018. Before the 22 Dec fix the 30-point rule missed this even at 40 returned:
# most bad parts are caught in-house, so every miss rate is small.
case(
    "019-param-and-inspector-escape",
    "Force above limit after D-15; inspector QI1 misses them",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST10": "above"}, "rate": 0.5},
            {"when": {"tool:ST10": "D-15"}, "rate": 0.05},
        ],
    ),
    {"top3": ["param:ST10:force:above", "tool:ST10:D-15"], "escape": ["inspector:ST40:QI1"]},
    returned=25,
)

# G. Decoys that must not win.
p = plant(
    "020-",
    other_events=[
        {"type": "alarm", "station": "ST10", "at": 1450, "code": "SLUG"},
        {"type": "maintenance", "station": "ST30", "at": 1520},
    ],
)
st(p, "ST20")["tool_changes"] = [[1500, "T-25"]]
case(
    "020-alarms-on-the-timeline",
    "Tool T-25 is the cause; an alarm and maintenance nearby are not",
    p,
    d("DEF-4", [{"when": {"tool:ST20": "T-25"}, "rate": 0.05}]),
    {"top3": ["tool:ST20:T-25"], "first": "tool:ST20:T-25", "not_top3": ["lot:coil:CL-101"]},
)
p = plant("021-", materials=[{"type": "coil", "lots": [[0, "CL-500"], [1300, "CL-501"]]}])
s = st(p, "ST20")
s["tool_changes"] = [[1800, "T-26"]]
s["param"]["mean_changes"] = [[1800, 194]]
case(
    "021-coil-confound",
    "Coil CL-501 started before the die change and ran clean on the old die",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST20": "above"}, "rate": 0.6},
            {"when": {"tool:ST20": "T-26"}, "rate": 0.05},
        ],
        base=0.0,
    ),
    {
        "top3": ["param:ST20:force:above", "tool:ST20:T-26"],
        "not_top3": ["lot:coil:CL-501"],
        "ruled_out": ["lot:coil:CL-501"],
    },
    why="The BRK-220 trap in a new plant: 500 parts used CL-501 on T-21 without a failure.",
)
p = plant("022-", materials=[{"type": "coil", "lots": [[0, "CL-600"], [1700, "CL-601"]]}])
s = st(p, "ST10")
s["param"] = {"name": "current", "unit": "kA", "lsl": 10.0, "usl": 12.0, "mean": 11.0, "sd": 0.25}
s["tool_changes"] = [[1750, "D-16"]]
s["param"]["mean_changes"] = [[1750, 9.7]]
case(
    "022-current-low-with-lot-decoy",
    "Current low after tip change; coil changed 50 parts earlier",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST10": "below"}, "rate": 0.6},
            {"when": {"tool:ST10": "D-16"}, "rate": 0.05},
        ],
        base=0.0,
    ),
    {"top3": ["param:ST10:current:below", "tool:ST10:D-16"], "not_top3": ["lot:coil:CL-601"]},
)


# H. Plants that track lots only (one row is a lot, not a part).
def lot_plant(prefix: str, n: int) -> dict[str, Any]:
    p = plant(prefix, parts=n, cycle_s=3600)
    p["stations"] = [
        {
            "name": "IM",
            "machines": ["IM-1", "IM-2", "IM-3"],
            "tool": "MO-1",
            "operators": {"A": "OP1", "B": "OP2", "C": "OP3"},
        }
    ]
    p["materials"] = [{"type": "resin", "lots": [[0, "R-1"], [n // 3, "R-2"], [2 * n // 3, "R-3"]]}]
    p["inspection"] = {
        "station": "IM",
        "check_code": "LOT",
        "inspectors": {"A": "QA1", "B": "QA2", "C": "QA3"},
        "catch": {"QA1": 0.0, "QA2": 0.0, "QA3": 0.0},
    }
    return p


p = lot_plant("023-L", 60)
p["stations"][0]["tool_changes"] = [[30, "MO-2"]]
case(
    "023-lot-plant-mould",
    "Lot plant: short shots after mould MO-2",
    p,
    d("DEF-6", [{"when": {"tool:IM": "MO-2"}, "rate": 0.5}], base=0.0),
    {"top3": ["tool:IM:MO-2"], "first": "tool:IM:MO-2"},
    returned=8,
    unit="lot",
)
p = lot_plant("024-L", 9)
p["stations"][0]["tool_changes"] = [[5, "MO-2"]]
case(
    "024-lot-plant-too-few-lots",
    "Lot plant with 9 lots: too few to rank, must say so",
    p,
    d("DEF-6", [{"when": {"tool:IM": "MO-2"}, "rate": 0.7}], base=0.0),
    {"too_few": True},
    returned=2,
    unit="lot",
    why="With 2 bad lots of 9, any split is likely chance; the app must list, not rank.",
)
p = lot_plant("025-L", 90)
case(
    "025-lot-plant-resin",
    "Lot plant: sink marks from resin lot R-2",
    p,
    d("DEF-6", [{"when": {"lot:resin": "R-2"}, "rate": 0.4}], base=0.0),
    {"top3": ["lot:resin:R-2"], "first": "lot:resin:R-2"},
    returned=8,
    unit="lot",
)

# I. No real cause: background defects only. The app must not make one up.
p = plant("026-", parts=4000)
# Before the 22 Dec chance check, 3 of 4 returned parts from one shift ranked that shift's operators.
case(
    "026-no-cause-background",
    "Random background defects only: nothing should be ranked",
    p,
    d("DEF-7", [], base=0.006),
    {"nothing": True},
    returned=4,
)
p = plant("027-")
st(p, "ST20")["tool_changes"] = [[2000, "T-28"]]
case(
    "027-only-two-returned",
    "Clear tool cause with only two returned parts",
    p,
    d("DEF-4", [{"when": {"tool:ST20": "T-28"}, "rate": 0.05}]),
    {"top3": ["tool:ST20:T-28"]},
    returned=2,
)

# J. Harder mixes.
p = plant("028-")
s10, s20 = st(p, "ST10"), st(p, "ST20")
s10["param"]["mean_changes"] = [[1500, 336]]  # drifts too, but harmless
s20["tool_changes"] = [[1500, "T-29"]]
s20["param"]["mean_changes"] = [[1500, 194]]
case(
    "028-two-drifts-one-cause",
    "Both stations drift up at once; only ST20 above limit causes cracks",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST20": "above"}, "rate": 0.6},
            {"when": {"tool:ST20": "T-29"}, "rate": 0.05},
        ],
    ),
    {
        "top3": ["param:ST20:force:above", "tool:ST20:T-29"],
        "first_of": ["param:ST20:force:above", "tool:ST20:T-29"],
    },
)
p = plant("029-")
st(p, "ST20")["tool_changes"] = [[800, "T-30"], [1400, "T-31"], [2200, "T-30"]]
case(
    "029-tool-refitted-later",
    "Tool T-30 fails twice, once at first fit and again when refitted",
    p,
    d("DEF-4", [{"when": {"tool:ST20": "T-30"}, "rate": 0.05}]),
    {"top3": ["tool:ST20:T-30"], "first": "tool:ST20:T-30"},
)
p = plant(
    "030-",
    parts=6000,
    materials=[{"type": "coil", "lots": [[0, "CL-700"], [2000, "CL-701"], [4000, "CL-702"]]}],
)
s = st(p, "ST10")
s["param"]["mean_when"] = [{"if": "lot:coil", "is": "CL-701", "mean": 337}]
case(
    "030-lot-drives-param",
    "Hard coil CL-701 pushes ST10 force over the limit (6,000 parts)",
    p,
    d(
        "DEF-1",
        [
            {"when": {"param:ST10": "above"}, "rate": 0.6},
            {"when": {"lot:coil": "CL-701"}, "rate": 0.03},
        ],
    ),
    {"top3": ["param:ST10:force:above", "lot:coil:CL-701"]},
)


def main() -> None:
    assert len(CASES) == 29, len(CASES)
    for c in CASES:
        out = copy.deepcopy(c)
        (OUT / f"{c['id']}.json").write_text(json.dumps(out, indent=1) + "\n")
    print(f"wrote {len(CASES)} cases to {OUT}")


if __name__ == "__main__":
    main()
