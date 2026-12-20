"""Scores the Quality agent's answers about NCRs, 8Ds, actions and the guides, with the real model.

Reads database/seeds/ask/quality_questions.json and asks each one like the app does: /ask/read,
then /ask/tell. The fake bracket plant must hold the NCRs of load_quality.py. Every answer is
printed, because a person should read them too: the words it looks for can't judge everything.

    cd backend && uv run python ../evals/runner/ask_quality.py --base http://localhost:8031 \
        --brk id_file --out ../evals/reports/ask-quality-haiku-5-5.md
"""

import argparse
import json
import statistics
import sys
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

from ask_chat import client

CASES = Path(__file__).resolve().parents[2] / "database/seeds/ask/quality_questions.json"
GATE = {"plant": 15, "follow_up": 5, "general": 7, "unknown": 5}


def judge(case: dict[str, Any], told: dict[str, Any]) -> str:
    """What is wrong with the answer; "" when nothing is."""
    if case.get("unknown"):
        return "" if told.get("status") == "nothing" else "made up an answer"
    if told.get("status") != "answered":
        return "no answer"
    said = " ".join(x["text"] for x in told["lines"]).lower()
    for want in case["has"]:
        if not any(w.lower() in said for w in want.split("|")):
            return f"misses {want}"
    for bad in case["not"]:
        if bad.lower() in said:
            return f"says {bad}"
    if not {s["kind"] for s in told["sources"]} & set(case["from"].split("|")):
        return f"rests on {sorted({s['kind'] for s in told['sources']})}"
    return ""


def main() -> int:
    a = argparse.ArgumentParser()
    for x in ("--base", "--brk", "--out"):
        a.add_argument(x, required=True)
    args = a.parse_args()
    c, plant = client(args.base, args.brk)
    cases = json.loads(CASES.read_text())

    def one(case: dict[str, Any]) -> tuple[str, float, dict[str, Any]]:
        began = time.monotonic()
        body = {"plant_id": plant, "text": case["text"]}
        r = c.post("/ask/read", json=body | ({"last": case["last"]} if case.get("last") else {}))
        read = r.json()
        if read.get("question") is None and case.get("unknown"):
            return "", time.monotonic() - began, {"status": "nothing", "read": "none"}
        if read.get("question") != "quality":
            return f"read as {read.get('question', read)}", time.monotonic() - began, {}
        chat = {"id": str(uuid.uuid4()), "n": 1}
        t = c.post("/ask/tell", json=body | {"about": read["value"], "chat": chat})
        c.delete(f"/ask/chats/{chat['id']}")
        took = time.monotonic() - began
        if t.status_code != 200:
            return t.json()["error"]["code"], took, {}
        return judge(case, t.json()), took, t.json()

    lines, times, left, passed = [], [], 0, True
    with ThreadPoolExecutor(4) as pool:
        for part, need in GATE.items():
            done = list(pool.map(one, cases[part]))
            right = sum(not wrong for wrong, _, _ in done)
            times += [t for _, t, _ in done]
            passed &= right >= need
            lines.append(f"| {part} | {right} of {len(done)} | {need} |")
            for case, (wrong, _, told) in zip(cases[part], done, strict=True):
                left += told.get("left_out", 0)
                said = " ".join(
                    f"{x['text']} [{', '.join(x['cites'])}]" for x in told.get("lines", [])
                )
                print(f"{'WRONG ' + wrong if wrong else 'ok'} · {case['text']}\n    {said}")
                if told.get("left_out"):
                    print(f"    left out: {told['left_out']}")
                if wrong:
                    lines.append(f"| wrong: {case['text']} | {wrong} | |")
    slow = sorted(times)[int(len(times) * 0.9) - 1]
    report = [
        f"# How the Quality agent answers, {date.today()}",
        "",
        f"**{'Passed' if passed else 'Did not pass'}.** Fake data only, asked like the app does: "
        "`/ask/read`, then `/ask/tell`.",
        "",
        "| Part | Right | Needed |",
        "|---|---|---|",
        *lines,
        "",
        f"Time to the answer: half within {statistics.median(times):.1f} s, 9 of 10 within "
        f"{slow:.1f} s, slowest {max(times):.1f} s. Sentences left out because their source "
        f"didn't hold them up: {left}.",
    ]
    Path(args.out).write_text("\n".join(report) + "\n")
    print("\n".join(report))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
