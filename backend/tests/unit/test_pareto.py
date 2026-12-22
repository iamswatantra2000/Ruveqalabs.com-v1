"""Defect Pareto rules (docs/plans/defect-pareto.md) against the answer key written from the
planted settings (evals/pareto/answer_key.json), plus small hand-made cases."""

import json
from pathlib import Path

import pytest

from app.modules.analytics.pareto import Reject, head, pareto, rising, says, trend

KEY = json.loads(
    (Path(__file__).resolve().parents[3] / "evals" / "pareto" / "answer_key.json").read_text()
)


def _loaded(n: int) -> tuple[list[Reject], dict[str, int]]:
    """The first n files of the key as weekly counts. The week-47 file starts on a Saturday:
    put an arbitrary slice of its parts and dimension rejects in ISO week 46 (the key fixes
    only the file's total, and the rules must not depend on that split)."""
    rejects: list[Reject] = []
    checked: dict[str, int] = {}
    for w in KEY["weeks"][:n]:
        per = {c: sum(s.values()) for c, s in w["rejects"].items()}
        if len(w["iso_weeks"]) == 2:
            early, late = w["iso_weeks"]
            checked[early], checked[late] = 1300, w["parts"] - 1300
            rejects.append(Reject(early, "DIM-03", 2))
            per["DIM-03"] -= 2
            week = late
        else:
            week = w["iso_weeks"][0]
            checked[week] = w["parts"]
        rejects += [Reject(week, c, k) for c, k in per.items()]
    return rejects, checked


def test_pareto_matches_the_key() -> None:
    rejects, checked = _loaded(len(KEY["weeks"]))
    got = [(b.defect, b.parts, b.share, b.running) for b in pareto(rejects, checked)]
    want = [(r["defect"], r["parts"], r["share"], r["running"]) for r in KEY["pareto_all"]]
    assert got == want


@pytest.mark.parametrize("step", range(len(KEY["rising_after"])))
def test_rising_matches_the_key(step: int) -> None:
    want = KEY["rising_after"][step]
    r = rising(*_loaded(step + 1))
    assert r.judged == want["judged"]
    assert sorted(c for c in r.defects if c) == want["rising"]


def test_burrs_marked_on_their_bar_in_week_49() -> None:
    bars = {b.defect: b for b in pareto(*_loaded(3))}
    assert bars["BUR-04"].rising and not bars["CRK-01"].rising
    assert bars["BUR-04"].rate == pytest.approx(1000 * 60 / (9840 + 8909 + 8852), abs=0.01)


def test_trend_has_every_checked_week_and_zero_weeks() -> None:
    pts = trend(*_loaded(4), "BUR-04")
    assert [p.week for p in pts] == ["2026-W46", "2026-W47", "2026-W48", "2026-W49", "2026-W50"]
    assert [p.parts for p in pts] == [0, 0, 0, 60, 0]
    assert pts[3].rate == pytest.approx(1000 * 60 / 8852, abs=0.01)


def test_no_defect_code_is_its_own_bar_never_dropped() -> None:
    checked = {"2026-W01": 1000}
    bars = pareto([Reject("2026-W01", "A", 5), Reject("2026-W01", None, 5)], checked)
    assert [b.defect for b in bars] == ["A", None]  # same count: the coded one first
    assert bars[1].share == 50.0 and bars[1].running == 100.0


def test_busy_week_at_the_same_rate_is_not_rising() -> None:
    checked = {"W1": 1000, "W2": 1000, "W3": 5000}
    rejects = [Reject("W1", "A", 10), Reject("W2", "A", 10), Reject("W3", "A", 50)]
    assert not rising(rejects, checked).defects


def test_double_rate_needs_five_more_parts() -> None:
    checked = {"W1": 1000, "W2": 1000, "W3": 1000}
    base = [Reject("W1", "A", 2), Reject("W2", "A", 2)]
    assert not rising([*base, Reject("W3", "A", 6)], checked).defects  # 3x, only 4 more
    assert rising([*base, Reject("W3", "A", 7)], checked).defects == {"A"}  # 3.5x, 5 more


def test_five_more_parts_needs_double_rate() -> None:
    checked = {"W1": 1000, "W2": 1000, "W3": 1000}
    rejects = [Reject("W1", "A", 20), Reject("W2", "A", 20), Reject("W3", "A", 30)]
    assert not rising(rejects, checked).defects  # 10 more, but 1.5x


def test_new_defect_with_no_history_rises_from_five_parts() -> None:
    checked = {"W1": 1000, "W2": 1000, "W3": 1000}
    assert rising([Reject("W3", "B", 4)], checked).defects == frozenset()
    assert rising([Reject("W3", "B", 5)], checked).defects == {"B"}


def test_one_earlier_week_is_not_judged() -> None:
    r = rising([Reject("W2", "A", 99)], {"W1": 1000, "W2": 1000})
    assert not r.judged and r.week == "W2" and not r.defects


def test_falling_defect_is_not_rising() -> None:
    rejects, checked = _loaded(2)  # cracks fall from 164 to 2
    assert "CRK-01" not in rising(rejects, checked).defects


def test_head_and_sentence() -> None:
    bars = pareto(*_loaded(4))
    assert head(bars) == 3  # 54.9, 74.5, 89.5
    assert says(bars) == "3 defects make 90% of rejected parts."
    one = pareto([Reject("W1", "A", 9), Reject("W1", "B", 1)], {"W1": 100})
    assert says(one) == "1 defect makes 90% of rejected parts."
    assert says([]) == "No rejected parts in this period."


def test_nothing_checked_gives_no_rate() -> None:
    bars = pareto([Reject("W1", "A", 3)], {})
    assert bars[0].rate is None
    assert not rising([Reject("W1", "A", 3)], {}).judged
