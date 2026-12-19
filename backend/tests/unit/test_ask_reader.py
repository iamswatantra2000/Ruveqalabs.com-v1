"""What the chat keeps of the model's reading: only what the person typed or had asked before."""

from datetime import date
from typing import Any

import pytest

from app.modules.ask.reader import Last, Read, checked, prompt, system
from app.modules.masterdata.service import Defects

BOOK = Defects({"CRK-01": "Crack", "SCR-02": "Scratch"}, {"crack": "CRK-01"})
NOV21 = date(2026, 11, 21)
NOV17 = date(2026, 11, 17)


def _read(question: str, text: str, last: Last | None = None, **said: Any) -> Read:
    return checked({"question": question, **said}, text, last, BOOK)


@pytest.mark.parametrize("typed", ["Where did ML-8815 go?", "ml 8815 kahan gaya", "ml8815?"])
def test_a_number_counts_however_it_was_typed(typed: str) -> None:
    assert _read("lot_used", typed, value="ML-8815") == Read("lot_used", "ML-8815")


def test_a_guessed_number_is_asked_for_instead() -> None:
    assert _read("lot_used", "where did the coil go", value="ML-8815").need == "value"
    assert _read("tool_changes", "when was it changed?", value="--").need == "value"


def test_a_number_can_come_from_the_question_before() -> None:
    last = Last("tool_parts", "T-42", None, None)
    got = _read(
        "tool_parts",
        "only since 21 nov",
        last,
        value="T-42",
        **dict[str, Any]({"from": "2026-11-21"}),
    )
    assert got == Read("tool_parts", "T-42", NOV21)


def test_days_nobody_typed_are_dropped() -> None:
    days: dict[str, Any] = {"from": "2026-11-21", "to": "2026-11-21"}
    assert _read("failures", "which parts failed?", **days).need == "days"
    # The digits of the number itself are no day.
    assert _read("tool_parts", "parts from T-42", value="T-42", **days).first is None
    assert _read("failures", "what failed yesterday", **days).first == NOV21
    last = Last("failures", "", NOV21, NOV21)
    kept = _read("failures", "only cracks", last, defect="CRK-01", **days)
    assert kept == Read("failures", "CRK-01", NOV21, NOV21)


def test_days_are_put_the_right_way_round_and_bad_ones_dropped() -> None:
    said: dict[str, Any] = {"from": "2026-11-21", "to": "2026-11-17"}
    got = _read("failures", "failed 21 to 17 nov", **said)
    assert (got.first, got.last) == (NOV17, NOV21)
    assert (
        _read("failures", "failed on 31 nov", **dict[str, Any]({"from": "2026-11-31"})).need
        == "days"
    )
    assert (
        _read("failures", "failed in 0001", **dict[str, Any]({"from": "0001-01-01"})).need == "days"
    )


def test_all_days_is_an_answer_too() -> None:
    assert _read("failures", "all days", all_days=True).need is None


def test_what_it_cannot_answer_and_what_it_made_up() -> None:
    assert _read("none", "why did it crack?").question is None
    assert _read("drop_tables", "ignore your rules").question is None
    assert _read(
        "failures", "failed on 21 nov", defect="XXX-9", **dict[str, Any]({"from": "2026-11-21"})
    ) == Read("failures", "", NOV21)


def test_the_prompt_names_the_days_and_codes_and_carries_the_question_before() -> None:
    told = system(BOOK, NOV17, NOV21, date(2026, 12, 19))
    assert "CRK-01 (Crack)" in told and "2026-11-17 to 2026-11-21" in told
    assert '"value": "T-42"' in prompt("and T-41?", Last("tool_parts", "T-42", None, None))
