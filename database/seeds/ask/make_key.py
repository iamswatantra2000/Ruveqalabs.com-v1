"""Answer key for Traceability Q&A (docs/plans/traceability-qa.md): six questions, two fake plants.

Worked out from the plant files themselves, never from the app or its database. From backend/:

    uv run --group seed python ../database/seeds/ask/make_key.py            # write answer_key.json
    uv run --group seed python ../database/seeds/ask/make_key.py --verify   # compare with it

Needs demo_brk220/out (run its generate.py first). All data is fake."""

import csv
import json
import sys
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

import openpyxl

HERE = Path(__file__).resolve().parent
WEEK47 = HERE.parent / "demo_brk220" / "out" / "line3_mes_week47_fixed.xlsx"
HSG40 = HERE.parent / "demo_hsg40"
OUT = HERE / "answer_key.json"
DEFECT = {"cracked": "CRK-01"}  # the word the inspection tablet writes since 12 Nov

Row = dict[str, Any]


def at(text: str) -> datetime:
    for fmt in ("%d-%m-%Y %H:%M:%S", "%d-%m-%Y %H:%M", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    raise ValueError(text)


def iso(text: str) -> str:
    return at(text).isoformat()


def ranked(counts: Counter[str]) -> dict[str, int]:
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def bracket() -> list[Row]:
    book = openpyxl.load_workbook(WEEK47, read_only=True)
    sheets: dict[str, list[Row]] = {}
    for ws in book:
        rows = ws.iter_rows(values_only=True)
        head = [str(h) for h in next(rows)]
        sheets[ws.title] = [dict(zip(head, r, strict=True)) for r in rows]
    parts = {r["SerialNo"]: r for r in sheets["Serials"]}

    def used(lot: str) -> Row:
        rows = [r for r in sheets["Genealogy"] if r["LotNo"] == lot]
        serials = sorted({r["SerialNo"] for r in rows})
        sent = {
            parts[s]["DispNo"] for s in serials if parts[s]["DispNo"] and parts[s]["Loc"] == "CUST"
        }
        return {
            "material": rows[0]["CompType"],
            "pieces": len(serials),
            "first": serials[0],
            "last": serials[-1],
            "from": min(iso(r["TS"]) for r in rows),
            "to": max(iso(r["TS"]) for r in rows),
            "locations": ranked(Counter(parts[s]["Loc"] for s in serials)),
            "customer_dispatch_notes": sorted(sent),
        }

    coil = used("ML-8815")
    moved: Counter[str] = Counter(coil["locations"])
    moved["CUST"] += moved.pop("WH-2")

    one = "BRK220-L3-0047815"
    p = parts[one]
    history = {
        "part_no": p["PartNo"],
        "made_from": iso(p["StartTS"]),
        "made_to": iso(p["EndTS"]),
        "location": p["Loc"],
        "dispatch_note": p["DispNo"],
        "materials": {
            r["CompType"]: r["LotNo"] for r in sheets["Genealogy"] if r["SerialNo"] == one
        },
        "stations": [
            {
                "station": r["Station"],
                "tool": r["DieID"],
                "force": r["Force_kN"],
                "at": iso(r["TS"]),
            }
            for r in sheets["PressLog"]
            if r["SerialNo"] == one
        ],
        "checks": [
            {"station": r["ChkPt"], "passed": r["Result"] == "OK", "at": iso(r["TS"])}
            for r in sheets["QC"]
            if r["SerialNo"] == one
        ],
    }

    since = datetime(2026, 11, 20)
    ran = [r for r in sheets["PressLog"] if r["DieID"] == "T-42" and at(r["TS"]) >= since]
    on_tool = sorted({r["SerialNo"] for r in ran})

    changes = [
        {"out": r["DieOut"], "in": r["DieIn"], "from": iso(r["Start"]), "to": iso(r["End"])}
        for r in sheets["ToolChanges"]
        if r["Station"] == "ST20"
    ]

    def failed_on(day: datetime) -> set[tuple[str, str]]:
        return {
            (r["SerialNo"], DEFECT.get(r["Result"], str(r["Result"])))
            for r in sheets["QC"]
            if r["Result"] != "OK" and day <= at(r["TS"]) < day + timedelta(days=1)
        }

    cracked = {s for s, code in failed_on(datetime(2026, 11, 21)) if code == "CRK-01"}
    fails = failed_on(datetime(2026, 11, 17))
    note = sorted(s for s, r in parts.items() if r["DispNo"] == "DSP-8844")

    return [
        {"question": "lot_used", "ask": "Where did ML-8815 go?", "values": {"lot": "ML-8815"},
         "answer": coil},
        {"question": "lot_used", "ask": "Where did ML-8815 go?", "values": {"lot": "ML-8815"},
         "given": "a newer export says the WH-2 parts are now at CUST; the older one stays loaded",
         "answer": {"pieces": coil["pieces"], "locations": ranked(moved)}},
        {"question": "history", "ask": f"Show me part {one}", "values": {"number": one},
         "answer": history},
        {"question": "tool_parts", "ask": "Which parts ran on T-42 since 20 November?",
         "values": {"tool": "T-42", "from": "2026-11-20"},
         "answer": {"pieces": len(on_tool), "first": on_tool[0], "last": on_tool[-1],
                    "stations": sorted({r["Station"] for r in ran}),
                    "from": min(iso(r["TS"]) for r in ran), "to": max(iso(r["TS"]) for r in ran)}},
        {"question": "tool_changes", "ask": "When was the die changed at ST20?",
         "values": {"station": "ST20"}, "answer": {"changes": changes}},
        {"question": "failures", "ask": "How many cracked parts on 21 November?",
         "values": {"defect": "CRK-01", "from": "2026-11-21", "to": "2026-11-21"},
         "answer": {"pieces": len(cracked)}},
        {"question": "failures", "ask": "Which parts failed on 17 November?",
         "values": {"from": "2026-11-17", "to": "2026-11-17"},
         "answer": {"pieces": len({s for s, _ in fails}),
                    "by_defect": ranked(Counter(code for _, code in fails))}},
        {"question": "dispatch", "ask": "What was on DSP-8844?", "values": {"note": "DSP-8844"},
         "answer": {"pieces": len(note), "first": note[0], "last": note[-1],
                    "part_nos": sorted({parts[s]["PartNo"] for s in note}),
                    "locations": ranked(Counter(parts[s]["Loc"] for s in note)),
                    "date": sorted({at(f"{parts[s]['DispDate']} 00:00").date().isoformat()
                                    for s in note})}},
        {"question": "lot_used", "ask": "Where did ML-8851 go?", "values": {"lot": "ML-8851"},
         "answer": None, "why": "not_found"},
    ]  # fmt: skip


def housing() -> list[Row]:
    with (HSG40 / "lots.csv").open(newline="") as f:
        rows: list[Row] = list(csv.DictReader(f))
    with (HSG40 / "mould_changes.csv").open(newline="") as f:
        changes: list[Row] = list(csv.DictReader(f))

    def total(some: list[Row]) -> Row:
        places: Counter[str] = Counter()
        for r in some:
            places[r["Location"]] += int(r["Qty"])
        return {
            "lots": sorted({r["Lot No"] for r in some}),
            "pieces": sum(places.values()),
            "locations": ranked(places),
        }

    resin = [r for r in rows if r["Granulate"] == "PP-5524"]
    later = [r | {"Location": "CUST"} if r["Lot No"] == "M-191" else r for r in resin]

    lot = [r for r in rows if r["Lot No"] == "M-193"]
    checked = [r for r in lot if r["Checked"]]

    # A lot still running when the mould went in holds pieces from both moulds, so it counts whole
    # (ADR-014), although its own row names the old mould.
    went_in = next(c for c in changes if c["New mould"] == "M-14")
    on_mould = [
        r for r in rows
        if r["Machine"] == went_in["Machine"] and at(r["Finished"]) > at(went_in["When"])
    ]  # fmt: skip
    both = sorted({r["Lot No"] for r in on_mould if at(r["Started"]) < at(went_in["When"])})

    on_im1 = [
        {"out": c["Old mould"], "in": c["New mould"], "from": iso(c["When"])}
        for c in changes
        if c["Machine"] == "IM-1"
    ]

    failed: Counter[str] = Counter()
    for r in rows:
        if r["RSN"] and at(r["Finished"]).date().isoformat() == "2026-11-20":
            failed[r["RSN"]] += int(r["Rejected"])

    return [
        {"question": "lot_used", "ask": "Where did PP-5524 go?", "values": {"lot": "PP-5524"},
         "answer": total(resin)},
        {"question": "lot_used", "ask": "Where did PP-5524 go?", "values": {"lot": "PP-5524"},
         "given": "a newer export says all of lot M-191 is now at CUST; the older one stays loaded",
         "answer": {k: total(later)[k] for k in ("pieces", "locations")}},
        {"question": "history", "ask": "Show me lot M-193", "values": {"number": "M-193"},
         "answer": {"part_no": lot[0]["Product"], "pieces": total(lot)["pieces"],
                    "made_from": iso(lot[0]["Started"]), "made_to": iso(lot[0]["Finished"]),
                    "locations": total(lot)["locations"], "machine": lot[0]["Machine"],
                    "tool": lot[0]["Mould"], "material": lot[0]["Granulate"],
                    "checked": sum(int(r["Checked"]) for r in checked),
                    "rejected": sum(int(r["Rejected"]) for r in checked),
                    "defect": checked[0]["RSN"] or None}},
        {"question": "tool_parts", "ask": "Which lots ran on mould M-14?",
         "values": {"tool": "M-14"}, "answer": total(on_mould) | {"part_of_lot": both}},
        {"question": "tool_changes", "ask": "When was the mould changed on IM-1?",
         "values": {"station": "IM-1"},
         "answer": {"changes": on_im1}},
        {"question": "failures", "ask": "What failed on 20 November?",
         "values": {"from": "2026-11-20", "to": "2026-11-20"},
         "answer": {"pieces": sum(failed.values()), "by_defect": ranked(failed)}},
        {"question": "dispatch", "ask": "What was on DSP-8844?", "values": {"note": "DSP-8844"},
         "answer": None, "why": "no_dispatch_data"},
    ]  # fmt: skip


def build() -> str:
    key = {
        "note": "All data is fake. Times are plant time. "
        "answer null: the app must say it can't answer, and why.",
        "demo_brk220": {"load": ["line3_mes_week47_fixed.xlsx"], "questions": bracket()},
        "demo_hsg40": {"load": ["lots.csv", "mould_changes.csv"], "questions": housing()},
    }
    return json.dumps(key, indent=2) + "\n"


if __name__ == "__main__":
    made = build()
    if "--verify" in sys.argv:
        sys.exit(0 if OUT.read_text() == made else "Out of date: ask/answer_key.json")
    OUT.write_text(made)
