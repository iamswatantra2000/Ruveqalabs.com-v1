# Screens · Supplier quality (21 Dec 2026, approved by Swatantra on 21 Dec)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=57-1008 (page "Supplier quality")

| Screen | Light | Dark |
|---|---|---|
| 1 Suppliers | 57:1009 | 59:930 |
| 2 One supplier (SUP-N02) | 57:1072 | 59:996 |
| 3 NCR · which supplier? | 57:1135 | 59:1056 |
| 4 NCR · supplier marked | 57:1198 | 59:1117 |
| 5 No suppliers yet | 57:1261 | 59:1157 |
| 6 Loading | 57:1324 | 59:1186 |
| 7 Couldn't load | 57:1387 | 59:1214 |
| 8 No material in this period | 57:1450 | 59:1243 |

Component: `SQ/Supplier row` (57:1513), text properties Supplier, Lots, PPM, Parts, NCRs, Closed. The rest is the file's own `Flow/Top bar`, `QI/Dotted wash`, `QI/Button`, `QI/Chip` and the Semantic variables.

**Numbers:** screens 1 to 4 use the real demo values (`database/seeds/ncr_pack/supplier_key.py`: 36,550 parts each, 12 and 7 lots, 6 parts, 164 PPM; lots CL-3129, ML-8831, ML-8837). The NCR number NCR-MNS-2026-017 and badge QE-0412 are examples. **Screen 8 is illustrative**: SUP-P07 does not exist in the demo data, and its 30-day numbers are made up to show the state.

**For Naina and Ravi**
- Screen 1 maps 1:1 to `GET /suppliers?days=` (30, 90, 365 or none for "All"). Row = one `suppliers[]` item; "ppm: null" shows "No material used". Whole row opens screen 2. Download = `GET /suppliers/download.csv` with the same `days`.
- Screen 2 = `GET /suppliers/{code}`. The sum uses `parts_reported`, `parts_built`, `lots`, `ppm`. Rows open the NCR.
- Screen 3 = `GET /ncrs/{id}/suppliers` for the choices and `PUT /ncrs/{id}/supplier`. "Confirmed in the 8D" is set when a confirmed factor on the NCR (`findings.factors[].decision == "confirmed"`) names one of the supplier's lots; that supplier is pre-selected. With no confirmed lot, nothing is pre-selected and the line says: "Both suppliers' lots are in all 6 parts. Pick one only if the 8D shows it."
- "Another supplier" opens a text field; "No supplier caused this" sends null. The card only shows for people who may mark (8D investigators and supplier quality engineers); others see screen 4's line without Change.
- Screen 4's card replaces screen 3 on the NCR once a supplier is marked.
