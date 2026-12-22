"""Checks the Demo MES files against answer_key.json with a tiny replay of its own. This is a test of the data, not Studio's code.
Run: python3 database/seeds/demo_mes/check.py"""
import csv, json, re, sys
import xml.etree.ElementTree as ET
from pathlib import Path
D = Path(__file__).parent; KEY = json.loads((D / "answer_key.json").read_text()); PARTS = list(csv.DictReader(open(D / "past-parts-st40.csv")))
load = lambda f: {s.get("id"): s for s in ET.parse(D / f).getroot().iter("station")}

def findings(st):
    steps, out = list(st.iter("step")), []
    for s in steps:
        if s.get("kind") == "check" and s.get("min") and not s.get("max"): out.append([st.get("id"), s.get("id"), "no upper limit"])
        if s.get("kind") == "hold" and not any(x.get("kind") == "release" for x in steps): out.append([st.get("id"), s.get("id"), "never released"])
    code = " ; ".join(v for s in steps for v in s.attrib.values()); resets = {s.get("resets") for s in steps}
    for v in st.iter("value"):
        n = v.get("name")
        if f"{n} = {n} +" in code and f"{n} = 0" not in code and n not in resets: out.append([st.get("id"), n, "never goes back to zero"])
    return out

def reach(st):
    seen, todo = set(), [next(st.iter("step")).get("id")]
    while todo:
        x = todo.pop()
        if x not in seen: seen.add(x); todo += [l.get("to") for l in st.iter("link") if l.get("from") == x]
    return seen == {s.get("id") for s in st.iter("step")}

def replay(st):
    by = {s.get("kind"): s for s in st.iter("step")}; c = by["check"]; lo, hi = float(c.get("min")), float(c.get("max"))
    limit = int(re.search(r">= (\d+)", by["hold"].get("when")).group(1)) if "hold" in by else None
    fails, results, holds, stop = 0, [], 0, None
    for i, p in enumerate(PARTS):
        ok = lo <= float(p["torque_nm"]) <= hi; results.append(ok)
        if limit is None: continue
        fails = (0 if c.get("on_pass") else fails) if ok else fails + 1
        if fails >= limit and stop is None:
            holds += 1
            if "release" in by: fails = 0
            else: stop = (i + 1, p["serial"], p["time"])
    return results, holds, stop

line = load("line3-processes.xml"); v7 = load("st40-v7.xml")["ST40"]; up = load("st40-v7-after-upgrade.xml")["ST40"]; v9 = load("st40-v9-expected.xml")["ST40"]
r7, _, s7 = replay(v7); r8, _, s8 = replay(line["ST40"]); ru, _, su = replay(up); r9, h9, s9 = replay(v9)
try: load("broken-stops-halfway.xml"); broken = False
except ET.ParseError: broken = re.findall(r'station id="(\w+)"', (D / "broken-stops-halfway.xml").read_text())[-1] == "ST30"
titles = lambda st: [s.get("title") for s in st.iter("step")]
T = [("5 stations, 31 steps", {k: len(list(s.iter("step"))) for k, s in line.items()} == KEY["line"]["steps"]),
     ("every step can be reached, in every file", all(map(reach, [*line.values(), v7, up, v9]))),
     ("exactly the 3 planted findings", sorted(f for s in line.values() for f in findings(s)) == sorted(KEY["findings"])),
     ("4,812 parts", len(PARTS) == KEY["v7_to_v8"]["parts"]),
     ("9 parts change with the limits", sum(a != b for a, b in zip(r7, r8)) == KEY["v7_to_v8"]["limit_changes"]),
     ("version 7 never stops", s7 is None),
     ("version 8 stops for good where planted", s8[:2] == (KEY["v7_to_v8"]["parts_before_stop"], KEY["v7_to_v8"]["stops_at_part"]) and s8[2].startswith(KEY["v7_to_v8"]["stop_time"])),
     ("after the upgrade: same results", ru == r7 and su is None),
     ("after the upgrade: 2 renamed steps", sum(a != b for a, b in zip(titles(v7), titles(up))) == KEY["upgrade"]["renamed_steps"]),
     ("version 9: no findings, 2 holds, never stuck", not findings(v9) and h9 == KEY["v9"]["holds"] and s9 is None and r9 == r8),
     ("the broken file fails in ST30", broken)]
for n, ok in T: print("ok  " if ok else "FAIL", n)
print("version 8 stop:", s8); sys.exit(not all(ok for _, ok in T))
