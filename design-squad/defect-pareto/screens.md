# Screens · Defect Pareto (22 Dec 2026, approved by Swatantra on 22 Dec)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=65-1089 (page "Defect Pareto")

| Screen | Light | Dark |
|---|---|---|
| 1 Defect Pareto (list), as of week 49 | 65:1108 | 66:1380 |
| 2 One defect, rising (burrs) | 66:1010 | 66:1410 |
| 3 First week of data, rising not judged | 66:1179 | 66:1489 |
| 4 No inspection results | 66:1294 | 66:1517 |
| 5 Loading | 66:1323 | 66:1527 |
| 6 Couldn't load | 66:1351 | 66:1538 |

Component: `PD/Defect row` (65:1090), text properties Defect, Parts, Share, Running and a boolean Rising (a `QI/Chip` Warning "Rising"). The bar's length is the track's right padding: `360 × (1 − parts / worst defect's parts)`. The rest is the file's own top bar, `QI/Dotted wash`, `QI/Button`, `QI/Chip` and the Semantic variables.

**Numbers:** from `evals/pareto/answer_key.json` with weeks 47 to 49 loaded: cracks 167, burrs 60, dimension 35, scratches 30; 3 defects make 90%; burrs rising (60 against none before). Screen 3 is week 47 alone: cracks 164 (85%), scratches 18, dimension 12. The four burr parts and their times are real rows from the loaded demo data. **Illustrative:** rates per 1,000 use each file's part count; the app will use parts checked per ISO week.

**For Naina and Ravi**
- Screen 1 = `GET /pareto?weeks&line&station&part_no`. Title is `pareto.says()`; the line under it names the rising defects, or is left out when none rise. "All stations" opens a list of lines, stations and part numbers. Download = `GET /pareto/download.csv`.
- A reject with no defect code is a row named "No defect code", same look, in its place by count.
- Screen 2 = `GET /pareto/{defect_code}`. Weekly bars: rate per 1,000 checked; the rising week in warning, other weeks in border/strong; a week with nothing rejected still shows "0". Stations and part numbers with a bar each. Rejected parts: newest load's result, first rejected first, 10 shown, "Show all N" for the rest; each row opens the part in Traceability Q&A.
- Screen 3: when `rising().judged` is false, no chip on any row and the line under the title says rising shows from the third week.
- No buttons to act in this version. People without view access to 8D investigations don't see the tile.
