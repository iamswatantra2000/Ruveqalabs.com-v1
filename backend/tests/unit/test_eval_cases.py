"""Find cause on the 29 simulated plants in evals/cases (fake data, planted causes, no AI).

Keeps the cases that are right today right, and fails if a known weakness is fixed without
updating KNOWN_WRONG (so the report and README stay true).
"""

import sys
from pathlib import Path
from typing import Any

import pytest

RUNNER = Path(__file__).resolve().parents[3] / "evals" / "runner"
sys.path.insert(0, str(RUNNER))
import rank_cases  # type: ignore[import-not-found]  # noqa: E402

# Found 22 Dec 2026, see evals/reports/find-cause.md. Fixes belong in investigation/causes.py.
KNOWN_WRONG = {
    "018-lot-and-inspector-escape",  # escapes only visible through the returned sample
    "019-param-and-inspector-escape",  # same
    "026-no-cause-background",  # no minimum sample for parts: a chance shift split is ranked
}
CASES = rank_cases.sim_cases()


def test_there_are_29_simulated_cases() -> None:
    assert len(CASES) == 29


@pytest.mark.parametrize("case", CASES, ids=[c["id"] for c in CASES])
def test_case(case: dict[str, Any]) -> None:
    wrong, _ = rank_cases.judge(case)
    if case["id"] in KNOWN_WRONG:
        assert wrong, "now right: remove it from KNOWN_WRONG and update the report"
    else:
        assert not wrong, "; ".join(wrong)
