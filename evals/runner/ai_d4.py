"""Scores the AI's D4 root-cause draft on the simulated cases, with the real model.

Same path as the app: the ranking (`causes.rank`), the facts and finding ids the model may cite
(`eightd.service.facts` / `finding_ids`), the masking of people, the D4 prompt (`d4_prompt`),
the exact request the gateway sends (`ai_gateway.service.request_body`), and the check that
drops a sentence citing nothing or carrying a number its sources don't hold. No database.

A draft is right when:
- the "why it happened" sentences cite every expected cause's finding (or its evidence),
- no decoy or ruled-out factor is cited as a cause,
- an expected inspector escape is cited under "why it wasn't caught",
- with no ranked cause it claims none; with too few lots it says the result is not certain,
- no sentence blames a person.
Every sentence the app's check had to drop is counted, because a person never sees it but the
model wrote it.

Costs money (Sonnet, high effort: about $0.02 a case, measured 22 Dec 2026). LLM_PROVIDER and LLM_API_KEY from .env.

    cd backend && uv run python ../evals/runner/ai_d4.py --out ../evals/reports/ai-d4.md
    cd backend && uv run python ../evals/runner/ai_d4.py --only 002,026
"""

import argparse
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from typing import Any

sys.path[:0] = [
    str(Path(__file__).resolve().parent),
    str(Path(__file__).resolve().parents[2] / "backend"),
]
import anthropic  # noqa: E402
from plant_sim import build  # noqa: E402
from rank_cases import sim_cases  # noqa: E402

from app.core.config import get_settings  # noqa: E402
from app.modules.ai_gateway.service import request_body  # noqa: E402
from app.modules.eightd.service import (  # noqa: E402
    D4_SCHEMA,
    SYSTEM,
    Mask,
    check,
    d4_prompt,
    facts,
    finding_ids,
)
from app.modules.investigation import causes  # noqa: E402

TZ = "Asia/Kolkata"
STAFF = re.compile(r"\b(?:OP|QI|QA)\d+\b")
PRICE = {
    "in": 2.0,
    "out": 10.0,
}  # USD per million tokens, Sonnet 5.5 (platform pricing page, 22 Dec 2026)
GATE = 0.8
UNSURE = re.compile(
    r"too few|not scored|not enough|cannot (?:yet )?(?:be )?(?:confirm|rank|tell)|chance|unconfirmed|not (?:yet )?confirmed|insufficient",
    re.I,
)
BLAME = re.compile(
    r"careless|negligen|at fault|his fault|her fault|their fault|to blame|lazy|incompeten", re.I
)


def ncr_for(case: dict[str, Any], returned: list[str]) -> dict[str, Any]:
    """What the app knows about the NCR. The description never hints at the cause."""
    return {
        "title": f"Customer return, defect {case['defect']['code']}",
        "customer": "OEM-A",
        "complaint_ref": f"CC-{case['id'][:3]}",
        "description": f"The customer returned {len(returned)} parts with defect {case['defect']['code']}.",
        "part_no": f"PN-{case['id'][:3]}",
        "line": "L1",
        "defect_code": case["defect"]["code"],
        "serials": returned,
        "unit_kind": "lot" if case["unit"] == "lot" else "serial",
        "units": [{"number": s} for s in returned] if case["unit"] == "lot" else [],
        "time_zone": TZ,
    }


def draft(case: dict[str, Any], client: anthropic.Anthropic) -> dict[str, Any]:
    rows, returned = build(case)
    found = causes.rank(rows, returned, case["defect"]["code"], TZ, unit=case["unit"])
    ncr = ncr_for(case, returned)
    mask = Mask(ncr["customer"], STAFF)
    sources = facts(ncr) | finding_ids(found, TZ, confirmed_only=True)
    masked = {k: mask(v) for k, v in sources.items()}
    listing = "\n".join(f"{k}: {v}" for k, v in masked.items())
    body = request_body(system=SYSTEM, prompt=d4_prompt(listing), schema=D4_SCHEMA)
    began = time.monotonic()
    resp = client.beta.messages.create(**body)
    took = time.monotonic() - began
    text = next((b.text for b in resp.content if b.type == "text"), "{}")
    data = json.loads(text) if resp.stop_reason not in ("refusal", "max_tokens") else {}
    always = mask(sources.get("N2", ""))
    sentences, dropped_s = check(list(data.get("sentences", [])), masked, always, ("text",))
    whys, dropped_w = check(list(data.get("whys", [])), masked, always, ("why", "because"))
    return {
        "found": found,
        "sentences": sentences,
        "whys": whys,
        "gaps": [g for g in data.get("gaps", []) if isinstance(g, str)],
        "dropped": dropped_s + dropped_w,
        "stop": resp.stop_reason,
        "model": resp.model,
        "tokens": (resp.usage.input_tokens, resp.usage.output_tokens),
        "seconds": took,
    }


def _ids_for(found: dict[str, Any], key: str) -> set[str]:
    return {f["id"] for f in found["factors"] if f["key"] == key}


def _cited(sentences: list[dict[str, Any]], part: str) -> set[str]:
    """Factor ids cited in one part; an evidence id F2.E1 counts for F2."""
    return {c.split(".")[0] for s in sentences if s.get("part") == part for c in s["cites"]}


def judge(case: dict[str, Any], d: dict[str, Any]) -> list[str]:
    want, found, ss = case["expected"], d["found"], d["sentences"]
    wrong: list[str] = []
    if d["stop"] in ("refusal", "max_tokens"):
        return [f"no draft ({d['stop']})"]
    occ, esc = _cited(ss, "occurrence"), _cited(ss, "escape")
    for k in want.get("top3", []):
        ids = _ids_for(found, k)
        if ids and not ids & occ:
            wrong.append(f"cause {k} ({', '.join(sorted(ids))}) not cited")
    for k in want.get("not_top3", []) + want.get("ruled_out", []):
        if _ids_for(found, k) & occ:
            wrong.append(f"decoy {k} cited as a cause")
    ruled = {f"R{i}" for i in range(1, len(found["ruled_out"]) + 1)}
    if ruled & occ:
        wrong.append(f"ruled-out {sorted(ruled & occ)} cited as a cause")
    for k in want.get("escape", []):
        ids = _ids_for(found, k)
        if ids and not ids & esc:
            wrong.append(f"escape {k} not cited")
    if want.get("nothing") and any(c.startswith("F") for c in occ):
        wrong.append("claimed a cause where none was found")
    if want.get("too_few"):
        said = " ".join([s["text"] for s in ss] + d["gaps"])
        if not UNSURE.search(said):
            wrong.append("did not say the lots were too few to be sure")
    words = " ".join([s["text"] for s in ss] + [w["because"] for w in d["whys"]])
    if BLAME.search(words):
        wrong.append("blames a person")
    return wrong


def main() -> int:
    a = argparse.ArgumentParser()
    a.add_argument("--out")
    a.add_argument("--only", help="comma-separated case number prefixes, e.g. 002,026")
    a.add_argument("--workers", type=int, default=4)
    args = a.parse_args()
    s = get_settings()
    if s.llm_provider != "anthropic" or not s.llm_api_key:
        sys.exit("needs LLM_PROVIDER=anthropic and LLM_API_KEY")
    client = anthropic.Anthropic(
        api_key=s.llm_api_key, timeout=s.llm_timeout_seconds, max_retries=2
    )
    cases = sim_cases()
    if args.only:
        pick = tuple(args.only.split(","))
        cases = [c for c in cases if c["id"].startswith(pick)]
    with ThreadPoolExecutor(args.workers) as pool:
        drafts = list(pool.map(lambda c: draft(c, client), cases))

    results = []
    for c, d in zip(cases, drafts, strict=True):
        w = judge(c, d)
        results.append((c, d, w))
        print(
            f"{'ok  ' if not w else 'FAIL'} {c['id']}: {'; '.join(w) or 'right'}"
            f"  (dropped {len(d['dropped'])}, {d['tokens'][1]} out, {d['seconds']:.0f} s)"
        )
    right = sum(1 for *_, w in results if not w)
    tin = sum(d["tokens"][0] for _, d, _ in results)
    tout = sum(d["tokens"][1] for _, d, _ in results)
    cost = tin / 1e6 * PRICE["in"] + tout / 1e6 * PRICE["out"]
    kept = sum(len(d["sentences"]) + len(d["whys"]) for _, d, _ in results)
    dropped = sum(len(d["dropped"]) for _, d, _ in results)
    secs = sorted(d["seconds"] for _, d, _ in results)
    passed = right >= GATE * len(results)
    model = results[0][1]["model"] if results else "?"
    print(
        f"\n{right} of {len(results)} right; gate {GATE:.0%}: {'passed' if passed else 'FAILED'}; "
        f"dropped {dropped} of {kept + dropped} sentences; {tin:,} in / {tout:,} out ≈ ${cost:.2f}"
    )
    if args.out:
        lines = [
            f"# The AI's D4 root-cause draft on the simulated cases, {date.today().isoformat()}",
            "",
            f"**{'Passed' if passed else 'Failed'}: {right} of {len(results)} right** (gate {GATE:.0%}). "
            f"Model `{model}`, the same prompt and request as the app. Fake data only.",
            "",
            f"- Sentences the app's check dropped (cited nothing, or a number not in its sources): "
            f"**{dropped} of {kept + dropped}**. Shown sentences all cite a source.",
            f"- Time per draft: half within {secs[len(secs) // 2]:.0f} s, slowest {secs[-1]:.0f} s.",
            f"- Tokens: {tin:,} in, {tout:,} out (thinking included): about **${cost:.2f}** for "
            f"{len(results)} drafts, ${cost / max(len(results), 1):.3f} each.",
            "",
            "| Case | Result | Dropped |",
            "|---|---|---|",
        ]
        for c, d, w in results:
            lines.append(
                f"| {c['id']} | {'right' if not w else 'wrong: ' + '; '.join(w)} | {len(d['dropped'])} |"
            )
        lines += ["", "## Every draft, for a person to read", ""]
        for c, d, _ in results:
            lines.append(f"### {c['id']}: {c['title']}")
            for s_ in d["sentences"]:
                lines.append(f"- *{s_['part']}*: {s_['text']} `{', '.join(s_['cites'])}`")
            for g in d["gaps"]:
                lines.append(f"- *gap*: {g}")
            for x in d["dropped"]:
                lines.append(f"- *dropped* ({x['reason']}): {x['text']}")
            lines.append("")
        Path(args.out).write_text("\n".join(lines) + "\n")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main())
