# Screens · Process capability (22 Dec 2026, waiting for Swatantra's approval)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=60-1092 (page "Process capability")

| Screen | Light | Dark |
|---|---|---|
| 1 Capability (list) | 60:1093 | 62:1044 |
| 2 One measurement, off centre (ST30) | 60:1135 | 62:1090 |
| 3 One measurement, after a tool change (ST20 · T-42) | 60:1195 | 62:1194 |
| 4 No limits in the plant file | 60:1255 | 62:1296 |
| 5 Loading | 60:1284 | 62:1325 |
| 6 Couldn't load | 60:1314 | 62:1355 |
| 7 Too few parts (one row) | 60:1343 | 62:1384 |

Component: `PC/Capability row` (61:843), text properties Measurement, Limits, Cpk, Centred, Says, with a `QI/Chip` (Success "Capable", Warning "Below target", Danger "Not capable"). The rest is the file's own `Flow/Top bar`, `QI/Dotted wash`, `QI/Button`, `QI/Chip` and the Semantic variables; dark is the Semantic collection's Dark mode on the frame.

**Numbers:** Cp, Cpk, Pp and Ppk come from `evals/capability/answer_key.json` (planted settings) and match the loaded demo data week by week (ST30: 1.23, 1.20, 1.22, 1.20). Histograms are drawn from the planted mean and spread. 529 of 1,246 parts above the limit is the planted `above_usl`. **Illustrative:** the per-row part counts are rounded from the loaded weeks, and screen 7 (tool T-43, 60 parts since 9 Dec) does not exist in the demo data; it only shows the state.

**For Naina and Ravi**
- Screen 1 = `GET /capability?from&to` (4 weeks, 13 weeks, All). One `PC/Capability row` per item, worst Cpk first; rows without a number (too few, no limits) go last with a Neutral chip. Title counts red rows: "2 of 5 measurements not capable". Download = `GET /capability/download.csv`.
- "Centred: X" shows Cp; when Cp and Cpk are within 0.05 it says "Well centred". One limit only: hide it.
- Screens 2 and 3 = `GET /capability/{series}`: the sentence from `capability.says()`, the histogram (1 unit bins; bars outside the limits in danger, inside in accent at 35%), limits and average as lines with labels, the centre as a thin line labelled on top. Weekly bars coloured by the same thresholds; a week with no parts says "No parts"; a single week says a trend needs two.
- Screen 3's grey line appears only when the row starts at a tool change, naming the change and the previous tool's Cpk.
- "How these numbers are made" writes each sum with the real values, so an engineer can repeat it by hand.
- No buttons to act in this version: nothing here changes data. People without `act_on_spc` don't see the tile.
