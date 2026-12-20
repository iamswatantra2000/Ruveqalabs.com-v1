"""Writes quality_questions.json: questions for the Quality agent about the four fake NCRs that
evals/runner/load_quality.py makes, about the guides, and some it must say it doesn't know.

`has`: each entry must be in the answer; "a|b" means either. `not`: none of these may be. `from`:
the kind of source it must rest on. `unknown`: it must say the records don't tell. Fake data only.

    python database/seeds/ask/make_quality.py
"""

import json
from pathlib import Path

ONE, TWO, THREE = (f"NCR-MNS-2026-00{i}" for i in (1, 2, 3))


def q(text, has, kind="ncr|late|list", no=(), last=None):
    return {"text": text, "has": list(has), "not": list(no), "from": kind, "last": last}


def unknown(text):
    return {"text": text, "unknown": True}


CRACKS = {"question": "quality", "value": f"What caused {ONE}?",
          "said": f"{ONE} was caused by press force above 195 kN at ST20."}  # fmt: skip

TWO_NCRS = {"question": "quality", "value": "What caused the cracks for OEM-A?",
            "said": f"{ONE} has two confirmed causes: press force at ST20 above 195 kN, and tool "
            f"T-42 at ST20. {ONE[:-1]}4 is a newer crack complaint from OEM-A, and no cause is "
            "confirmed for it yet."}  # fmt: skip

PLANT = [
    q("what is late right now?", [TWO, ONE, "force|alarm"]),
    q("how many NCRs are open?", ["4|four"]),
    q("what caused the OEM-A cracks?", ["T-42", "195"]),
    q("who owns the press force alarm action?", ["Ravi Kumar"]),
    q("which NCRs came from delta motors", [TWO], no=[THREE]),
    q("status of NCR-MNS-2026-002?", ["cause|contained"]),
    q("have we had scratches before?", [TWO]),
    q("do we know the cause of the scratches yet?", ["no |not |n’t|n't"]),
    q("what is still open on NCR-MNS-2026-001", ["Ravi Kumar|force", "wear"], no=["Meera Joshi"]),
    q("kaunse actions late hain?", ["force|alarm"], no=["wear limit"]),
    q("how do we know the first 5 parts check works?", ["12|rev 4|set-up|No crack"]),
    q("what is NCR-MNS-2026-003 about?", ["hole"], no=["are closed", "is closed"]),
    q("did the inspection catch the cracks?", ["ST30|no |not |n’t"]),
    q("why did 0047815 crack?", ["195"], kind="ncr|trace"),
    q("what actions does Ravi Kumar have?", ["force"], no=["wear"]),
    q("which parts should my line sort today?", ["WH-2", "FG-07", ONE], "list|ncr"),
    q("when is the 8D for the scratches due?", ["18|December"]),
]
FOLLOW = [
    q("who owns the actions?", ["Ravi Kumar", "Meera Joshi"], last=CRACKS),
    q("is it closed?", ["no|not|open|still"], last=CRACKS),
    q("who is the customer?", ["OEM-A"], last=CRACKS),
    q("who owns the actions?", ["Ravi Kumar"], last=TWO_NCRS),
    q("how do I write D4?", ["cause"], "guide", no=["NCR-MNS"], last=TWO_NCRS),
]
GENERAL = [
    q("what is the difference between corrective and preventive action", ["again|cause"], "guide|general"),
    q("how do I write D4?", ["why"], "guide"),
    q("what is containment?", ["protect|block|suspect"], "guide"),
    q("how do I raise an NCR in this app?", ["New NCR|serial|complaint"], "guide"),
    q("what is Cpk?", ["limit|capab"], "guide|general"),
    q("what does PPAP mean?", ["Production Part Approval"], "general|guide"),
    q("what is a control plan", ["check|control"], "general|guide"),
    q("5 why kaise karte hain", ["why"], "guide"),
]
UNKNOWN = [
    unknown("what caused the paint defect complaint from Honda?"),
    unknown("how much money did NCR-MNS-2026-001 cost us?"),
    unknown("what was done about NCR-MNS-2026-099?"),
    unknown("what did the coil supplier say about the cracks?"),
    unknown("which machine operator training was planned for March?"),
]

if __name__ == "__main__":
    out = {"plant": PLANT, "follow_up": FOLLOW, "general": GENERAL, "unknown": UNKNOWN}
    path = Path(__file__).with_name("quality_questions.json")
    path.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
