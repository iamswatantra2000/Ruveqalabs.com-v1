"""Compare: the replay and the differences, against the answer key in database/seeds/demo_mes,
then the cases where Studio must say "I can't tell" instead of "same"."""

import json
from collections.abc import Callable
from dataclasses import replace
from datetime import UTC, datetime, timedelta
from pathlib import Path

import pytest

from app.core.errors import AppError
from app.modules.studio import readers
from app.modules.studio.compare import Comparison, compare
from app.modules.studio.graph import Station
from app.modules.studio.readers import past_parts
from app.modules.studio.replay import Part, replay

SEEDS = Path(__file__).resolve().parents[3] / "database" / "seeds" / "demo_mes"
KEY = json.loads((SEEDS / "answer_key.json").read_text())
CSV = (SEEDS / "past-parts-st40.csv").read_bytes()


def _st40(name: str) -> Station:
    return next(s for s in readers.read((SEEDS / name).read_bytes()) if s.code == "ST40")


V7, UP = _st40("st40-v7.xml"), _st40("st40-v7-after-upgrade.xml")
V8, V9 = _st40("line3-processes.xml"), _st40("st40-v9-expected.xml")
PARTS, _ = past_parts.read(CSV, "Asia/Kolkata", {"torque_nm", "serial"})


def _cmp(a: Station, b: Station, parts: list[Part] = PARTS) -> Comparison:
    return compare(a, b, parts, ("the old one", "the new one"))


def _edit(st: Station, step: str, **settings: str | None) -> Station:
    def one(s):  # type: ignore[no-untyped-def]
        if s.id != step:
            return s
        both = {**s.settings, **settings}
        return replace(s, settings={k: v for k, v in both.items() if v is not None})

    return replace(st, steps=tuple(map(one, st.steps)))


def test_seven_to_eight_matches_the_key() -> None:
    key = KEY["v7_to_v8"]
    got = _cmp(V7, V8)
    assert got.before and got.after and len(got.before.results) == key["parts"] == len(PARTS)
    assert got.before.stopped is None and got.before.holds == []
    assert got.verdict == "stops" and got.after.stopped is not None
    last = PARTS[got.after.stopped]
    assert (last.serial, len(got.after.results)) == (key["stops_at_part"], key["parts_before_stop"])
    assert last.at.strftime("%Y-%m-%dT%H:%M") == key["stop_time"]
    limits = next(c for c in got.changes if c.kind == "limits")
    assert len(limits.parts) == key["limit_changes"]
    assert (limits.before, limits.after) == ("42 to 46 Nm", "43 to 47 Nm")
    counts = next(c for c in got.changes if c.setting == "on_fail")
    assert (counts.after, counts.parts) == ("Adds to the fail count", ())
    assert counts.effect == "Changes when the station holds"
    assert got.changes[0].title == "New step: Hold station" and got.changes[0].tone == "stops"
    assert "0048411" in (got.why or "") and len(got.fix) == 2


def test_the_upgrade_decides_the_same_but_the_query_is_left_to_check() -> None:
    key = KEY["upgrade"]
    got = _cmp(V7, UP)
    assert got.different == [] and len(got.after.results) == key["parts"]  # type: ignore[union-attr]
    kinds = {c.kind: c for c in got.changes}
    assert set(kinds) == {"names", "source"}
    assert kinds["names"].title == f"{key['renamed_steps']} steps have new names"
    # One recorded reading was used for both, so the replay can't vouch for the new query.
    assert got.verdict == "to_check" and len(got.to_check) == key["moved_queries"]


def test_nine_holds_twice_and_carries_on() -> None:
    key = KEY["v9"]
    got = _cmp(V7, V9)
    assert got.after and got.after.stopped is None and len(got.after.results) == key["parts"]
    assert len(got.after.holds) == key["holds"]
    assert got.verdict == "different" and len(got.different) == KEY["v7_to_v8"]["limit_changes"]
    back = _cmp(V8, V9)
    assert back.title == "The new one no longer stops the station" and back.why is None


def test_the_same_version_and_a_new_name_only() -> None:
    assert (_cmp(V7, V7).verdict, _cmp(V7, V7).changes) == ("same", [])
    named = replace(V7, version=8, steps=(replace(V7.steps[0], title="Scan it"), *V7.steps[1:]))
    got = _cmp(V7, named)
    assert got.verdict == "same" and [c.effect for c in got.changes] == ["No effect on parts"]


@pytest.mark.parametrize(
    "change",
    [
        lambda s: _edit(s, "check_torque", min=None, max=None, value=None, service="ask_mes"),
        lambda s: _edit(s, "check_torque", min="low"),
        lambda s: replace(s, not_read=("Weld: a kind of step Studio doesn't know",)),
        lambda s: replace(s, steps=(replace(s.steps[0], kind="robot"), *s.steps[1:])),
        lambda s: _edit(s, "check_torque", on_fail="n = sqrt(2)", max="45"),
    ],
)
def test_never_says_same_when_it_cannot_know(change: Callable[[Station], Station]) -> None:
    st = change(V7)
    got = _cmp(st, st)
    assert got.different == [] and got.verdict == "to_check" and got.to_check


def test_a_missing_reading_is_said_not_guessed() -> None:
    parts = [Part("1", datetime.now(UTC), {"torque_nm": None}), *PARTS[:3]]
    got = _cmp(V7, V7, parts)
    assert got.verdict == "to_check" and "1 part" in got.to_check[0]


def test_what_people_see_and_what_the_mes_is_told() -> None:
    text = _cmp(V7, _edit(V7, "scrap_part", text="Blue box"))
    assert text.verdict == "same" and text.changes[0].tone == "people"
    told = _cmp(V7, _edit(V7, "send_result", service="other_service"))
    assert told.verdict == "different" and len(told.different) > 4000


def test_a_check_without_a_fail_way_stops_the_part_there() -> None:
    cut = replace(V7, links=tuple(k for k in V7.links if k.when != "fail"))
    run = replay(cut, PARTS)
    bad = next(r for r in run.results if not r.passed)
    assert bad.told == () and "rework" not in bad.steps


def test_a_way_or_a_formula_that_changed_is_never_missed() -> None:
    """Any edit to a step or a link shows up as a change."""
    for s in V9.steps:
        for k in s.settings:
            assert _cmp(V9, _edit(V9, s.id, **{k: "changed"}), PARTS[:5]).changes, (s.id, k)
    for i in range(len(V9.links)):
        cut = replace(V9, links=V9.links[:i] + V9.links[i + 1 :])
        assert _cmp(V9, cut, PARTS[:5]).changes, V9.links[i]


def test_without_past_parts_it_lists_the_changes_only() -> None:
    got = _cmp(V7, V8, [])
    assert got.verdict == "no_parts" and got.changes and all(c.effect is None for c in got.changes)


def test_fifty_thousand_parts_in_time() -> None:
    import time

    t0 = datetime(2026, 1, 1, tzinfo=UTC)
    many = [Part(str(i), t0 + timedelta(seconds=i), {"torque_nm": 44.0}) for i in range(50_000)]
    start = time.monotonic()
    _cmp(V7, V9, many)
    assert time.monotonic() - start < 6


def test_reads_past_parts() -> None:
    assert len(PARTS) == 4812 and PARTS[0].values == {"torque_nm": 45.1}
    assert PARTS[0].at.isoformat() == "2026-11-24T06:00:00+05:30"
    semi, cols = past_parts.read(
        "\ufeffSerial;Time;Torque_Nm;Note\n"
        "B;2026-01-02 06:00;44,5;x\nA;2026-01-01T06:00Z;;y\n".encode(),
        "Europe/Berlin",
        {"torque_nm"},
    )
    assert [(p.serial, p.values["torque_nm"]) for p in semi] == [("A", None), ("B", 44.5)]
    assert cols == ["torque_nm"]


@pytest.mark.parametrize(
    "data, code",
    [
        (b"", "no_columns"),
        (b"PK\x03\x04\x00\xff", "not_parts"),
        (b"a,b\n1,2", "no_columns"),
        (b"serial,time\n1,2026-01-01", "no_values"),
        (b"serial,time,torque_nm\n", "no_parts"),
        (b"serial,time,torque_nm\n1,yesterday,4", "bad_row"),
        (b"serial,time,torque_nm\n1,2026-01-01", "bad_row"),
        (b"serial,time,torque_nm\n,2026-01-01,4", "bad_row"),
    ],
)
def test_past_parts_it_cannot_read(data: bytes, code: str) -> None:
    with pytest.raises(AppError) as exc:
        past_parts.read(data, "UTC", {"torque_nm"})
    assert exc.value.code == code


def test_a_check_that_moved_or_cannot_be_decided_is_never_called_harmless() -> None:
    moved = replace(
        V7,
        steps=tuple(replace(s, id="chk") if s.id == "check_torque" else s for s in V7.steps),
        links=tuple(
            replace(
                k,
                source="chk" if k.source == "check_torque" else k.source,
                target="chk" if k.target == "check_torque" else k.target,
            )
            for k in V7.links
        ),
    )
    assert _cmp(V7, moved).changes == []  # only its name in the MES
    limits = _cmp(V7, _edit(moved, "chk", min="43", max="47")).changes[0]
    assert len(limits.parts) == KEY["v7_to_v8"]["limit_changes"]
    asks = _cmp(V7, _edit(V7, "check_torque", min=None, max=None, value=None, service="ask"))
    assert {c.tone for c in asks.changes} == {"unknown"} and asks.verdict != "same"
