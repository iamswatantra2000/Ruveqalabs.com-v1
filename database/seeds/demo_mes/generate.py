"""Demo MES: fake process definitions and past parts for Rlabs Studio. Same output every run.
The format is our own ("demo-mes/1"), not modelled on any vendor's. Run: python3 database/seeds/demo_mes/generate.py"""
import csv, json, random
from datetime import datetime, timedelta
from pathlib import Path
from xml.sax.saxutils import quoteattr as q

OUT = Path(__file__).parent
PARTS, FIRST = 4812, 48195

# step: (id, kind, title, attributes); link: (from, to, when)
def station(sid, name, version, values, steps, links): return dict(id=sid, name=name, version=version, values=values, steps=steps, links=links)
def chain(steps): return [(a[0], b[0], "always") for a, b in zip(steps, steps[1:])]
def simple(sid, name, version, steps, values): return station(sid, name, version, values, steps, chain(steps))

SCAN = ("scan_part", "scan", "Scan part", {"sets": "serial"})
BLANK = simple("ST10", "Blank", 3, [("scan_coil", "scan", "Scan coil", {"sets": "coil_lot"}), ("load_blank", "screen", "Load blank", {"text": "Load the blank"}), ("press_blank", "machine", "Cut blank", {"tag": "ST10.cut"}), ("mark_serial", "machine", "Mark serial", {"tag": "ST10.mark", "sets": "serial"}), ("send_blank", "send", "Send result", {"service": "complete_operation"})], {"coil_lot": "text", "serial": "text"})
PRESS = simple("ST20", "Press", 5, [SCAN, ("check_route", "check", "Check route", {"service": "route_is_allowed"}), ("load_part", "screen", "Load part", {"text": "Place the part in the die"}), ("read_force", "read", "Read press force", {"tag": "ST20.force_kn", "sets": "force_kn"}),
    ("check_force", "check", "Check force", {"value": "force_kn", "min": "165"}),  # planted: no upper limit
    ("log_force", "send", "Log force", {"service": "log_measurement"}), ("send_press", "send", "Send result", {"service": "complete_operation"})], {"serial": "text", "force_kn": "number"})
FORM = simple("ST30", "Form", 4, [SCAN, ("load_form", "screen", "Load part", {"text": "Place the part in the tool"}), ("read_temp", "read", "Read temperature", {"tag": "ST30.temp_c", "sets": "temp_c"}), ("check_temp", "check", "Check temperature", {"value": "temp_c", "min": "18", "max": "60"}), ("form_part", "machine", "Form part", {"tag": "ST30.start"}), ("look_cracks", "screen", "Look for cracks", {"text": "Any crack on the bend?", "sets": "crack_seen"}), ("log_look", "send", "Log inspection", {"service": "log_inspection"}), ("send_form", "send", "Send result", {"service": "complete_operation"})], {"serial": "text", "temp_c": "number", "crack_seen": "yes/no"})
PACK = simple("ST50", "Pack", 2, [SCAN, ("pick_box", "screen", "Pick box", {"text": "Take box type B"}), ("count_parts", "read", "Count parts", {"tag": "ST50.count", "sets": "box_count"}), ("print_label", "machine", "Print label", {"tag": "ST50.print"}), ("send_pack", "send", "Send result", {"service": "move_to_store"})], {"serial": "text", "box_count": "number"})

def torque(version, lo, hi, hold, fixed=False, renamed=False):
    read = {"tag": "ST40.torque_nm", "sets": "torque_nm"} if not renamed else {"query": "torque_by_serial", "sets": "torque_nm"}
    check = {"value": "torque_nm", "min": str(lo), "max": str(hi)}
    if hold: check["on_fail"] = "fail_count = fail_count + 1"
    if fixed: check["on_pass"] = "fail_count = 0"
    steps = [SCAN if not renamed else ("scan_part", "scan", "Scan serial", {"sets": "serial"}), ("read_torque", "read", "Read torque" if not renamed else "Get torque", read), ("check_torque", "check", "Check torque", check), ("send_result", "send", "Send result", {"service": "complete_operation"}), ("rework", "screen", "Rework", {"text": "Loosen and tighten again", "tries": "2"})]
    links = [("scan_part", "read_torque", "always"), ("read_torque", "check_torque", "always"), ("check_torque", "send_result", "pass"), ("check_torque", "rework", "fail"), ("rework", "read_torque", "try again")]
    values = {"serial": "text", "torque_nm": "number"}
    if hold:
        values["fail_count"] = "number"
        steps.append(("hold_station", "hold", "Hold station", {"when": "fail_count >= 2", "message": "14"})); links.append(("rework", "hold_station", "always"))
    else:
        steps.append(("scrap_part", "screen", "Set part aside", {"text": "Put the part in the red box"})); links.append(("rework", "scrap_part", "tries used up"))
    if fixed:
        steps.append(("release_hold", "release", "Release hold", {"role": "supervisor", "resets": "fail_count"})); links.append(("hold_station", "release_hold", "always")); links.append(("release_hold", "scan_part", "always"))
    return station("ST40", "Torque station", version, values, steps, links)

FILES = {
    "line3-processes.xml": [BLANK, PRESS, FORM, torque(8, 43, 47, True), PACK],
    "st40-v7.xml": [torque(7, 42, 46, False)],
    "st40-v7-after-upgrade.xml": [torque(7, 42, 46, False, renamed=True)],
    "st40-v9-expected.xml": [torque(9, 43, 47, True, fixed=True)],
}

def xml(stations):
    o = ['<?xml version="1.0" encoding="UTF-8"?>', '<plant_process format="demo-mes/1" plant="MNS" line="3">']
    for s in stations:
        o.append(f'  <station id={q(s["id"])} name={q(s["name"])} version="{s["version"]}">')
        o += [f'    <value name={q(n)} type={q(t)}/>' for n, t in s["values"].items()]
        o += [f'    <step id={q(i)} kind={q(k)} title={q(t)}{"".join(f" {a}={q(v)}" for a, v in at.items())}/>' for i, k, t, at in s["steps"]]
        o += [f'    <link from={q(a)} to={q(b)} when={q(w)}/>' for a, b, w in s["links"]]
        o.append("  </station>")
    return "\n".join(o + ["</plant_process>", ""])

def parts():
    rnd = random.Random(4812)
    torque_of = {i: min(45.9, max(43.1, round(rnd.gauss(44.5, .55), 1))) for i in range(PARTS)}
    n = lambda serial: serial - FIRST
    moved = {n(48396): 42.6, n(50127): 46.4, n(51880): 42.8, 900: 42.5, 1710: 46.6, 2350: 42.9, 2990: 42.7, 3512: 46.2, 4401: 42.4}  # only the limits decide
    bad = {n(48411): 48.3, 640: 40.9, 1205: 49.0, 1206: 48.7, 1888: 41.2, 2600: 48.1, 3300: 40.2, 3301: 39.8, 3990: 48.8, 4620: 41.0}  # fail either way; 2 pairs in a row
    torque_of.update(moved); torque_of.update(bad)
    per_day, rows, k = [172] * 24 + [171] * 4, [], 0
    for d, count in enumerate(per_day):
        for j in range(count):
            ts = datetime(2026, 11, 24, 6) + timedelta(days=d, seconds=round(j * 57600 / count))
            rows.append((f"{FIRST+k:07d}", ts.isoformat(timespec="seconds"), f"{torque_of[k]:.1f}")); k += 1
    assert k == PARTS
    return rows

for name, st in FILES.items(): (OUT / name).write_text(xml(st))
good = xml(FILES["line3-processes.xml"]); (OUT / "broken-stops-halfway.xml").write_text(good[:good.index('title="Form part"')])
with open(OUT / "past-parts-st40.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["serial", "time", "torque_nm"]); w.writerows(parts())
# written by hand from what is planted above, never from a tool's output
(OUT / "answer_key.json").write_text(json.dumps({
    "line": {"stations": 5, "steps": {"ST10": 5, "ST20": 7, "ST30": 8, "ST40": 6, "ST50": 5}},
    "findings": [["ST20", "check_force", "no upper limit"], ["ST40", "fail_count", "never goes back to zero"], ["ST40", "hold_station", "never released"]],
    "v7_to_v8": {"parts": 4812, "limit_changes": 9, "stops_at_part": "0048411", "parts_before_stop": 217, "stop_time": "2026-11-25T10:05"},
    "upgrade": {"parts": 4812, "different": 0, "renamed_steps": 2, "moved_queries": 1},
    "v9": {"findings": 0, "parts": 4812, "holds": 2, "released": 2},
    "broken": {"file": "broken-stops-halfway.xml", "stops_in": "ST30"}}, indent=1) + "\n")
