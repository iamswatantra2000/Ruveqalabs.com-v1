"""Raise NCR, step 1: read a pasted customer complaint into the form's fields (AI, fast model).

The model only copies what the text says. `keep_quoted` then drops any value that does not
appear in the pasted text (serials, reference, part, customer), so a guess never reaches the
form; the person still reviews every field before the NCR is created.
"""

import re
from typing import Any

DEFECTS = {
    "CRK-01": "Crack",
    "SCR-02": "Scratch",
    "DIM-03": "Dimension out of tolerance",
    "BUR-04": "Burr",
}

SYSTEM = """You read a customer quality complaint (an email, a portal message or a report) for a
supplier's quality engineer and copy its key facts into fields.

Rules:
- Copy values exactly as written in the text. Never invent, complete or reformat a value.
- Leave a field as an empty string (or an empty list) when the text does not say it.
- defect_code: pick the one code that matches the defect described, or "" if none fits:
  CRK-01 crack, SCR-02 scratch, DIM-03 dimension out of tolerance, BUR-04 burr.
- description: one or two plain sentences of what the customer saw, where and how many, using
  the customer's own facts only.
- serials: every part serial number listed in the text, exactly as written."""

SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "customer": {"type": "string"},
        "complaint_ref": {"type": "string"},
        "part_no": {"type": "string"},
        "defect_code": {"type": "string", "enum": ["", *DEFECTS]},
        "description": {"type": "string"},
        "serials": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["customer", "complaint_ref", "part_no", "defect_code", "description", "serials"],
    "additionalProperties": False,
}

MAX_TEXT = 20_000
SERIAL = re.compile(r"\b[A-Z0-9]{2,}(?:-[A-Z0-9]+){1,4}\b")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s).strip().lower()


def keep_quoted(data: dict[str, Any], text: str) -> dict[str, Any]:
    """Drop every copied value that the pasted text does not contain."""
    hay = _norm(text)
    out: dict[str, Any] = {}
    for k in ("customer", "complaint_ref", "part_no"):
        v = str(data.get(k) or "").strip()
        out[k] = v if v and _norm(v) in hay else ""
    code = str(data.get("defect_code") or "")
    out["defect_code"] = code if code in DEFECTS else ""
    out["description"] = str(data.get("description") or "").strip()[:4000]
    seen: list[str] = []
    for sn in data.get("serials") or []:
        sn = str(sn).strip()
        if sn and _norm(sn) in hay and sn not in seen:
            seen.append(sn)
    out["serials"] = seen[:500]
    return out


def fake(text: str) -> dict[str, Any]:
    """The test provider: a crude reading, enough to exercise the flow."""
    ref = re.search(r"\b(?:CC|QN|8D)-[\w-]+\b", text)
    part = re.search(r"\b[A-Z]{3}-\d{3}\b", text)
    defect = next((c for c, n in DEFECTS.items() if n.split()[0].lower() in text.lower()), "")
    return {
        "customer": "",
        "complaint_ref": ref.group(0) if ref else "",
        "part_no": part.group(0) if part else "",
        "defect_code": defect,
        "description": text.strip().split("\n")[0][:300],
        "serials": [m for m in SERIAL.findall(text) if any(ch.isdigit() for ch in m[-4:])][:500],
    }
