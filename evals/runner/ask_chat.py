"""Scores how the Traceability chat reads typed questions, with the real model on fake data.

Reads database/seeds/ask/chat_questions.json (30 to answer, 11 about
quality, 10 to refuse, 18 follow-ups), types
each one into a running backend (POST /ask/read, so through ai_gateway like the app) and writes a
report. The backend must hold the two fake plants, loaded as in backend/tests/integration.
IDs are read from files, so none is typed on a command line.

    cd backend && uv run python ../evals/runner/ask_chat.py --base http://localhost:8031 \
        --brk id_file --hsg id_file --out ../evals/reports/ask-chat-haiku-5-5.md
"""

import argparse
import json
import statistics
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

import httpx2 as httpx

CASES = Path(__file__).resolve().parents[2] / "database/seeds/ask/chat_questions.json"
GATE = {"answer": 27, "quality": 11, "refuse": 10, "follow_up": 17}


def client(base: str, id_file: str) -> tuple[httpx.Client, str]:
    who = {"employee_id": Path(id_file).read_text().strip()}
    r = httpx.post(f"{base}/auth/sign-in", json=who)
    r.raise_for_status()
    cookie = r.headers["set-cookie"].split(";")[0]
    c = httpx.Client(base_url=base, headers={"cookie": cookie}, timeout=60)
    return c, c.get("/auth/me").json()["plants"][0]["id"]


def wanted(case: dict[str, Any]) -> dict[str, Any]:
    w = case["want"]
    if w is None:
        return {"question": None}
    return {k: w[k] or ("" if k == "value" else None) for k in w}


def main() -> int:
    a = argparse.ArgumentParser()
    for x in ("--base", "--brk", "--hsg", "--out"):
        a.add_argument(x, required=True)
    args = a.parse_args()
    plants = {
        "demo_brk220": client(args.base, args.brk),
        "demo_hsg40": client(args.base, args.hsg),
    }
    cases = json.loads(CASES.read_text())

    def one(case: dict[str, Any]) -> tuple[bool, float, dict[str, Any]]:
        c, plant = plants[case["plant"]]
        body = {"plant_id": plant, "text": case["text"]}
        if last := case.get("last"):
            body["last"] = {**last, "from": last["from"] or None, "to": last["to"] or None}
        began = time.monotonic()
        r = c.post("/ask/read", json=body)
        took = time.monotonic() - began
        got = r.json() if r.status_code == 200 else {"error": r.json()["error"]["code"]}
        want = wanted(case)
        return all(got.get(k, "missing") == v for k, v in want.items()), took, got

    lines, times, passed = [], [], True
    with ThreadPoolExecutor(4) as pool:
        for part, need in GATE.items():
            done = list(pool.map(one, cases[part]))
            right = sum(ok for ok, _, _ in done)
            times += [t for _, t, _ in done]
            passed &= right >= need
            lines.append(f"| {part} | {right} of {len(done)} | {need} |")
            for case, (ok, _, got) in zip(cases[part], done, strict=True):
                if not ok:
                    print("WRONG", case["text"], "\n  want", wanted(case), "\n  got ", got)
                    lines.append(f"| wrong: {case['text']} | {json.dumps(got)} | |")
    slow = sorted(times)[int(len(times) * 0.9) - 1]
    report = [
        f"# How the chat reads questions, {date.today()}",
        "",
        f"**{'Passed' if passed else 'Did not pass'}.** Fake data only, read through `/ask/read`.",
        "",
        "| Part | Right | Needed |",
        "|---|---|---|",
        *lines,
        "",
        f"Time to read one question: half within {statistics.median(times):.1f} s, 9 of 10 within "
        f"{slow:.1f} s, slowest {max(times):.1f} s.",
    ]
    Path(args.out).write_text("\n".join(report) + "\n")
    print("\n".join(report))
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
