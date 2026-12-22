"""A small fake plant that makes the rows `causes.rank` reads, with one planted cause.

A case file (evals/cases/NNN-*.json, "kind": "sim") describes the plant and what went wrong; this
builds the same rows every time from its seed. The expected answer in the case is written from
the planted cause, never from what the app ranks. Everything is made up.

Plant model:
- parts are made one every `cycle_s` seconds from `start`; shifts A 06-14, B 14-22, C 22-06.
- every part passes every station; a station can have parallel machines (parts alternate), a tool
  that is changed at given part numbers (a tool_change event), one operator per shift, and one
  measured parameter with limits.
- materials are used in lots; a new lot starts at a given part number.
- a part is defective with `base_rate`, or with the rate of a planted cause it matches.
- the inspection station catches a defective part with the inspector's `catch` rate (default 0.7,
  visual inspection); `operator_runs` lets someone cover a shift for a range of parts.
- returned parts: a sample of the defective parts that passed inspection.
"""

import random
from datetime import datetime, timedelta
from typing import Any

JOB = "00000000-0000-0000-0000-00000000e7a1"


def _shift(ts: datetime) -> str:
    return "A" if 6 <= ts.hour < 14 else "B" if 14 <= ts.hour < 22 else "C"


def _active(changes: list[list[Any]], i: int, first: Any) -> Any:
    """The value in force at part i: `first`, then each [from_part, value] once reached."""
    now = first
    for at, value in changes:
        if i >= at:
            now = value
    return now


def build(case: dict[str, Any]) -> tuple[dict[str, list[dict[str, Any]]], list[str]]:
    p = case["plant"]
    rng = random.Random(case["seed"])
    start = datetime.fromisoformat(p["start"])
    n, cycle = p["parts"], p.get("cycle_s", 60)
    stations: list[dict[str, Any]] = p["stations"]
    materials: list[dict[str, Any]] = p.get("materials", [])
    insp = p["inspection"]
    defect = case["defect"]
    rows: dict[str, list[dict[str, Any]]] = {
        k: [] for k in ("parts", "passes", "params", "lots", "events", "checks")
    }
    src = iter(range(2, 10**9))

    for st in stations:  # tool change events
        for at, tool_in in st.get("tool_changes", []):
            ts = start + timedelta(seconds=at * cycle - 120)
            rows["events"].append(
                {
                    "event_type": "tool_change",
                    "station": st["name"],
                    "equipment_id": st.get("machines", [None])[0],
                    "tool_out": _active(st["tool_changes"], at - 1, st.get("tool")),
                    "tool_in": tool_in,
                    "ts_start": ts - timedelta(minutes=15),
                    "ts_end": ts,
                    "code": None,
                    "source_row": next(src),
                    "import_job_id": JOB,
                }
            )
    for ev in p.get("other_events", []):  # alarms, maintenance: on the timeline, not causes
        ts = start + timedelta(seconds=ev["at"] * cycle)
        rows["events"].append(
            {
                "event_type": ev["type"],
                "station": ev["station"],
                "equipment_id": None,
                "tool_out": None,
                "tool_in": None,
                "ts_start": ts,
                "ts_end": None,
                "code": ev.get("code"),
                "source_row": next(src),
                "import_job_id": JOB,
            }
        )

    defective: list[str] = []
    caught: set[str] = set()
    for i in range(n):
        serial = f"{p['prefix']}{i:06d}"
        ts = start + timedelta(seconds=i * cycle)
        shift = _shift(ts)
        rows["parts"].append({"serial_no": serial})
        facts: dict[str, Any] = {"shift": shift}
        for m in materials:
            lot = _active(m["lots"][1:], i, m["lots"][0][1])
            facts[f"lot:{m['type']}"] = lot
            rows["lots"].append(
                {
                    "serial_no": serial,
                    "material_type": m["type"],
                    "lot_no": lot,
                    "ts": ts,
                    "source_row": next(src),
                    "import_job_id": JOB,
                }
            )
        for st in stations:
            name = st["name"]
            machines = st.get("machines")
            machine = machines[i % len(machines)] if machines else None
            tool = _active(st.get("tool_changes", []), i, st.get("tool"))
            op = st.get("operators", {}).get(shift)
            for o in st.get("operator_runs", []):  # someone covers a shift for a while
                if o["shift"] == shift and o["from"] <= i < o["to"]:
                    op = o["op"]
            t = ts + timedelta(seconds=st.get("offset_s", 0))
            rows["passes"].append(
                {
                    "serial_no": serial,
                    "station": name,
                    "equipment_id": machine,
                    "tool_id": tool,
                    "operator_id": op,
                    "ts_start": t - timedelta(seconds=30),
                    "ts": t,
                    "source_row": next(src),
                    "import_job_id": JOB,
                }
            )
            facts[f"machine:{name}"], facts[f"tool:{name}"], facts[f"operator:{name}"] = (
                machine,
                tool,
                op,
            )
            if prm := st.get("param"):
                mean = _active(prm.get("mean_changes", []), i, prm["mean"])
                for cond in prm.get("mean_when", []):  # e.g. a machine or a tool runs hot
                    if facts.get(cond["if"]) == cond["is"]:
                        mean = cond["mean"]
                value = round(rng.gauss(mean, prm["sd"]), 2)
                rows["params"].append(
                    {
                        "serial_no": serial,
                        "station": name,
                        "parameter": prm["name"],
                        "value": value,
                        "unit": prm.get("unit"),
                        "lsl": prm.get("lsl"),
                        "usl": prm.get("usl"),
                        "ts": t,
                        "source_row": next(src),
                        "import_job_id": JOB,
                    }
                )
                usl, lsl = prm.get("usl"), prm.get("lsl")
                facts[f"param:{name}"] = (
                    "above"
                    if usl is not None and value > usl
                    else "below"
                    if lsl is not None and value < lsl
                    else "in"
                )

        rate = defect["base_rate"]
        for cause in defect.get("causes", []):
            if all(facts.get(k) == v for k, v in cause["when"].items()):
                rate = max(rate, cause["rate"])
        is_bad = rng.random() < rate
        if is_bad:
            defective.append(serial)

        who = insp["inspectors"][facts["shift"]]
        catch = insp.get("catch", {}).get(who, insp.get("catch_default", 0.7))
        found = is_bad and rng.random() < catch
        if found:
            caught.add(serial)
        rows["checks"].append(
            {
                "serial_no": serial,
                "station": insp["station"],
                "check_code": insp.get("check_code"),
                "result": "fail" if found else "pass",
                "defect_code": defect["code"] if found else None,
                "inspector_id": who,
                "ts": ts + timedelta(seconds=insp.get("offset_s", 300)),
                "source_row": next(src),
                "import_job_id": JOB,
            }
        )

    escaped = [s for s in defective if s not in caught]
    k = min(case["returned"], len(escaped))
    returned = sorted(rng.sample(escaped, k))
    return rows, returned
