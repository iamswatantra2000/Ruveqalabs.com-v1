"""What the Quality agent may say (ADR-017): every sentence rests on a source that holds it up."""

import re
from datetime import date

import pytest

from app.modules.ask import knowledge
from app.modules.ask.knowledge import GENERAL, Source, checked
from scripts import build_guides

TODAY = date(2026, 12, 20)
SOURCES = [
    Source("C1", "list", "Your NCRs", "NCRs in this plant: 4 in all. Not closed: 4."),
    Source("R1", "ncr", "NCR-MNS-2026-001", "NCR-MNS-2026-001: Cracks. 1,246 parts. Two actions."),
    Source("G1", "guide", "The 8D method", "8D has eight steps. Example: 14 brackets."),
]


def _said(
    *sentences: tuple[str, list[str]], found: bool = True, question: str = "what?"
) -> list[str]:
    data = {"found": found, "sentences": [{"text": t, "cites": c} for t, c in sentences]}
    told = checked(data, question, SOURCES, TODAY)
    return [x.text for x in told.lines] if told.found else []


@pytest.mark.parametrize(
    ("text", "cites", "kept"),
    [
        ("Four NCRs are open.", ["C1"], True),
        ("5 NCRs are open.", ["C1"], False),  # a number its source doesn't hold
        ("Five NCRs are open.", ["C1"], False),  # nor written as a word
        ("4 NCRs are open.", ["R1"], False),  # true, but not from the source it names
        ("1246 parts are suspect on NCR-MNS-2026-001.", ["R1"], True),
        ("2 actions, as of 20 December 2026.", ["R1"], True),
        ("It is open.", [], False),
        ("It is open.", ["R9"], False),
        ("The action on NCR [PERSON 1] is late.", ["R1"], False),  # a name for a number
        ("An 8D starts with D1 and uses a 5-Why.", ["G1"], True),  # names, not counts
        ("PPAP has 18 elements.", [GENERAL], True),
        ("NCR-MNS-2026-001 is fine.", [GENERAL], False),  # never about this plant's records
        ("Ask [PERSON 1].", [GENERAL], False),
        ("Five are open, as a rule.", ["C1", GENERAL], False),
    ],
)
def test_a_sentence_stays_only_when_its_source_holds_it_up(
    text: str, cites: list[str], kept: bool
) -> None:
    assert _said((text, cites)) == ([text] if kept else [])


def test_nothing_is_said_when_the_records_do_not_tell() -> None:
    assert _said(("It is open.", ["C1"]), found=False) == []
    # What is missing may be told, but only from a source.
    data = {
        "found": False,
        "sentences": [
            {"text": "NCR-MNS-2026-001 gives no cost.", "cites": ["R1"]},
            {"text": "It is often high.", "cites": [GENERAL]},
            {"text": "It was 900.", "cites": ["R1"]},
        ],
    }
    told = checked(data, "what did it cost?", SOURCES, TODAY)
    assert not told.found
    assert [x.text for x in told.lines] == ["NCR-MNS-2026-001 gives no cost."]
    # A part number from the question may be repeated; a count from it may not.
    asked = "were 500 parts like 0047815 scrapped?"
    assert _said(("Part 0047815 is on it.", ["R1"]), question=asked)
    assert not _said(("Yes, 500 were scrapped.", ["R1"]), question=asked)
    assert not _said(("0047815 cracked from wear.", [GENERAL]), question=asked)


def test_names_are_hidden_from_the_ai_and_put_back() -> None:
    staff = re.compile(r"\bOP\d+\b")
    mask = knowledge.Mask(staff, {"OEM-A"}, {"Ravi Kumar", "Maintenance", "Tool room team"})
    sent = mask("oem-a asked RAVI KUMAR about maintenance by OP29, and OEM-A-2")
    assert "oem" not in sent.lower().replace("oem-a-2", "") and "ravi" not in sent.lower()
    assert "OP29" not in sent and "maintenance" in sent
    back = mask.undo(sent)
    assert "Ravi Kumar" in back and "OEM-A" in back and "OP29" in back
    assert knowledge.nobody(staff, "Inspection by OP29") == "Inspection by one person"


def test_guides_are_found_and_up_to_date() -> None:
    copy = build_guides.OUT.read_text()
    assert copy == build_guides.build(), "run: uv run python -m scripts.build_guides"
    for asked, page in {
        "how do I raise an NCR?": "product/raise-an-ncr",
        "what is containment?": "product/glossary",
        "how do I do a 5-Why?": "quality/5-why-and-fishbone",
    }.items():
        assert page in [g.page for g in knowledge.find_guides(asked)], asked
    assert knowledge.find_guides("zzz qqq") == []


def test_a_method_in_the_question_is_not_a_part_number() -> None:
    said = _said(("An 8D has eight steps, D0 to D8.", [GENERAL]), question="what is an 8D?")
    assert said == ["An 8D has eight steps, D0 to D8."]
    assert _said(("ML-8815 is fine.", [GENERAL]), question="is ML-8815 ok?") == []
    assert knowledge.find_guides("whats an 8d in simple words")[0].heading == "What 8D is"


def test_an_answer_that_lost_its_first_sentence_is_known() -> None:
    gone = {"text": "It has 14 steps.", "cites": ["R1"]}
    kept = {"text": "It starts with D1.", "cites": ["G1"]}
    for sentences, opens in (([gone, kept], False), ([kept, gone], True)):
        data = {"found": True, "sentences": sentences}
        assert checked(data, "what is an 8D?", SOURCES, TODAY).opens is opens
