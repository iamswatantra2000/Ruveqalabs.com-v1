"""Public interface of the eightd module; the only thing other modules may import.

AI drafts of the two 8D sections where judgement is needed (D-003): D4 root cause (strong model)
and D2 problem statement (fast model). Rules, enforced here in code, not trusted to the model:
- The model sees only facts and findings that code computed, each with an id (N…, F…, R…).
- Operator / inspector IDs and the customer name are masked before the call, unmasked after.
- Every sentence must cite at least one known id, and every number in it must appear in what it
  cites; anything else is removed and listed as removed, never shown as fact.
- The draft is stored as AI-sourced and needs a person's Accept before the 8D can go for review.
"""

import re
import uuid
from datetime import UTC, datetime
from typing import Any

from app.core.db import Sessions
from app.core.tenancy import TenantContext
from app.core.times import plant_time
from app.modules.ai_gateway import service as ai

SECTIONS = {
    "D1": "Team",
    "D2": "Problem description",
    "D3": "Containment",
    "D4": "Root cause",
    "D5": "Corrective actions",
    "D6": "Implement and verify",
    "D7": "Prevent recurrence",
    "D8": "Close and recognise",
}
AI_SECTIONS = ("D2", "D4")
FROM_ACTIONS = ("D5", "D6")  # built from the actions list, never typed
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")

SYSTEM = """You are a senior automotive quality engineer drafting one section of a customer 8D
report. You write for the customer's supplier-quality engineer: short, plain, factual sentences.

Hard rules:
- Use only the facts and findings given. Never add a fact, number, date, name or cause that is
  not in them.
- Every sentence cites one or more ids from the lists (N…, F…, F….E…, R…), in "cites".
- Copy numbers exactly as written in what you cite. Do not compute new numbers.
- People are masked as [P1], [P2]…; keep the masks as they are. Describe how the system let a
  person's step fail (training, check method, certification), never blame the person.
- If something an auditor would expect is not in the evidence, put it in "gaps" as a short
  question; do not guess it into a sentence."""

D4_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "sentences": {
            "type": "array",
            "description": "The root-cause statement, occurrence first, then escape.",
            "items": {
                "type": "object",
                "properties": {
                    "part": {"type": "string", "enum": ["occurrence", "escape", "ruled_out"]},
                    "text": {"type": "string"},
                    "cites": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["part", "text", "cites"],
                "additionalProperties": False,
            },
        },
        "whys": {
            "type": "array",
            "description": "5-Why chain for occurrence and for escape, 3-5 steps each.",
            "items": {
                "type": "object",
                "properties": {
                    "part": {"type": "string", "enum": ["occurrence", "escape"]},
                    "why": {"type": "string"},
                    "because": {"type": "string"},
                    "cites": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["part", "why", "because", "cites"],
                "additionalProperties": False,
            },
        },
        "gaps": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["sentences", "whys", "gaps"],
    "additionalProperties": False,
}

D2_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "sentences": {
            "type": "array",
            "description": "Problem statement: what, where, when, how many, how found (3-6).",
            "items": {
                "type": "object",
                "properties": {
                    "text": {"type": "string"},
                    "cites": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["text", "cites"],
                "additionalProperties": False,
            },
        },
        "gaps": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["sentences", "gaps"],
    "additionalProperties": False,
}


def _num(n: int | float) -> str:
    return f"{n:,}"


def _and(items: list[str]) -> str:
    return items[0] if len(items) < 2 else f"{', '.join(items[:-1])} and {items[-1]}"


def _typed_facts(ncr: dict[str, Any]) -> dict[str, str]:
    """N3, N4 and N9 when the parts were typed, not traced: pieces and lots, no process data."""
    out: dict[str, str] = {}
    kind = ncr.get("unit_kind") or "serial"
    back = ncr.get("units") or []
    if back and kind == "lot":
        lots = [f"{_num(u['pieces'])} from lot {u['number']}" for u in back if u.get("pieces")]
        if lots:
            out["N3"] = f"Pieces returned: {_and(lots)} (entered by hand)."
    elif back:
        out["N3"] = (
            f"{len(back)} affected part{'s' if len(back) != 1 else ''} on this NCR: "
            f"{_and([u['number'] for u in back[:10]])}"
            f"{f' and {len(back) - 10} more' if len(back) > 10 else ''} (entered by hand)."
        )
    rng = ncr.get("containment")
    if rng:
        numbers = list(dict.fromkeys(u["number"] for u in rng["units"]))
        name = "Lot" if rng["unit_kind"] == "lot" else "Serial"
        many = len(numbers) != 1
        out["N4"] = (
            f"{name}{'s' if many else ''} {_and(numbers)} {'were' if many else 'was'} blocked, "
            f"{_num(rng['parts'])} pieces in all (entered by hand). "
            f"Why: {rng['candidate']['reason'].rstrip('.')}."
        )
        at = rng["locations"]
        where = {"STOCK": "in stock", "CUST": "at the customer", "SCRAP": "scrapped"}
        out["N9"] = (
            "Where they were when blocked: "
            + _and([f"{_num(at[k])} {say}" for k, say in where.items() if k in at])
            + "."
        )
    return out


def _size(rng: dict[str, Any]) -> str:
    """ "1,246 parts", or "10,000 pieces in 2 lots"."""
    if rng.get("unit_kind") != "lot":
        return f"{_num(rng['parts'])} parts"
    n = len({u["number"] for u in rng.get("units", [])})
    return f"{_num(rng['parts'])} pieces in {_num(n)} lot{'s' if n != 1 else ''}"


def entered_by(
    containment: dict[str, Any] | None, contained_by: str | None, findings: dict[str, Any] | None
) -> dict[str, str]:
    """The sections that rest on facts a person typed, and who typed them ("" if not recorded).
    The customer must be able to tell them from plant records (ADR-014)."""
    out: dict[str, str] = {}
    if (containment or {}).get("by_hand"):
        out["D3"] = contained_by or ""
    typed = [
        f
        for f in (findings or {}).get("factors", [])
        if f["kind"] == "person" and f.get("decision") == "confirmed"
    ]
    if typed:
        out["D4"] = _and(sorted({f["by"] for f in typed if f.get("by")}) or [""])
    return out


def how_known(factor: dict[str, Any], time_zone: str) -> str:
    """Why a cause is believed; for a typed change also when it happened and its proof."""
    c = factor.get("change")
    if not c:
        return str(factor["why"])
    ref = f" Proof: {c['reference']}." if c.get("reference") else ""
    return f"Changed {plant_time(c['at'], time_zone, year=True)}.{ref} {factor['why']}".strip()


def facts(ncr: dict[str, Any]) -> dict[str, str]:
    """N-ids: what code knows about the NCR, as short sentences the model may cite."""
    out: dict[str, str] = {}
    rng = ncr.get("containment")
    by_hand = bool(ncr.get("by_hand") or (rng or {}).get("by_hand"))
    out["N1"] = (
        f"Complaint {ncr.get('complaint_ref') or '(no reference)'} from "
        f"{ncr.get('customer') or 'the customer'}: {ncr.get('description') or ncr['title']}."
    )
    out["N2"] = (
        f"Part {ncr.get('part_no') or '?'}, "
        f"{'' if by_hand or not ncr.get('line') else 'line ' + ncr['line'] + ', '}defect "
        f"{ncr.get('defect_code') or '?'}"
        f"{' (' + ncr['defect_name'] + ')' if ncr.get('defect_name') else ''}."
    )
    serials = ncr.get("serials") or []
    lots = (ncr.get("unit_kind") or (rng or {}).get("unit_kind")) == "lot"
    if by_hand:
        out |= _typed_facts(ncr)
    elif serials and lots:
        back = [
            u["number"] + (f" ({_num(u['pieces'])} pieces)" if u.get("pieces") else "")
            for u in ncr.get("units") or []
        ]
        more = f" and {len(back) - 10} more" if len(back) > 10 else ""
        out["N3"] = f"Affected lots on this NCR: {_and(back[:10])}{more}."
    elif serials:
        out["N3"] = (
            f"{len(serials)} affected parts on this NCR, serials {serials[0]} to {serials[-1]}."
        )
    if rng and not by_hand:
        c = rng["candidate"]
        ends = (c.get("made_from") or c["from_ts"], c["to_ts"])
        start, end = (plant_time(x, ncr["time_zone"], year=True) for x in ends)
        out["N4"] = (
            f"Suspect range: {_size(rng)}, {c['first_serial']} to "
            f"{c['last_serial']}, made {start} to {end} "
            f"({c['label'].lower() if c.get('kind') == 'manual' else c['label']})."
        )
        if c.get("kind") == "manual":  # the customer should see why, as no tool or lot says it
            out["N4"] += f" Why this range: {c['reason'].removeprefix('Set by hand: ')}"
        if missing := c.get("missing"):
            n = len(serials)
            out["N4"] += (
                f" {n - len(missing)} of the {n} affected {'lots' if lots else 'parts'} share it; "
                f"{_and(missing)} {'do' if len(missing) != 1 else 'does'} not. "
                f"Why it was still chosen: {rng.get('why_not_all', '').rstrip('.')}."
            )
        unit = "lots" if lots else "parts"
        for i, lim in enumerate(rng.get("limits", [])[:3], start=5):
            out[f"N{i}"] = (
                f"{_num(lim['parts'])} {unit} in the range had "
                f"{lim['parameter'].replace('_', ' ')} "
                f"at {lim['station']} {lim['side']} {lim['lim']:g}"
                f"{' ' + lim['unit'] if lim.get('unit') else ''}."
            )
        of = "pieces" if lots else "parts"
        out["N8"] = f"{_num(rng['caught_in_house'])} {of} in the range were caught in house."
        places = rng.get("places", {})
        said = {"customer": " (at the customer)", "scrapped": " (scrapped)"}
        at = [f"{k} {_num(v)}{said.get(places.get(k), '')}" for k, v in rng["locations"].items()]
        where = ", ".join(at)
        out["N9"] = f"Where the suspect parts were when blocked: {where}."
    tasks = ncr.get("tasks") or []
    if tasks:
        done = sum(1 for t in tasks if t["status"] == "done")
        titles = "; ".join(t["title"] for t in tasks)
        out["N10"] = f"Containment tasks: {done} of {len(tasks)} done ({titles})."
    return out


def finding_ids(
    findings: dict[str, Any] | None, time_zone: str, *, confirmed_only: bool
) -> dict[str, str]:
    """F/F.E/R ids from the stored findings, with the text the model may cite."""
    out: dict[str, str] = {}
    if not findings:
        return out
    for f in findings.get("factors", []):
        if confirmed_only and f.get("decision") == "dismissed":
            continue
        tag = "why it escaped" if f["group"] == "escape" else "why it happened"
        basis = (
            "entered by hand by the engineer"
            if f["kind"] == "person"
            else "not scored, too few lots"
            if f["score"] is None
            else f"score {f['score']}"
        )
        out[f["id"]] = f"{f['label']} ({tag}, {basis}): {how_known(f, time_zone)}"
        for e in f.get("evidence", []):
            out[e["id"]] = f"{e['table']} row {e['source_row']}: {e['summary']}"
    for i, r in enumerate(findings.get("ruled_out", []), start=1):
        if r.get("status") != "not_proven":
            out[f"R{i}"] = f"Ruled out: {r['label']}. {r['why']}"
        elif not confirmed_only:  # a draft must not tell the customer it isn't the cause
            out[f"R{i}"] = f"Not proven either way: {r['label']}. {r['why']}"
    for f in findings.get("factors", []):
        if f.get("decision") == "dismissed":
            out[f"{f['id']}-dismissed"] = f"Dismissed by the QE: {f['label']}."
    return out


_NAMED = re.compile(r"^(?:Inspection by (?P<inspector>.+?)|Operator (?P<operator>.+?)) at ")


def for_customer(ncr: dict[str, Any]) -> dict[str, Any]:
    """The NCR as it leaves the plant: people named in the findings become "Inspector A",
    "Operator A" everywhere except the team (D1) and the sign-off. The app keeps their IDs."""
    alias: dict[str, tuple[str, str]] = {}
    seen: dict[str, int] = {}
    for f in (ncr.get("findings") or {}).get("factors", []):
        m = _NAMED.match(f["label"]) if f.get("kind") in ("inspector", "operator") else None
        if m and (who := m["inspector"] or m["operator"]) not in alias:
            role = f["kind"].capitalize()
            seen[role] = n = seen.get(role, 0) + 1
            alias[who] = (role, chr(64 + n) if n <= 26 else str(n))
    if not alias:
        return ncr
    ids = "|".join(re.escape(x) for x in sorted(alias, key=len, reverse=True))
    named = re.compile(rf"(?:\b(inspector|operator)\s+)?(?<!\w)({ids})(?!\w)", re.I)
    known = {k.lower(): v for k, v in alias.items()}

    def sub(m: re.Match[str]) -> str:
        role, letter = known[m[2].lower()]
        return f"{m[1] or role} {letter}"

    def clean(x: Any) -> Any:
        if isinstance(x, str):
            return named.sub(sub, x)
        if isinstance(x, list):
            return [clean(v) for v in x]
        if isinstance(x, dict):
            return {k: clean(v) for k, v in x.items()}
        return x

    report = {k: v if k == "D1" else clean(v) for k, v in (ncr.get("report") or {}).items()}
    actions = [
        a | {k: clean(a.get(k)) for k in ("title", "check", "evidence")}
        for a in ncr.get("actions") or []
    ]
    photos = [p | {"caption": clean(p["caption"])} for p in ncr.get("photos") or []]
    return ncr | {
        "findings": clean(ncr["findings"]), "report": report, "actions": actions, "photos": photos
    }  # fmt: skip


class Mask:
    """Replaces staff IDs and the customer name with tokens, and puts them back. `staff_ids`
    matches the plant's own IDs (masterdata.staff_ids)."""

    def __init__(self, customer: str | None, staff_ids: re.Pattern[str]) -> None:
        self.staff_ids = staff_ids
        self.to_token: dict[str, str] = {}
        self.customer = customer

    def __call__(self, text: str) -> str:
        if self.customer:
            text = text.replace(self.customer, "[CUSTOMER]")

        def sub(m: re.Match[str]) -> str:
            return self.to_token.setdefault(m.group(0), f"[P{len(self.to_token) + 1}]")

        return self.staff_ids.sub(sub, text)

    def undo(self, text: str) -> str:
        for real, token in self.to_token.items():
            text = text.replace(token, real)
        if self.customer:
            text = text.replace("[CUSTOMER]", self.customer)
        return text

    def undo_all(self, x: Any) -> Any:
        if isinstance(x, str):
            return self.undo(x)
        if isinstance(x, list):
            return [self.undo_all(v) for v in x]
        if isinstance(x, dict):
            return {k: self.undo_all(v) for k, v in x.items()}
        return x


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def check(
    items: list[dict[str, Any]], sources: dict[str, str], always: str, text_keys: tuple[str, ...]
) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    """Keep items that cite known ids and whose numbers all appear in what they cite."""
    allowed_always = _numbers(always) | {str(i) for i in range(11)}
    kept, removed = [], []
    for it in items:
        text = " ".join(str(it.get(k, "")) for k in text_keys)
        cites = [c for c in it.get("cites", []) if isinstance(c, str)]
        unknown = [c for c in cites if c not in sources]
        if not cites or unknown:
            removed.append({"text": text, "reason": f"cites {', '.join(unknown) or 'nothing'}"})
            continue
        allowed = allowed_always.union(*(_numbers(sources[c]) for c in cites))
        stray = sorted(_numbers(text) - allowed)
        if stray:
            removed.append(
                {"text": text, "reason": f"number not in its sources: {', '.join(stray)}"}
            )
            continue
        kept.append({**it, "cites": cites})
    return kept, removed


PARTS = {
    "occurrence": "Why it happened",
    "escape": "Why it wasn't caught",
    "ruled_out": "Ruled out",
}
WHY_PARTS = ("occurrence", "escape")


def statement(section: dict[str, Any]) -> str:
    """Plain text of an AI section's sentences, without its 5-Why."""
    sentences = section.get("sentences", [])
    if not any("part" in s for s in sentences):
        return " ".join(s["text"] for s in sentences)
    blocks = []
    for key, head in PARTS.items():
        ss = [s["text"] for s in sentences if s.get("part") == key]
        if ss:
            blocks.append(f"{head}\n{' '.join(ss)}")
    return "\n\n".join(blocks)


def with_whys(body: str, whys: list[dict[str, Any]]) -> str:
    """A section as one text: what it says, then its 5-Why lists."""
    blocks = [body] if body else []
    for part in WHY_PARTS:
        rows = [w for w in whys if w["part"] == part]
        if rows:
            lines = [f"{i}. {w['why']} {w['because']}" for i, w in enumerate(rows, start=1)]
            blocks.append("\n".join([f"5-Why: {PARTS[part].lower()}", *lines]))
    return "\n\n".join(blocks)


def split(section: dict[str, Any]) -> tuple[str, list[dict[str, Any]]]:
    """(text without the 5-Why, the 5-Why rows). Sections saved before the 5-Why had its own
    rows hold it inside the text; an AI draft can still be taken apart, a person's text can't."""
    if "body" in section:
        return section["body"], list(section.get("whys") or [])
    if section.get("source") == "ai" and section.get("sentences"):
        return statement(section), list(section.get("whys") or [])
    return section.get("text") or "", []


def readable(report: dict[str, Any] | None) -> dict[str, Any] | None:
    """The report as screens and files read it: D4 always has `body` and `whys`."""
    if not report or not report.get("D4"):
        return report
    body, whys = split(report["D4"])
    return {**report, "D4": {**report["D4"], "body": body, "whys": whys}}


def edited_whys(old: list[dict[str, Any]], new: list[dict[str, str]]) -> list[dict[str, Any]]:
    """The 5-Why a person saved. A row they left alone keeps its sources; a changed one loses
    them, because nobody checked the new words against those records."""
    cites = {(w["part"], w["why"], w["because"]): w.get("cites") or [] for w in old}
    return [{**w, "cites": cites.get((w["part"], w["why"], w["because"]), [])} for w in new]


def _fake_d4(sources: dict[str, str]) -> dict[str, Any]:
    occ = [k for k, v in sources.items() if re.fullmatch(r"F\d+", k) and "why it happened" in v]
    esc = [k for k, v in sources.items() if re.fullmatch(r"F\d+", k) and "why it escaped" in v]
    sentences = [
        {"part": "occurrence", "text": sources[k].split(" (")[0] + ".", "cites": [k]} for k in occ
    ] + [{"part": "escape", "text": sources[k].split(" (")[0] + ".", "cites": [k]} for k in esc]
    whys = [
        {"part": "occurrence", "why": "Why did it happen?", "because": x["text"], "cites": [k]}
        for k, x in zip(occ[:1], sentences, strict=False)
    ]
    gaps = ["Fake provider: no reasoning was run."]
    return {"sentences": sentences, "whys": whys, "gaps": gaps}


def _fake_d2(sources: dict[str, str]) -> dict[str, Any]:
    return {
        "sentences": [
            {"text": sources[k], "cites": [k]} for k in ("N1", "N2", "N3", "N4") if k in sources
        ],
        "gaps": [],
    }


def d4_prompt(listing: str) -> str:
    """The D4 request; `listing` is the masked "id: text" lines. evals/runner/ai_d4.py uses it."""
    return (
        f"Draft D4 Root cause for this NCR.\n\nFacts and findings:\n{listing}\n\n"
        "Write: (1) why it happened, from the 'why it happened' findings, as a cause chain "
        "(what changed, what it did to the process, how that made the defect); (2) why it "
        "wasn't caught, from the 'why it escaped' findings; (3) one sentence on each ruled-"
        "out factor (R…) saying why it isn't a cause. Then a 5-Why chain for occurrence and "
        "for escape. Put what still needs checking (for example a change record, a first-off "
        "approval, an inspector certificate) in gaps."
    )


async def draft(
    sessions: Sessions,
    ctx: TenantContext,
    *,
    section: str,
    ncr: dict[str, Any],
    findings: dict[str, Any] | None,
    staff_ids: re.Pattern[str],
    user_id: uuid.UUID,
) -> dict[str, Any]:
    """Draft D2 or D4 for one NCR; returns the section to store (source "ai", not accepted)."""
    mask = Mask(ncr.get("customer"), staff_ids)
    sources = facts(ncr)
    sources.pop("N10", None)  # tasks go on being done after the draft: only D3 (live) counts them
    if section == "D4":
        sources |= finding_ids(findings, ncr["time_zone"], confirmed_only=True)
    masked = {k: mask(v) for k, v in sources.items()}
    listing = "\n".join(f"{k}: {v}" for k, v in masked.items())
    if section == "D4":
        prompt = d4_prompt(listing)
        schema, fast, fake = D4_SCHEMA, False, lambda: _fake_d4(masked)
    else:
        prompt = (
            f"Draft D2 Problem description for this NCR (what, where, when, how many, how it "
            f"was found).\n\nFacts:\n{listing}"
        )
        schema, fast, fake = D2_SCHEMA, True, lambda: _fake_d2(masked)
    answer = await ai.structured(
        sessions,
        ctx,
        plant_id=ncr["plant_id"],
        user_id=user_id,
        entity_id=ncr["id"],
        purpose=f"8d.{section}",
        system=SYSTEM,
        prompt=prompt,
        schema=schema,
        fast=fast,
        fake=fake,
    )
    always = sources.get("N2", "")
    sentences, removed = check(
        list(answer.data.get("sentences", [])), masked, mask(always), ("text",)
    )
    whys, removed_w = check(
        list(answer.data.get("whys", [])), masked, mask(always), ("why", "because")
    )

    out = mask.undo_all(
        {
            "source": "ai",
            "model": answer.model,
            "drafted_at": datetime.now(UTC).isoformat(),
            "sentences": sentences,
            "whys": whys,
            "gaps": [g for g in answer.data.get("gaps", []) if isinstance(g, str)],
            "removed": removed + removed_w,
            "accepted": False,
        }
    )
    used = {c for item in out["sentences"] + out["whys"] for c in item["cites"]}
    out["sources"] = {k: v for k, v in sources.items() if k in used}
    out["body"] = statement(out)
    out["text"] = with_whys(out["body"], out["whys"])
    return dict(out)


def d3_text(ncr: dict[str, Any]) -> str:
    """D3 from code: the frozen range and the containment tasks (no AI)."""
    f = facts(ncr)
    return " ".join(f[k] for k in ("N4", "N9", "N10") if k in f)


def _due(d: Any) -> str:
    return d.strftime("%-d %b %Y") if hasattr(d, "strftime") else str(d)


def action_sections(actions: list[Any]) -> dict[str, dict[str, Any]]:
    """D5 and D6 from the CAPA actions (objects with kind, title, owner, due_on, check).

    D5 is the actions themselves, D6 how each will be checked. A section is "accepted" when it is
    complete enough to send: D5 needs a corrective action, D6 a check on every action."""

    def line(i: int, a: Any) -> str:
        return f"{i}. {a.title}. Owner: {a.owner}. Due: {_due(a.due_on)}."

    corrective = [a for a in actions if a.kind == "corrective"]
    preventive = [a for a in actions if a.kind == "preventive"]
    d5: list[str] = []
    if corrective:
        d5 += ["Corrective actions:", *(line(i, a) for i, a in enumerate(corrective, 1))]
    if preventive:
        d5 += ["Preventive actions:", *(line(i, a) for i, a in enumerate(preventive, 1))]
    d6 = [f"{a.title}: {a.check}" if a.check else f"{a.title}: check not set yet" for a in actions]
    return {
        "D5": {"source": "actions", "text": "\n".join(d5), "accepted": bool(corrective)},
        "D6": {
            "source": "actions",
            "text": "\n".join(d6),
            "accepted": bool(actions) and all(a.check for a in actions),
        },
    }
