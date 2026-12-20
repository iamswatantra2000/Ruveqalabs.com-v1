"""Small talk is answered without AI; anything with a question in it is not small talk."""

import json
from pathlib import Path

import pytest

from app.modules.ask.smalltalk import KINDS, kind_of, say

EVERYDAY = json.loads((Path(__file__).parents[3] / "database/seeds/ask/everyday.json").read_text())


@pytest.mark.parametrize(
    ("text", "kind"),
    [
        ("hey", "hello"),
        ("Hiiii!!", "hello"),
        ("good morning team", "hello"),
        ("hi, how are you?", "how"),
        ("ok thanks bhai", "thanks"),
        ("great, bye", "bye"),
        ("What can you do?", "about"),
        ("no that's wrong", "sorry"),
        ("👍", "ok"),
        # A question, a number or anything left over goes to the reader.
        ("hey, what is late?", None),
        ("hi ML-8815", None),
        ("8815", None),
        ("help me write D4", None),
        ("not right now", None),
        ("good parts", None),
        ("is it ok", None),
        ("what is wrong", None),
        ("???", None),
        ("", None),
    ],
)
def test_small_talk_is_only_the_whole_message(text: str, kind: str | None) -> None:
    assert kind_of(text) == kind


def test_no_real_question_is_taken_for_small_talk() -> None:
    for part in ("plain", "not_ours"):
        assert [x["text"] for x in EVERYDAY[part] if kind_of(x["text"])] == []
    for x in EVERYDAY["talk"]:
        assert kind_of(x["text"]) in (x["want"], None, "how"), x["text"]


def test_a_greeting_comes_back_as_it_came() -> None:
    assert say("hello", "good morning team")[0] == "Good morning."
    assert say("bye", "ok good night")[0] == "Good night."
    assert all(len(say(k, "x")) == 2 for k in KINDS)
