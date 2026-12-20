"""Scores the Quality agent on everyday messages: greetings, small talk and plain words.

Reads database/seeds/ask/everyday.json and types each one into a running backend that holds the
fake bracket plant and its NCRs (load_quality.py). Prints every answer, so a person can read them.

    cd backend && uv run python ../evals/runner/ask_everyday.py --base http://localhost:8031 \
        --brk id_file --out ../evals/reports/ask-everyday-haiku-5-5.md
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

import httpx2 as httpx
from ask_chat import client

CASES = Path(__file__).resolve().parents[2] / "database/seeds/ask/everyday.json"
NEEDED = {"talk": 0.95, "plain": 0.9, "not_ours": 1.0}


def say(c: httpx.Client, plant: str, text: str, last: dict[str, Any] | None) -> dict[str, Any]:
    """What the app does with one typed message. `as`: talk kind, question, or "none"."""
    r = c.post("/ask/read", json={"plant_id": plant, "text": text, "last": last})
    if r.status_code != 200:
        return {"as": r.json()["error"]["code"], "said": ""}
    read = r.json()
    q, value = read["question"], read["value"]
    if not q:
        kind = read.get("talk")
        return {"as": kind or "none", "said": " ".join(read.get("say") or [])}
    if read["need"]:
        return {"as": q, "said": "", "need": read["need"], "value": value}
    if q != "quality":
        days = {k: read[k] for k in ("from", "to") if read[k]}
        asked = {"plant_id": plant, "question": q, "value": value, **days}
        a = c.get("/ask/answer", params=asked).json()
        next_last = {"question": q, "value": value, "from": read["from"], "to": read["to"]}
        return {"as": q, "said": f"{a['lead']} {a['rest'] or ''}", "last": next_last}
    body = {"plant_id": plant, "text": text, "about": value}
    r = c.post("/ask/tell", json={**body, "chat": {"id": str(uuid.uuid4()), "n": 1}})
    if r.status_code != 200:
        return {"as": r.json()["error"]["code"], "said": ""}
    told = r.json()
    said = " ".join(x["text"] for x in told["lines"])
    return {"as": q, "status": told["status"], "said": said, "about": value,
            "last": {"question": q, "value": value, "said": said[:1500]}}  # fmt: skip


def main() -> int:
    a = argparse.ArgumentParser()
    for x in ("--base", "--brk", "--out"):
        a.add_argument(x, required=True)
    args = a.parse_args()
    c, plant = client(args.base, args.brk)
    cases = json.loads(CASES.read_text())

    def one(case: dict[str, Any]) -> tuple[float, dict[str, Any]]:
        began = time.monotonic()
        got = say(c, plant, case["text"], None)
        return time.monotonic() - began, got

    def right(part: str, case: dict[str, Any], got: dict[str, Any]) -> bool:
        if part == "talk":
            return bool(got["as"] == case["want"])
        if part == "not_ours":
            return bool(got["as"] == "none")
        found = any(h.lower() in got["said"].lower() for h in case["has"])
        return found and got.get("status", "answered") == "answered"

    lines, read, passed = [], [], True
    with ThreadPoolExecutor(6) as pool:
        for part, need in NEEDED.items():
            done = list(pool.map(one, cases[part]))
            ok = [right(part, x, got) for x, (_, got) in zip(cases[part], done, strict=True)]
            passed &= sum(ok) >= need * len(ok)
            half = statistics.median(t for t, _ in done)
            lines.append(f"| {part} | {sum(ok)} of {len(ok)} | {need:.0%} | {half:.1f} s |")
            read += [f"\n## {part}\n"]
            for fine, case, (_, got) in zip(ok, cases[part], done, strict=True):
                mark = "" if fine else "**WRONG** "
                read.append(f'- {mark}"{case["text"]}" ({got["as"]}): {got["said"] or "–"}')
    read += ["\n## chats\n"]
    for chat in cases["chats"]:
        last = None
        for text in chat:
            got = say(c, plant, text, last)
            last = got.get("last", last)
            read.append(f'- "{text}" ({got["as"]}): {got["said"] or "–"}')
    report = [
        f"# Everyday messages to the Quality agent, {date.today()}",
        "",
        f"**{'Passed' if passed else 'Did not pass'}.** Fake data only.",
        "",
        "| Part | Right | Needed | Half within |",
        "|---|---|---|---|",
        *lines,
        *read,
    ]
    Path(args.out).write_text("\n".join(report) + "\n")
    print("\n".join(report))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
