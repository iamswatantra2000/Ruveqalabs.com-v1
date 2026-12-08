"""Paths to Tanvi's demo plant (database/seeds/demo_brk220). `broken/` is committed; `out/` is
generated (CI runs generate.py first; locally: see the seed README)."""

import json
from functools import cache
from pathlib import Path
from typing import Any

import pytest

DEMO = Path(__file__).resolve().parents[2] / "database" / "seeds" / "demo_brk220"
BROKEN = DEMO / "broken"
WEEK47 = DEMO / "out" / "line3_mes_week47.xlsx"
WEEK47_FIXED = DEMO / "out" / "line3_mes_week47_fixed.xlsx"

needs_generated = pytest.mark.skipif(
    not WEEK47_FIXED.exists(),
    reason="demo workbooks not generated: cd backend && "
    "uv run --group seed python ../database/seeds/demo_brk220/generate.py",
)


@cache
def expected() -> dict[str, Any]:
    data: dict[str, Any] = json.loads((DEMO / "expected_validation.json").read_text())
    return data


def issue_key(i: dict[str, Any]) -> tuple[Any, ...]:
    return (i["level"], i.get("sheet"), i.get("row"), i.get("column"), i["code"])


@cache
def answer_key() -> dict[str, Any]:
    """Tanvi's answer key for NCR-MNS-2026-014 / CC-2026-118 (committed; written by generate.py)."""
    data: dict[str, Any] = json.loads((DEMO / "answer_key.json").read_text())
    return data
