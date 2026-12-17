"""Plant settings (ADR-015): staff IDs never reach the AI; serials are read off one example."""

import asyncio
import uuid
from typing import Any

import pytest

from app.modules.ai_gateway import service as ai
from app.modules.eightd import service as eightd
from app.modules.ingestion.validate import serial_problem
from app.modules.masterdata.service import Defects, staff_pattern


@pytest.mark.parametrize(
    ("example", "seen", "text", "left"),
    [
        (None, [], "OP114 set it", " set it"),  # the common shapes, at every plant
        ("E10234", [], "E10234 and e99871 set it", " and  set it"),
        (None, ["E10234", "E1023"], "E10234 set it", " set it"),  # longest first
        (None, ["M. Schmidt"], "Checked by M. Schmidt.", "Checked by ."),
        ("10234", [], "10234 of 1,246 parts", " of 1,246 parts"),
        ("10234", [], "Serial HSG40-10234 stays", "Serial HSG40-10234 stays"),
        (None, ["7"], "7 parts on 7 Dec", "7 parts on 7 Dec"),  # "7" names nobody
        ("A/7-114", [], "A/7-221 set it", " set it"),
    ],
)
def test_staff_ids_are_found(example: str | None, seen: list[str], text: str, left: str) -> None:
    assert staff_pattern(example, seen).sub("", text) == left


def test_another_plants_staff_ids_never_reach_the_ai(monkeypatch: pytest.MonkeyPatch) -> None:
    sent: list[str] = []

    async def structured(*_: Any, **kw: Any) -> Any:
        sent.append(kw["system"] + kw["prompt"])

        class Answer:
            data = {"sentences": [{"text": "[P1] let them through", "cites": ["F1"]}], "gaps": []}
            model = "fake"

        return Answer()

    monkeypatch.setattr(ai, "structured", structured)
    ncr = {"id": uuid.uuid4(), "plant_id": uuid.uuid4(), "title": "t", "time_zone": "Asia/Kolkata"}
    factor = {
        "id": "F1",
        "group": "escape",
        "kind": "inspector",
        "label": "Inspection by E10234",
        "why": "E10234 passed them.",
        "score": 0.9,
    }
    out = asyncio.run(
        eightd.draft(
            None,  # type: ignore[arg-type]
            None,  # type: ignore[arg-type]
            section="D4",
            ncr=ncr,
            findings={"factors": [factor]},
            staff_ids=staff_pattern("E10001", []),
            user_id=uuid.uuid4(),
        )
    )
    assert "E10234" not in sent[0] and "[P1]" in sent[0]
    assert out["sentences"][0]["text"] == "E10234 let them through"


def test_serials_follow_the_example() -> None:
    def code(serial: str, example: str | None = "HSG40-0047815") -> str | None:
        found = serial_problem(serial, example)
        return found[0] if found else None

    assert code("HSG40-0047999") is None
    assert code("HSG4O-0047999") == code("HSG40-00479O9") == "serial_letter_o"
    assert code("HSG40-47999") == "serial_length"
    assert code("BRK-1") == "serial_pattern"
    assert code("anything", None) is None


def test_a_defect_is_one_defect_however_it_is_written() -> None:
    codes = Defects({"CRK-01": "Crack"}, {"crack": "CRK-01", "cracked": "CRK-01"})
    assert codes.code(" Cracked ") == codes.code("crk-01") == "CRK-01"
    assert codes.written("CRACKED") == ["CRACK", "CRACKED", "CRK-01"]
    assert codes.name("CRACKED") == "Crack"
    assert codes.code("SN-03") is None and codes.written("SN-03") == ["SN-03"]
