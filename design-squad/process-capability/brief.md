# Brief · Process capability (22 Dec 2026, D-020, asked for by Swatantra)

**Job:** a quality engineer sees, for every measurement at every station, whether the process can stay inside its limits, and can defend the number to a customer auditor.

**Done:** Swatantra approves the screens in light and dark. Then Naina and Ravi build them, and Kavya reads the worst measurement and explains why it is red without help.

**Plan:** `docs/plans/process-capability.md`. Rules built (`analytics/capability.py`); API to come: `GET /capability?from&to`, `GET /capability/{series}`, `GET /capability/download.csv`.

**Screens**
1. **Capability:** one row per measurement (station, machine or tool, measurement), worst first. Colour chip, Cpk, one sentence. Period switch (4 weeks, 13 weeks, All) and Download. A count on top: "2 of 6 not capable".
2. **One measurement:** the colour and the sentence first; then a histogram against the limits; then the weekly trend; then the numbers (Cp, Cpk, Pp, Ppk, parts, average, spread) with how each is made.
3. **Not capable, off centre** (ST30) and **not capable, after a tool change** (ST20 on T-42): the two kinds of red.
4. **The other states:** no measurements with limits, loading, couldn't load, too few parts.

**Rules**
- Colour and sentence before numbers: supervisors don't all know Cpk. Colour is never the only sign; the chip has words.
- Green ≥ 1.67, amber 1.33 to 1.67, red below 1.33. Show the targets once, quietly.
- No violet: nothing here is AI.
- Each tool is its own row ("ST20 · T-42"); never one blurred number.
- One primary action per screen. Plant laptops and tablets, 48 px targets.
- Light first, white cards, one dotted wash, Signal semantic tokens only, dark by the switch.

**Real values (key from `evals/capability/answer_key.json`, checked on the loaded demo data)**
| Row | Cp | Cpk | Colour | Sentence |
|---|---|---|---|---|
| ST20 · T-42 press force | 1.72 | 0.13 | red | Not capable: runs off centre, close to the upper limit. Centred, it would reach 1.72. |
| ST30 press force | 1.36 | 1.21 | red | Not capable: runs off centre, close to the lower limit. Centred, it would reach 1.36. |
| ST20 · T-41 press force | 1.82 | 1.41 | amber | Capable, but below the 1.67 target: runs closer to the upper limit. |
| ST10 press force | 1.67 | 1.67 | green | Capable |
| ST40 marking force | 1.67 | 1.67 | green | Capable |
