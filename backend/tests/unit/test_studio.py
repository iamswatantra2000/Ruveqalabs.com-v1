"""Rlabs Studio, pure parts: the reader, the checks and the plain words, against the answer key in
database/seeds/demo_mes (written from what was planted, never from the app)."""

import json
from dataclasses import replace
from pathlib import Path

import pytest

from app.core.errors import AppError
from app.modules.studio import readers, words
from app.modules.studio.checks import find
from app.modules.studio.graph import Link, Station, assignment

SEEDS = Path(__file__).resolve().parents[3] / "database" / "seeds" / "demo_mes"
KEY = json.loads((SEEDS / "answer_key.json").read_text())
LINE = (SEEDS / "line3-processes.xml").read_bytes()

KINDS = {  # the key's words for each rule
    "one_limit": "no upper limit",
    "never_back": "never goes back to zero",
    "never_released": "never released",
}


def _read(name: str) -> list[Station]:
    return readers.read((SEEDS / name).read_bytes())


def _one(body: str, version: str = 'version="1"') -> bytes:
    return (
        f'<plant_process format="demo-mes/1" line="1"><station id="S1" name="One" {version}>'
        f"{body}</station></plant_process>"
    ).encode()


def _error(data: bytes) -> AppError:
    with pytest.raises(AppError) as exc:
        readers.read(data)
    return exc.value


def test_reads_every_station_and_step() -> None:
    got = {s.code: len(s.steps) for s in readers.read(LINE)}
    assert got == KEY["line"]["steps"] and len(got) == KEY["line"]["stations"]
    assert all(s.not_read == () for s in readers.read(LINE))


def test_finds_exactly_what_was_planted() -> None:
    got = sorted(
        [s.code, f.value if f.kind == "never_back" else f.step_id, KINDS[f.kind]]
        for s in readers.read(LINE)
        for f in find(s)
    )
    assert got == sorted(KEY["findings"])


@pytest.mark.parametrize(
    "name", ["st40-v7.xml", "st40-v7-after-upgrade.xml", "st40-v9-expected.xml"]
)
def test_clean_versions_have_no_findings(name: str) -> None:
    assert [f for s in _read(name) for f in find(s)] == []


def test_a_file_cut_off_names_the_station() -> None:
    err = _error((SEEDS / KEY["broken"]["file"]).read_bytes())
    assert err.code == "file_stops" and err.detail["station"] == KEY["broken"]["stops_in"]


@pytest.mark.parametrize("cut", range(60, len(LINE), 611))
def test_a_file_cut_anywhere_is_refused_in_plain_words(cut: int) -> None:
    err = _error(LINE[:cut])
    assert err.code in ("file_stops", "not_a_process"), (cut, err.message)


@pytest.mark.parametrize("encoding", ["utf-8", "utf-16"])
def test_outside_entities_and_bombs_are_refused(encoding: str) -> None:
    bomb = (
        f'<?xml version="1.0" encoding="{encoding}"?>'
        '<!DOCTYPE x [<!ENTITY a "ha"><!ENTITY b "&a;&a;&a;"><!ENTITY f SYSTEM "file:///etc/passwd">]>'
        '<plant_process format="demo-mes/1"><station id="&f;">&b;</station></plant_process>'
    )
    assert _error(bomb.encode(encoding)).code == "unsafe_file"


@pytest.mark.parametrize(
    "data, code",
    [
        (b"", "not_a_process"),
        (b"PK\x03\x04 a spreadsheet", "not_a_process"),
        (b"<html><body/></html>", "not_a_process"),
        (b'<plant_process format="other/9"/>', "not_a_process"),
        (b'<plant_process format="demo-mes/1"/>', "not_a_process"),
        (_one(""), "station_unclear"),
        (_one('<step id="a" kind="scan"/>', ""), "station_unclear"),
        (_one('<step id="a" kind="scan"/><step id="a" kind="scan"/>'), "station_unclear"),
        (_one('<step id="a" kind="scan"/><link from="a" to="gone"/>'), "station_unclear"),
        (_one('<step id="a" kind="scan"/><b></c>'), "file_damaged"),
        (
            _one(f'<step id="b" title="{"x" * 501}"/>'),
            "too_many_steps",
        ),
        (_one("".join(f'<step id="s{i}" kind="scan"/>' for i in range(301))), "too_many_steps"),
    ],
)
def test_what_it_cannot_read_is_refused(data: bytes, code: str) -> None:
    assert _error(data).code == code


def test_what_it_does_not_understand_is_listed() -> None:
    (s,) = readers.read(
        _one('<step id="a" kind="robot" title="Weld" speed="9"/><note>hi</note>'
             '<step id="b" kind="check" title="B" on_fail="run(1)"/><link from="a" to="b"/>')
    )  # fmt: skip
    assert len(s.not_read) == 4 and any("robot" in x for x in s.not_read)
    assert any("run(1)" in x for x in s.not_read)


def test_fingerprint_follows_the_process_not_the_file() -> None:
    (a,) = _read("st40-v7.xml")
    spaced = (SEEDS / "st40-v7.xml").read_text().replace("\n", "\n\n  ")
    assert readers.read(spaced.encode())[0].fingerprint() == a.fingerprint()
    assert Station.from_dict(json.loads(json.dumps(a.to_dict()))) == a
    others = [
        _read(n)[0].fingerprint() for n in ("st40-v7-after-upgrade.xml", "st40-v9-expected.xml")
    ]
    assert len({a.fingerprint(), *others}) == 3
    assert replace(a, links=a.links[::-1]).fingerprint() == a.fingerprint()


def test_paths_that_lead_nowhere_or_never_end() -> None:
    (a,) = _read("st40-v7.xml")
    alone = replace(a, links=tuple(k for k in a.links if k.target != "scrap_part"))
    assert [(f.kind, f.step_id) for f in find(alone)] == [("not_reached", "scrap_part")]
    around = replace(a, links=(*a.links, Link("send_result", "scan_part", "always"),
                               Link("scrap_part", "scan_part", "always")))  # fmt: skip
    assert {f.kind for f in find(around)} == {"no_way_out"}


def test_a_value_nobody_sets() -> None:
    (s,) = readers.read(
        _one(
            '<value name="ok" type="yes/no"/>'
            '<step id="a" kind="check" title="A" value="ok" equals="yes"/>'
        )
    )
    assert [(f.kind, f.value) for f in find(s)] == [("never_set", "ok")]


@pytest.mark.parametrize(
    "text, does",
    [
        ("fail_count = fail_count + 1", ("fail_count", "add")),
        ("fail_count = 0", ("fail_count", "back")),
        ("fail_count = 0.0", ("fail_count", "back")),
        ("fail_count = 10", ("fail_count", "set")),
        ("total = fail_count", ("total", "set")),
        ("a == 1", None),
        ("import os", None),
    ],
)
def test_assignments(text: str, does: tuple[str, str] | None) -> None:
    got = assignment(text)
    assert (got and got[0]) == does


def test_every_step_is_said_in_plain_words() -> None:
    for s in readers.read(LINE):
        for x in s.steps:
            said = words.says(s, x)
            assert said and all(t.endswith(".") for t in said), (s.code, x.id, said)
    st40 = next(s for s in readers.read(LINE) if s.code == "ST40")
    assert words.says(st40, st40.step("check_torque")) == [
        "Checks that the torque is 43 to 47 Nm.",
        "On a fail it adds to the fail count.",
    ]
    assert words.says(st40, st40.step("hold_station")) == [
        "Stops the station when the fail count is 2 or more."
    ]
