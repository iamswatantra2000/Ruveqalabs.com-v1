"""Step 5: a file we've never seen is matched, read back and checked; nothing is guessed."""

import copy
from datetime import UTC, datetime
from typing import Any

import pytest

from app.core.errors import AppError
from app.modules.ingestion import layouts
from app.modules.ingestion.matched import check_matched
from app.modules.ingestion.reader import Sheet, read_workbook
from app.modules.ingestion.template import Rules, detect
from app.modules.ingestion.validate import Report
from tests.demo_data import BROKEN

NOW = datetime(2026, 12, 7, 10, tzinfo=UTC)
WIDE = """Part ID,Product,Finished,Machine,Mould,Batch,MT_ACT,Judgement,RSN,Empty
HSG40-0047815,HSG-40,21/11/2026 14:05,IM-1,M-12,PP-5521,243.5,OK,,
HSG40-0047816,HSG-40,21/11/2026 14:06,IM-1,M-12,PP-5521,244.1,NG,SN-03,
HSG40-0047817,HSG-40,21/11/2026 14:07,IM-1,M-12,PP-5522,n/a,OK,,
"""


def _csv(text: str, name: str = "im1") -> list[Sheet]:
    return read_workbook(text.encode(), name)[0]


def _fields(match: dict[str, Any], sheet: int = 0) -> dict[str, str | None]:
    return {c["header"]: c["field"] for c in match["sheets"][sheet]["columns"]}


def _answers(match: dict[str, Any], **said: Any) -> list[dict[str, Any]]:
    """What the screen sends: the prefilled matches plus `said` (header -> field or triple)."""
    out = []
    for s in match["sheets"]:
        cols = []
        for c in s["columns"]:
            a = said.get(c["header"], (c["field"], c["name"], c["unit"]))
            field, name, unit = a if isinstance(a, tuple) else (a, None, None)
            cols.append({"key": c["key"], "field": field, "name": name, "unit": unit})
        out.append({"name": s["name"], "skip": s["skip"], "columns": cols})
    return out


def _check(
    sheets: list[Sheet], match: dict[str, Any], rules: Rules | None = None, **kw: Any
) -> Report:
    return check_matched(sheets, [], match, now=NOW, time_zone="Asia/Kolkata", rules=rules, **kw)


MELT = {"MT_ACT": ("measurement", "Melt temperature", "°C"), "RSN": "defect"}


def test_only_unclear_columns_are_asked() -> None:
    m = layouts.propose(_csv(WIDE), [])
    assert not m["answered"]
    assert _fields(m) == {
        "Part ID": "serial", "Product": "part_no", "Finished": "time", "Machine": "machine",
        "Mould": "tool", "Batch": "lot", "MT_ACT": None, "Judgement": "result", "RSN": None,
    }  # fmt: skip
    assert [c["header"] for c in m["sheets"][0]["columns"] if c["asked"]] == ["MT_ACT", "RSN"]


def test_one_wide_row_gives_every_record_and_is_read_back() -> None:
    sheets = _csv(WIDE)
    m = layouts.propose(sheets, [])
    r = _check(sheets, layouts.answer(m, _answers(m, **MELT)))
    assert r.status == "ready" and r.parts == 3
    ev = r.records["production_events"]
    assert sorted(e["event_type"] for e in ev) == ["completed"] * 3 + ["station_pass"] * 3
    assert {e["station"] for e in ev if e["event_type"] == "station_pass"} == {"IM-1"}
    assert ev[0]["ts"] == datetime(2026, 11, 21, 8, 35, tzinfo=UTC)  # 14:05 in India
    got = [(p["parameter"], p["value"], p["unit"]) for p in r.records["process_parameters"]]
    assert got == [("Melt temperature", 243.5, "°C"), ("Melt temperature", 244.1, "°C")]
    assert [q["defect_code"] for q in r.records["quality_results"]] == [None, "SN-03", None]
    assert {x["material_type"] for x in r.records["material_consumption"]} == {"material"}
    first, failed = r.preview[0]["rows"]
    assert (first["row"], failed["row"]) == (2, 3)
    facts = {f["label"]: f.get("value") for f in first["facts"]}
    assert facts["Melt temperature"] == "243.5 °C" and facts["Result"] == "Passed"
    assert {"label": "Defect", "value": "SN-03"} in failed["facts"]


def test_the_next_file_needs_no_matching_and_a_new_column_is_asked_alone() -> None:
    m = layouts.propose(_csv(WIDE), [])
    done = layouts.answer(m, _answers(m, **MELT))
    saved = [{"id": "L", "name": "IM-1 export", "confirmed": True,
              "sheets": layouts.to_save(done, [])}]  # fmt: skip
    again = layouts.propose(_csv(WIDE, "week 48"), saved)
    assert again["answered"] and _fields(again)["RSN"] == "defect"

    lines = WIDE.strip().split("\n")
    more = "\n".join([lines[0] + ",Holding (bar)", *(x + ",62.5" for x in lines[1:])])
    new = layouts.propose(_csv(more), saved)
    asked = [c for c in new["sheets"][0]["columns"] if c["asked"]]
    assert not new["answered"] and [c["header"] for c in asked] == ["Holding (bar)"]
    assert (asked[0]["field"], asked[0]["name"], asked[0]["unit"]) == (
        "measurement", "Holding", "bar",
    )  # fmt: skip
    # The answer joins the layout; an unrelated file does not match it.
    both = layouts.to_save(layouts.answer(new, _answers(new)), saved[0]["sheets"])  # type: ignore[arg-type]
    assert len(both) == 1 and len(both[0]["columns"]) == 10
    assert layouts.propose(_csv("A,B\nx,y\n"), saved)["layout_id"] is None


def test_a_dropped_column_still_loads_and_is_mentioned() -> None:
    m = layouts.propose(_csv(WIDE), [])
    done = layouts.answer(m, _answers(m, **MELT))
    saved = [{"id": "L", "name": "x", "confirmed": True, "sheets": layouts.to_save(done, [])}]
    less = "\n".join(",".join(x.split(",")[:8]) for x in WIDE.strip().split("\n"))
    sheets = _csv(less)
    m2 = layouts.propose(sheets, saved)
    assert m2["answered"]
    r = _check(sheets, m2)
    assert [i.message for i in r.issues if i.code == "column_gone"] == ["RSN isn't in this file."]


@pytest.mark.parametrize(
    ("said", "words"),
    [
        ({"RSN": "ignore"}, "MT_ACT"),
        ({**MELT, "Part ID": "ignore"}, "serial number"),
        ({**MELT, "Finished": "ignore"}, "time"),
        ({**MELT, "RSN": "machine"}, "Two columns"),
        ({**MELT, "MT_ACT": ("measurement", "  ", None)}, "Name what"),
    ],
)
def test_answers_that_dont_describe_a_part_are_refused(said: dict[str, Any], words: str) -> None:
    m = layouts.propose(_csv(WIDE), [])
    answers = _answers(m, **said)
    for s in answers:
        s["columns"] = [c for c in s["columns"] if c["field"]]
    with pytest.raises(AppError) as exc:
        layouts.answer(m, answers)
    assert words in exc.value.message


def test_a_lot_file_is_refused() -> None:
    m = layouts.propose(_csv("Lot No,Finished,Qty\nM-103,2026-11-21 14:05,5000\n"), [])
    with pytest.raises(AppError) as exc:
        layouts.answer(m, _answers(m, **{"Lot No": "serial", "Qty": "ignore"}))
    assert exc.value.code == "lot_as_serial"


def test_result_words_we_dont_know_are_never_guessed() -> None:
    text = "SN,Date,Result\nA1,2026-11-21 14:05,{}\nA2,2026-11-21 14:06,{}\n"
    sheets = _csv(text.format("1", "0"))
    m = layouts.propose(sheets, [])
    assert _fields(m)["Result"] is None  # not clear, so asked
    r = _check(sheets, layouts.answer(m, _answers(m, Result="result")))
    assert [i.code for i in r.issues if i.level == "error"] == ["unknown_result"] * 2

    sheets = _csv(text.format("OK", "BUR-1"))  # a code beside "OK" is a defect code
    m = layouts.propose(sheets, [])
    r = _check(sheets, layouts.answer(m, _answers(m)))
    assert [q["defect_code"] for q in r.records["quality_results"]] == [None, "BUR-1"]


def test_date_and_time_in_two_columns_are_one_time() -> None:
    sheets = _csv("SN;Date;Time\nA1;21.11.2026;2:05 PM\nA2;21.11.2026;14:06:30\n")
    m = layouts.propose(sheets, [])
    assert _fields(m) == {"SN": "serial", "Date": "time", "Time": "clock"}
    r = _check(sheets, layouts.answer(m, _answers(m)))
    assert [e["ts"] for e in r.records["production_events"]] == [
        datetime(2026, 11, 21, 8, 35, tzinfo=UTC), datetime(2026, 11, 21, 8, 36, 30, tzinfo=UTC),
    ]  # fmt: skip


def test_unclear_dates_are_still_asked() -> None:
    sheets = _csv("SN,Date\nA1,05/11/2026 14:05\n")
    m = layouts.answer(layouts.propose(sheets, []), _answers(layouts.propose(sheets, [])))
    r = _check(sheets, m)
    assert r.status == "needs_answer" and r.preview[0]["rows"] == []
    r = _check(sheets, m, read_as={"date_order": "mdy"})
    assert r.records["production_events"][0]["ts"].month == 5


def test_one_part_at_many_stations_is_finished_once() -> None:
    """Tanvi's German-style CSV: one row per station, decimal commas, no header for the app."""
    sheets, _ = read_workbook((BROKEN / "b12_csv_locale.csv").read_bytes(), "press")
    m = layouts.propose(sheets, [])
    assert _fields(m)["Force_kN"] == "measurement" and _fields(m)["Shift"] is None
    r = _check(sheets, layouts.answer(m, _answers(m, Shift="ignore")))
    ev = r.records["production_events"]
    done = [e for e in ev if e["event_type"] == "completed"]
    assert len(done) == r.parts and len({e["serial_no"] for e in done}) == len(done)
    assert {p["value"] for p in r.records["process_parameters"]} >= {319.7, 0.92}
    last = max(e["ts"] for e in ev if e["serial_no"] == done[0]["serial_no"])
    assert done[0]["ts"] == last


def test_a_sheet_of_checks_is_not_a_sheet_of_parts() -> None:
    checks = Sheet(
        "Checks", 1, ["S/N", "Checked at", "Point", "OK/NG", "Staff ID"],
        [(2, ["A1", datetime(2026, 11, 21, 15), "Final", "OK", "QA-7"])],
    )  # fmt: skip
    m = layouts.propose([checks], [])
    assert None not in _fields(m).values()
    r = _check([checks], layouts.answer(m, _answers(m)))
    assert r.records["production_events"] == []
    (q,) = r.records["quality_results"]
    assert (q["station"], q["inspector_id"], q["result"]) == ("Final", "QA-7", "pass")


def test_two_lots_in_a_row_stay_apart() -> None:
    sheets = _csv("SN,Date,Resin lot,Insert lot\nA1,2026-11-21 14:05,R-1,N-9\n")
    m = layouts.propose(sheets, [])
    r = _check(sheets, layouts.answer(m, _answers(m, **{"Resin lot": "lot", "Insert lot": "lot"})))
    got = {(x["material_type"], x["lot_no"]) for x in r.records["material_consumption"]}
    assert got == {("resin", "R-1"), ("insert", "N-9")}


def test_another_plants_qc_sheet_is_not_our_template() -> None:
    assert detect([("QC", ["Part", "When", "Judgement"])]) is None
    assert detect([("QC", ["SerialNo", "ChkPt", "Result", "TS"])]) is not None


@pytest.mark.parametrize(
    ("data", "headers"),
    [
        (b"a;b;c\n1,5;2;3\n4,5;5;6\n", ["a", "b", "c"]),
        (b"sep=|\na|b\n1|2\n", ["a", "b"]),
        ("a\tb\n1\t2\n".encode("utf-16"), ["a", "b"]),
        ("Größe,Stück\n1,2\n".encode("cp1252"), ["Größe", "Stück"]),
        (b"Export of line 3,,\nx,y,y\n1,2,3\n", ["x", "y", "y (2)"]),
        ("序列号,日期\nA1,2026-11-21\n".encode(), ["序列号", "日期"]),
    ],
)
def test_csv_dialects(data: bytes, headers: list[str]) -> None:
    (sheet,), _ = read_workbook(data)
    assert sheet.headers == headers and len(sheet.rows) >= 1


def test_answer_does_not_change_the_stored_match() -> None:
    m = layouts.propose(_csv(WIDE), [])
    before = copy.deepcopy(m)
    layouts.answer(m, _answers(m, **MELT))
    assert m == before


@pytest.mark.parametrize(
    ("header", "want"),
    [
        ("Melt temp (°C)", ("Melt temp", "°C")),
        ("force_kN", ("Force", "kN")),
        ("MT_ACT", None),
        ("Station A", None),
        ("Value (old)", None),
    ],
)
def test_name_and_unit_only_when_the_unit_is_real(header: str, want: Any) -> None:
    assert layouts.name_and_unit(header) == want
