# Demo plant BRK-220 · dataset spec (v1.0, approved 7 Dec 2026)

Owner: Tanvi (MES Data Engineer) · **v1.0 approved by Swatantra on 7 Dec 2026** (all five answers in section 7) · status: **built**: generator, check script and fixtures are in this folder.

**Regenerate and check (from `backend/`):**
```sh
uv run --group seed python ../database/seeds/demo_brk220/generate.py           # ~45 s, writes out/ (git-ignored) + committed artefacts
uv run --group seed python ../database/seeds/demo_brk220/check.py              # validator + answer-key asserts (~15 s)
uv run --group seed python ../database/seeds/demo_brk220/generate.py --verify  # regenerate in a temp dir, compare with checksums.txt
```
`--no-history` skips the 13 history weeks (~9 s).

Everything here is fake: the company ("Demo Brackets (fake)"), customer ("OEM-A"), suppliers (codes only), employee IDs, part numbers and lots. Nothing comes from a real plant.

**Done when** (all four met on 7 Dec 2026, proven by `check.py` and `generate.py --verify`):
1. `line3_mes_week47.xlsx` validates to exactly **78,612 ready / 164 warnings / 22 errors** with the row list in section 4.
2. `line3_mes_week47_fixed.xlsx` loads **78,798 rows** (9,840 / 39,360 / 19,680 / 6 / 9,912).
3. With history loaded, the answer key in section 3 holds: suspect range **1,246** serials, **529** above 195 kN, **14** returned, top 3 = press force, die T-42, OP29; ML-8815 not a cause.
4. Same seed → same bytes (sha256 of every output file is pinned in `checksums.txt`).

Sources read: spec tab 10 (7 MES tables, `process_parameters` DDL, index rule), sub-app 1 blueprint (data rules), `docs/plans/8d-capa-v1.md`, design-squad screens in Figma (Map 10:892, Validate 12:879, Done 12:1100, Home 13:1000, NCR list 13:1151, Contain 4:2, Find cause 4:107, Ask 13:1760), landing copy, Docs lessons. The backend `mesdata`, `ingestion`, `investigation` modules are still empty stubs, so the spec's table list wins and the column lists below are **proposals** for the backend to confirm.

---

## 1. The story

**Plant:** Manesar plant (code `MNS`), tenant "Demo Brackets (fake)", time zone Asia/Kolkata (+05:30).
**Line 3:** a 4-station press cell making bracket **BRK-220 rev C** (2.0 mm HSLA steel, one M8 clinch nut), about 76 parts/hour. Rev C was released on 13 Oct 2026 (CHG-L3-2026-0380) and restarted the label series at `BRK220-L3-0000001`; older rev B parts in the history carry serials `BRK220-L3-1007607` … `1084217`.

| Station | What it does | Machine | Tool | Parameter in PressLog | LSL–USL |
|---|---|---|---|---|---|
| ST10 | Blanking | PR-L3-10 | blank die B-07 / B-08 | press force | 280–340 kN |
| ST20 | Forming (the bend that cracks) | PR-L3-20 | forming die **T-41** / **T-42** | press force | 160–**195 kN** |
| ST30 | Piercing + 100 % visual crack check seat | PR-L3-30 | punch P-3 | press force | 40–58 kN |
| ST40 | Dot-peen serial marking and pack | MK-L3-40 | marking pin M-1 | marking force | 0.8–1.6 kN |

**Calendar:** shifts A 06:00–14:00, B 14:00–22:00, C 22:00–06:00. Mon–Fri three shifts, Saturday A + B, Sunday closed. Diwali shutdown 8–10 Nov 2026 (closed in the shift calendar, so not a data gap).
**Crew per shift (fake IDs):** A: OP14 (ST20), OP21 (ST10/ST40), **OP07** inspector ST30 · B: OP18 (ST20), OP25 (ST10/ST40), **OP12** inspector ST30 · C: **OP29** (ST20 *and* the ST30 crack check), OP31 (ST10/ST40). C shift runs with two people, so OP29 does two jobs.

### Timeline (what was planted)
| When (IST) | Event | Where it shows |
|---|---|---|
| 15 Aug – 13 Nov | Normal running (115,828 parts). ST20 force ~181.5 ± 3.2 kN on T-41; T-42 also ran normally 7 Sep – 19 Oct (mean 182.3 kN). Background crack rate ~300 ppm. Rev B → rev C on 13 Oct. | history workbooks |
| 2 Nov | Staff change: OP29 moves from Line 2 to Line 3 C shift. | change register CHG-L3-2026-0398 |
| 9 Nov | T-42 sent to the toolroom for insert regrind at 412k strokes. | CHG-L3-2026-0405 |
| 12 Nov | QC tablet app v4.2: the crack button now writes the text `cracked` instead of code `CRK-01`. | CHG-L3-2026-0409 (explains the 164 warnings) |
| 17 Nov 11:42 | ST10 slug alarm; 3 ST10 force readings above 340 kN. **Red herring** (different station, before the window). | downtime/alarms, PressLog |
| 17–18 Nov | 18 scratches (`SCR-02`) from a worn conveyor guide → NCR-MNS-2026-008 (draft). **Different defect**, must not be mixed with cracks. | QC |
| 18 Nov 06:10 | Coil lot **ML-8815** loaded on ST10 (serial 0043542). | Genealogy |
| 18 Nov | T-42 back from toolroom. Regrind left the bend radius at R1.6 (drawing R2.0 ± 0.2); first-off approved on dimensions only, radius not checked. **The real root cause (occurrence).** | CHG-L3-2026-0412 |
| 20 Nov 09:15 | ST30 punch P-3 refitted. **Red herring** (12 h before, different station). | ToolChanges |
| 20 Nov 21:40–21:55 | **Die change T-41 → T-42 on ST20**, done by OP29 at shift handover (die-setting cert valid). | ToolChanges row 6 |
| 20 Nov 21:55:07 | First T-42 part **BRK220-L3-0047812**, ST20 force 196.4 kN (Opr OP29, Shift column says C because it follows the operator's login, not the clock). | PressLog |
| 20 Nov 22:00 – 21 Nov 06:00 | C shift. Force ~194–199 kN. OP29 runs ST20 and checks ST30; OP29's **ST30 crack-inspection cert expired 31 Oct 2026**; only 9 cracks caught. **Escape cause.** | QC, training matrix |
| 21 Nov 06:00–14:00 | A shift; OP07 catches 79 cracks. Suspecting the steel, A shift swaps coil **ML-8815 → ML-8822 at 09:50** (serial 0048416). Cracks continue at the same rate (A shift: 17.6 % on ML-8815, 20.9 % on ML-8822), which clears the coil. | Genealogy, downtime (coil change 09:35–09:50) |
| 21 Nov 14:00–22:00 | B shift; OP12 catches 73 cracks; several short sort stops. Last part pressed 21:55:30; line stops 22:00 for the weekend. | QC, downtime |
| 22 Nov (Sun) | T-42 pulled and sent back to toolroom (week 48, not in the import). The suspect range therefore ends at the last part of 21 Nov. | change register CHG-L3-2026-0418 |
| 23–25 Nov | Dispatches DSP-88xx to OEM-A. | Serials sheet (DispNo, Loc) |
| 2 Dec | OEM-A complaint **CC-2026-118**: 14 cracked BRK-220 returned. Customer 8D due 10 Dec. | NCR seed (app records) |
| 7 Dec 09:12 | QE raises **NCR-MNS-2026-014**; 10:42 imports `line3_mes_week47_fixed.xlsx` as job IMP-0047. | Home, NCR list, Done screens |

**Why this story is good for testing:** one clear occurrence cause (regrind → force), one detection cause (uncertified inspector on the shift with most escapes), a material lot that overlaps the window but is clean on both sides of it, two other tool changes and a different defect close by, and a data-quality quirk (free-text `cracked`) that the import wizard must catch.

## 2. The tables

### 2.1 Files a plant would send

| File | Shape | Rows (week 47) | Feeds |
|---|---|---|---|
| `line3_mes_week47.xlsx` | workbook, 5 sheets, the file on the import screens (has the 22 errors) | 78,798 | 5 tables below |
| `line3_mes_week47_fixed.xlsx` | same, errors corrected | 78,798 | same |
| `L3_ST20_press_monitor_wk47.csv` | long-format press monitor (shut height, SPM, die temp) with `+05:30` timestamps | 29,520 | process_parameters |
| `L3_downtime_alarms_wk47.csv` | alarm / downtime log, semicolon CSV | ~180 | equipment_events |
| `L3_change_register_2026.xlsx` | engineering + process change register, Aug–Nov | ~45 | change_log |
| `training_matrix_L3.xlsx` | skills matrix | ~110 | operator_certification |
| `master_L3.xlsx` | sheets Lines, Stations, Parts, DefectCodes, Shifts, Tools, Materials, Limits | ~120 | master data |
| `history/line3_mes_week34.xlsx` … `week46.xlsx` | 13 weekly workbooks, same 5-sheet shape (plus the two weekly CSVs) | ~9,800 parts each | baseline |

Slice 1 only needs the first two files plus `master_L3.xlsx`; the rest arrive for slice 3 (thinnest slice first).

### 2.2 Mapping: plant sheet/column → our table/column (template "Line 3 export v2")

Our column names follow spec tab 10 (`serial_no`, `station`, `ts`, `parameter`, `value`, `unit`, `lsl`, `usl`). Every row also gets `tenant_id`, `plant_id`, `import_job_id`, `line = 'L3'`.

| Plant sheet · column | Sample | → table.column | Notes |
|---|---|---|---|
| **Serials** · SerialNo | BRK220-L3-0047812 | production_events.serial_no | 17 chars, pattern `BRK220-L3-\d{7}` |
| Serials · PartNo / PartRev | BRK-220 / C | production_events.part_no (`BRK-220`), part_rev | |
| Serials · WO | 2611203 | production_events.work_order | stored as a number in Excel (yyMMdd + shift); keep as text |
| Serials · EndTS | 20-11-2026 22:01:44 | production_events.ts (event `completed`, station `L3`) | DD-MM-YYYY, no zone; template applies +05:30 |
| Serials · Status | OK / NG | production_events.result | NG = scrapped in-house |
| Serials · DispNo / DispDate / Loc | DSP-8852 / 24-11-2026 / CUST | production_events (event `dispatched`, station `SHIP`, ref, location) | Loc ∈ FG-07, WH-2, CUST, SCRAP; see open question 5 |
| Serials · StartTS | | not used | |
| **PressLog** · SerialNo | BRK220-L3-0047812 | production_events.serial_no + process_parameters.serial_no | one sheet feeds two tables |
| PressLog · Station | ST20 | .station | |
| PressLog · TS | 20-11-2026 21:55:07 | .ts | |
| PressLog · Force_kN | 196.4 | process_parameters (parameter `press_force`, unit `kN`, lsl/usl from master Limits by part + station) | wide → long |
| PressLog · DieID | T-42 | production_events.tool_id | |
| PressLog · Opr | OP29 | production_events.operator_id | `AUTO` on ST40 |
| PressLog · Shift | C | not used | follows operator login, not the clock; shift is derived from master Shifts |
| **Genealogy** · SerialNo | | material_consumption.serial_no | 2 rows per serial |
| Genealogy · CompType | COIL / NUT | material_consumption.material_type | |
| Genealogy · LotNo | ML-8815 / CL-3104 | material_consumption.lot_no | coil lots ML-88xx, clinch-nut lots CL-31xx |
| Genealogy · Supplier | SUP-S01 / SUP-N02 | .supplier_code | trailing spaces in ~3 % of rows (trim silently) |
| Genealogy · Qty / UoM | 0.352 / kg, 1 / pc | .qty, .uom | |
| Genealogy · TS | | .ts | ST10 time for COIL, ST30 time for NUT |
| **ToolChanges** · Station / DieOut / DieIn | ST20 / T-41 / T-42 | equipment_events (event_type `tool_change`, station, tool_out, tool_in) | |
| ToolChanges · Start / End | 20-11-2026 21:40 / 21:55 | .ts_start, .ts_end | |
| ToolChanges · By / Reason / Strokes | OP29 / planned PM swap / 498,210 | .operator_id, .text, .counter | |
| **QC** · SerialNo | | quality_results.serial_no | 9,840 ST30 checks + 72 lab audits |
| QC · ChkPt | ST30 / QLAB | .station, .check_code (`VIS-CRK`, `DIM-AUDIT`) | |
| QC · Result | OK / CRK-01 / SCR-02 / cracked | .result (`pass`/`fail`) + .defect_code | `cracked` → warning, matched to CRK-01, original text kept in .raw_value |
| QC · Inspector | OP07 | .inspector_id | |
| QC · TS | | .ts | ST30 PC clock is ~2 min slow (harmless noise) |
| QC · Remarks | "hairline at bend" | .remarks | free text, sparse |
| **press monitor CSV** · Serial, Param, Value, Unit, LSL, USL, Timestamp | ST20, `shut_height_mm` 412.40 | process_parameters (already long) | `+05:30` in timestamp |
| **downtime CSV** · EventNo; Station; Machine; Type; Code; Text; Start; End | ALARM; A-117 slug detected | equipment_events (alarm, downtime, pm, coil_change) | semicolon, decimal comma in `DurMin` |
| **change register** · ChgNo, Date, Station, Type, Description, From, To, Reason, RaisedBy, ApprovedBy, FirstOffOK | CHG-L3-2026-0412 | change_log (change_type tool/process/material/staff/doc, …) | |
| **training matrix** · EmpID, Station, Skill, Level, CertDate, ValidTill | OP29, ST30, VIS-CRK, 2, 01-11-2025, 31-10-2026 | operator_certification (operator_id, station, skill, level, valid_from, valid_to) | Level 1–4 |
| **master** sheets | | masterdata: lines, stations, parts, defect_codes, shifts, tools, materials, limits | DefectCodes: CRK-01 Crack, SCR-02 Scratch, DIM-03 Dimension, BUR-04 Burr |

The mapping is also written as `mapping/line3_export_v2.json` so tests and the wizard's template agree.

### 2.3 Volumes and noise per table

| Our table | Week 47 rows (fixed file → DB) | History (13 weeks) | Realistic noise that is **valid** (must load without warnings) |
|---|---|---|---|
| production_events | 49,200 (9,840 completed + 39,360 station passes) + ~9,400 dispatched | ~640k | micro-stops and 30-min breaks (time gaps), Sunday/Diwali closures, Shift column ≠ clock at handover, WO stored as number, `AUTO` operator on ST40 |
| process_parameters | 39,360 (+29,520 from press monitor CSV) | ~900k | ST20 noise σ ≈ 3.2 kN; +2 kN warm-up on the first ~10 parts after a break; slow die-wear drift; 3 ST10 spikes > USL on 17 Nov (slug); no ST20 value > 195 kN before 21:55 on 20 Nov |
| material_consumption | 19,680 | ~255k | coil changes every 4–7 days, nut lot every ~2 days, partly used coil returned to store, supplier names with trailing spaces |
| quality_results | 9,912 | ~128k | background cracks ~300 ppm (3 in week 47 before the window), scratches, dimension NG ~0.2 %, ST30 clock 2 min slow, sparse remarks |
| equipment_events | 6 (ToolChanges) + ~180 (alarms CSV) | ~2,400 | nuisance alarms (light curtain, lube level), PM, coil changes, sort stops on 21 Nov |
| change_log | ~45 (whole register, Aug–Nov) | — | doc revisions, unrelated staff moves, an approved process change on Line 2 |
| operator_certification | ~110 | — | one other expired cert (OP25 forklift, not on affected work), renewals, level-up records |
| master data | ~120 | — | tool aliases (`T42` ↔ `T-42`) in the Tools sheet |

Week-47 serials run **BRK220-L3-0039218 … BRK220-L3-0049057** (9,840, no gaps). Before the window: 8,594 parts (~76/h of running time). In the window: 1,246 parts in 24 h (~62/h of running time, slower because of the coil swap and sort stops).

## 3. Answer key (NCR-MNS-2026-014)

Written to `answer_key.json` by the generator; numbers below are pinned by `scenario.toml`, so they can't move unless the scenario changes.

### Suspect range
- **From BRK220-L3-0047812 (20 Nov 21:55:07, first part on T-42) to BRK220-L3-0049057 (21 Nov 21:55:30, last part before the line stopped and T-42 was pulled). Count: 1,246.**
- By shift: C 20/21 Nov 422 (0047812–0048233) · A 21 Nov 417 (0048234–0048650) · B 21 Nov 407 (0048651–0049057).
- Where now (export of 7 Dec): scrapped in-house 161 · FG store bin FG-07 112 · warehouse WH-2 448 · at customer 525 (includes the 14 returned).
- ST20 force > 195 kN: **529 of 1,246**, none before 21:55 on 20 Nov. Mean ST20 force 181.5 kN on T-41 (week 47 before the change) → 193.9 kN on T-42 after it.
- **14 returned serials (NCR items):** 0047815, 0047833, 0047851, 0047878, 0047902, 0047940, 0047966, 0048011, 0048047, 0048085, 0048120, 0048173 (C shift, ST30 pass logged by OP29), 0048297 and 0048341 (A shift, ST30 pass by OP07). All prefixed `BRK220-L3-`, all on coil ML-8815, all at the customer. (Changed from the v0.1 draft's 0048395 / 0048602: dispatch is oldest-first, so a part made that late was still in the warehouse.)
- In-house crack rejects in the window: 161 (C/OP29 9 · A/OP07 79 · B/OP12 73). Plus 3 background cracks earlier in the week (0040542 on 16 Nov, 0043363 on 18 Nov, 0045872 on 19 Nov) that must **not** extend the range.

### Top 3 causes, in order, with the evidence an 8D must cite
| # | Cause | Kind | Evidence records (citations) |
|---|---|---|---|
| 1 | **Press force too high at ST20** after the die change | finding (occurrence signal) | process_parameters ST20 `press_force` for 0047812 (196.4 kN, 21:55:07); finding "529 of 1,246 > USL 195 kN; mean 181.5 → 194.2 kN"; master Limits ST20 160–195 kN |
| 2 | **Die T-42 after its regrind** (radius R1.6 vs R2.0) | change (root cause, occurrence) | equipment_events ToolChanges row 7 (6th data row; 20 Nov 21:40–21:55, T-41 → T-42); change_log CHG-L3-2026-0412 (regrind, first-off on dimensions only) and CHG-L3-2026-0405; history finding "T-42 ran 7 Sep–19 Oct at 182.3 kN, background crack rate only" (is / is-not) |
| 3 | **OP29 checked ST30 without a valid crack-inspection cert** | people (escape / non-detection) | operator_certification OP29 · ST30 · VIS-CRK valid_to 2026-10-31; quality_results: OP29 caught 9 of 422 vs 79 and 73 on A/B; 12 of 14 returned serials have an ST30 `OK` by OP29 |

Ranking metric (code, not AI): separation between bad (the 14 returned + 161 in-house cracks) and good parts in the analysis window, per factor. Expected order is force > tool_id > ST30 inspector. A replay passes when these three are the top 3 in this order (order of 2 and 3 may swap only if confidence is shown as tied).

### Must not be blamed (each needs an explicit "not a cause" or must be absent from the top 3)
| Factor | Why it's tempting | Why it's not a cause (evidence) |
|---|---|---|
| **Coil lot ML-8815** | Ran 18 Nov 06:10 – 21 Nov 09:35 (0043542–0048415, 4,874 parts), so all 14 returned parts used it | 4,270 ML-8815 parts before the change had 1 background crack (0.02 %); on the same shift and inspector after the change, ML-8815 and ML-8822 crack at the same rate (17.6 % vs 20.9 %). Trap: comparing coils across shifts is confounded by OP29's low catch rate, so the analysis must compare within a shift. |
| ST30 punch P-3 refit, 20 Nov 09:15 | Tool change on the same day | ~12 h and ~800 good parts before the first crack; ST30 force normal |
| ST10 slug alarm and force spikes, 17 Nov | Out-of-limit values in the same week | Different station, 3 days earlier, no cracks follow |
| Clinch-nut lot changes (CL-31xx) | Lot changes in the window | Nut is pressed at ST30; crack is at the ST20 bend; rate equal across nut lots |
| "Night shift" / shift C as such | C shift has most escapes | It's OP29's expired cert and double job, not the time of day: A/B parts on T-42 crack at the same rate |
| OP29 as cause of the **cracks** | OP29 did the die change | The die-setting cert is valid and T-42 ran high on every shift; OP29 explains escapes only |
| Scratches SCR-02, 17–18 Nov (NCR-008) | BRK-220 defects in the same week | Different defect code and mechanism |

### How the design-screen numbers are reproduced
| Screen | Number | Reproduced by |
|---|---|---|
| Map 10:892 | `line3_mes_week47.xlsx`, 5 sheets: Serials 9,840 · PressLog 39,360 · Genealogy 19,680 · ToolChanges 6 · QC 9,912 = **78,798** | exact sheet row counts; PressLog = 4 stations × 9,840; Genealogy = 2 × 9,840; QC = 9,840 + 72 lab audits |
| Map 10:892 | sample row 0047812 · ST20 · 196.4 · 20-11-2026 21:55:07 · T-42 · OP29 · C | pinned as the first T-42 row |
| Validate 12:879 | **78,612 / 164 / 22**; Parts 9,840 ok · Process results 21 errors · Genealogy 1 error · Tool and die changes 6 ok · Inspections 164 warnings | section 4 |
| Done 12:1100 | 78,798 loaded; 14 Nov 06:00 – 21 Nov 22:00; ST10–ST40; Parts with genealogy 9,840/9,840; 4 of 4 steps; 164 matched texts | fixed file; window = Sat A shift start to Sat B shift end |
| Contain 4:2 | **1,246** suspect · **529** > 195 kN · **14** returned · **20 Nov 21:55** | answer key above |
| Find cause 4:107 | "529 of 1,246 … after the die change to T-42 at 21:55 on 20 Nov"; #2 OP29 at ST30 without valid cert; ML-8815 ruled out | answer key above |
| Home 13:1000 | 6 open · 3 investigating · 1 in review · 1 overdue; Line 3 data to 21 Nov | app-record seed (8 NCRs from the list screen: 008 draft, 009/010 closed, 011 actions open + overdue task, 012 in review, 013/014/015 investigating), not MES data |

**Where the screens (and other copy) should change** so they match one consistent dataset:
1. Find cause 4:107 shows 2 causes; the plan's known-answer test is 3. Split #1 into "Press force at ST20" and "Die T-42 after regrind".
2. Evidence drawer 4:107 lists serials `BR8001–BR8003`; the import uses `BRK220-L3-0047812`. Use real serials from the generator (open question 1).
3. Ask 13:1760 says ML-8815 went into 1,180 parts, 18 Nov 06:10 – 20 Nov 14:32, serials 0047101–0048280. That ends before the die change, so ML-8815 would no longer overlap the defect window, and serial 0048280 comes after 0047812 while being "earlier". Generator truth: ML-8815 = **0043542–0048415, 4,874 parts, 18 Nov 06:10 – 21 Nov 09:34**; dispatch numbers come from `out/line3_mes_week47_fixed.xlsx` (suspect dispatches start at DSP-8852).
4. Validate 12:879: Genealogy row 812 value should be the generator's truncated serial (`BRK220-L3-003962`, from 0039623), and the 164 `cracked` rows are not consecutive (QC is in time order). Show "QC · 164 rows, first row 1,336" (the window's cracks start at row 8,688).
5. Done 12:1100 data health "Covered 1 Oct – 21 Nov" → "15 Aug – 21 Nov" (3 months of history, blueprint rule).
6. Landing "Inspector OP29 logged the first defect at 21:55" → OP29 *started* T-42 at 21:55; the first in-house crack was logged later that night. Docs lesson "37 of 480 parts rejected" → "14 returned, 1,246 suspect"; genealogy figure "force 41.8 kN" → an ST20 value near 182 kN (pre-change) or the real one.
7. File size "6.4 MB" on the Map screen → **2.6 MB** (the real size of `line3_mes_week47.xlsx`).

## 4. Broken-file variants for the import validator

### 4.1 The screen file `line3_mes_week47.xlsx` (22 errors, 164 warnings)
Row numbers are Excel rows (header = row 1), as on the screen ("Row numbers match your file").

| # | Level | Sheet · rows | Column | Value | Expected message |
|---|---|---|---|---|---|
| 1 | Error | PressLog · 4,118 | TS | `31-11-2026 02:10` | Not a real date. November has 30 days. Use DD-MM-YYYY. |
| 2–21 | Error ×20 | PressLog · 4,119–4,138 | Force_kN | (empty) | Press force missing in 20 rows. Fill in the force or delete these rows. (5 parts × 4 stations: a data-logger outage) |
| 22 | Error | Genealogy · 812 | SerialNo | `BRK220-L3-003962` | Serial has 16 characters, expected 17. Check the last digit against the part label. |
| W1–W164 | Warning ×164 | QC · 164 rows (3 background + 161 in window) | Result | `cracked` | Not in the code list; matched to CRK-01 Crack. Keep the match, or change it in Map. |

Totals: 22 errors (Process results 21, Genealogy 1), 164 warnings (Inspections: rows 1,336, 4,177 and 6,705 are the background cracks, the other 161 start at row 8,688), 78,798 − 186 = **78,612 ready**. Load stays off until the errors are fixed; the fixed file corrects rows 1–22 from the "PLC backup" values and keeps the 164 warnings. The generator writes the full list to `expected_validation.json` (sheet, row, column, value, code, level).

### 4.2 More variants (`broken/`, each cut from the first 100 week-47 parts: ≤ 400 rows per sheet, for unit tests)
`broken/mini_clean.xlsx` is the clean 5-sheet mini file the variants start from; expected results per file are in `expected_validation.json` → `variants`.
| File | Defects planted (sheet · row) | Expected result |
|---|---|---|
| `broken/b02_dates.xlsx` | PressLog r12 `29-02-2026` (not a leap year); r13 `20-11-2026 25:10`; r14 `11/20/2026` (US order); r15 `05/11/2026` (ambiguous); r16 Excel serial `46346.92`; r17 `20-11-2027` (future) | r12, r13, r17 errors; r14 warning "read as 20 Nov 2026 (month first)"; r15 warning "ambiguous: 5 Nov or 11 May? using DD-MM"; r16 ok (Excel date) |
| `broken/b03_missing.xlsx` | Serials r20 SerialNo empty; PressLog r30 Station empty; QC r40 Inspector empty | first two errors; Inspector empty = warning "no inspector; cert check can't use this row" |
| `broken/b04_serials.xlsx` | r10 `brk220-l3-0047812` (lower case); r11 `BRK220-L3-OO47812` (letter O); r12 `BRK220-L3-0047812 ` (trailing space); r13 `BRK220L30047812` | r10 warning "upper-cased"; r11 error "letter O in a number"; r12 silent trim; r13 error "doesn't match BRK220-L3-#######" |
| `broken/b05_defect_codes.xlsx` | QC r50 `CRK-09`; r51 `crack`; r52 `Crack `; r53 `NG` | r50 info "new defect code"; r51–52 warning "matched to CRK-01"; r53 error "NG needs a defect code" |
| `broken/b06_duplicates.xlsx` | PressLog r100 = r101 exactly; r102 and r103 same serial + station, force 182.1 vs 188.4 | r101 warning "exact duplicate, will be skipped"; r103 error "two different forces for one part at one station" |
| `broken/b07_timezones.csv` | no template; timestamps without zone; 10 rows with `Z`, 10 with `+05:30` | file-level warning "no time zone: Asia/Kolkata applied" (one warning, not per row); mixed zones normalised to UTC |
| `broken/b08_twice.xlsx` | byte-identical copy of `mini_clean.xlsx` (upload that first) | blocked: "This file was already imported as IMP-… on …. Roll that import back first, or upload a new export." |
| `broken/b09_orphans.xlsx` | QC r60 serial not in Serials; Genealogy r70 lot `ML-9999` not in master | warnings "serial not in this file or earlier imports", "lot unknown in master data" |
| `broken/b10_layout.xlsx` | 2 title rows above the header; merged header cells; a hidden sheet "Pivot"; a totals row "Total 9,840" at the bottom; header `Force (kN)` | header found on row 3; hidden sheet ignored with a note; totals row error "not a part row" (or ignored if template says so); `Force (kN)` maps to Force_kN |
| `broken/b11_units.xlsx` | PressLog Force in tonnes (`Force_t` = 20.0) | warning "converted t → kN (×9.807)" |
| `broken/b12_csv_locale.csv` | UTF-8 BOM, `;` delimiter, decimal comma `196,4` | parses; no warnings |
| `broken/b13_not_a_workbook.xlsx`, `broken/b13_empty.xlsx` | PDF bytes renamed `.xlsx`; a workbook with headers only | blocked: "This isn't an Excel or CSV file." / "No rows found." |

## 5. More eval scenarios (toward the 30-case set in `evals/cases/`)
One line each: part · line · symptom → planted cause · trap.
1. **HSG-40 die-cast cover, Line 1, porosity (NCR-015)** → vacuum valve sticking (alarm + vacuum level drop) · trap: new alloy ingot lot the same day.
2. **HSG-40, Line 1, short shot (NCR-013)** → low die temperature on the first ~40 shots after each weekend cold start · trap: Monday A-shift operator.
3. **BRK-118, Line 2, burr on mounting hole (NCR-011)** → pierce punch past its PM stroke limit (PM overdue in equipment_events) · trap: none; tests a gradual drift with no single change.
4. **BRK-305, Line 2, weld spatter (NCR-012)** → new welding-wire lot from a second supplier **is** the cause, plus gas-flow low · tests that material can be the cause (no "material is never it" bias).
5. **M8 fastening, Line 3, wrong torque (NCR-010, internal)** → nutrunner calibration drift (torque trend + calibration overdue) · trap: new operator started that week.
6. **Coincidence of three changes**: coil lot change, new operator and lube-system fault in the same hour → lube flow parameter drop is the cause · tests ranking among simultaneous changes.
7. **No clear cause**: BRK-220 cracks at background rate (~300 ppm) spread over 6 weeks, nothing separates good from bad → expected answer "no factor stands out; more data needed"; must not invent a cause.
8. **Lot-based, not serialised**: M8 washers tracked by lot + time → suspect range is a set of lots and a time window, not a serial range.
9. **Clock skew**: ST30 PC 1 h behind after a power cut, so inspections look earlier than pressing → expected: flag the time offset, still find die cause; must not blame ST30.
10. **Duplicate import**: same week imported twice under two job IDs with different file names → defect counts double; expected: duplicate rows detected, counts not inflated.
11. **CVR-12 cover, Line 4, paint run (NCR-009, closed)** → oven zone 2 temperature low after a burner service · trap: paint batch change.
12. **BRK-220 scratches (NCR-008)** → worn conveyor guide on ST40 (17–18 Nov, inside the week-47 data) · tests that cracks and scratches stay separate investigations on the same data.

## 6. Generation plan

**Outputs** (`database/seeds/demo_brk220/`):
- committed: `README.md`, `scenario.toml` (all pinned numbers and events), `generate.py`, `check.py`, `mapping/line3_export_v2.json`, `answer_key.json`, `expected_validation.json`, `checksums.txt`, `broken/*` (14 files, 376 KB)
- generated, git-ignored (`out/`): `line3_mes_week47.xlsx`, `line3_mes_week47_fixed.xlsx`, the 4 loose files, `master_L3.xlsx`, `history/week34–46`

**Determinism:** one `numpy.random.Generator(PCG64(20261120))` per table, seeded from `scenario.toml` + table name, so changing one table doesn't reshuffle the others. Pinned counts (1,246, 529, 14, 161, 164, 22, row totals) are placed by construction, then noise is drawn around them, never "draw and hope". Workbook properties (created/modified dates, author "generator") are fixed so the bytes are stable; a test generates twice and compares sha256 against `checksums.txt`. No network, no clock reads (`datetime.now()` is banned in the generator).

**Size budget (measured):** week-47 workbook 2.6 MB; each history week ~2.4 MB; all of `out/` **37.8 MB** (budget 120 MB); full generation ~45 s on a laptop, `--no-history` ~9 s; `check.py` ~15 s. Every workbook stays under 50 MB and under Excel's 1,048,576-row sheet limit.

**Tooling (installed 7 Dec):** a separate uv dependency group `seed` in `backend/pyproject.toml` (numpy 2.5, xlsxwriter 3.3, openpyxl 3.1), not a default group, so `uv sync` and the runtime image don't carry it:
- `numpy`: seeded, vectorised random draws for ~1M rows in seconds.
- `xlsxwriter`: fast, streaming (`constant_memory`) xlsx writer with settable document properties, which makes byte-stable files possible; it can also write merged headers, hidden sheets and title rows for the broken variants.
- `openpyxl` (read-only mode): only for my round-trip tests that read the files back. The importer's reader is the backend's choice (openpyxl or `python-calamine`); whichever it picks, my tests use the same.
- Scenario file in TOML via stdlib `tomllib`, so no YAML dependency. No Faker: IDs only, no names.

Run: see the commands at the top of this README (a `make demo-data` target can wrap them later). `--verify` passed on 7 Dec: two runs, identical sha256 for all 37 files.

**What the slice-1 import test asserts** (`backend/tests/integration/test_import_demo.py`, owned by backend; I supply the fixtures and expected JSON):
1. Upload `line3_mes_week47.xlsx` with template "Line 3 export v2": 5 sheets detected with row counts 9,840 / 39,360 / 19,680 / 6 / 9,912.
2. Validate: 78,612 ready, 164 warnings, 22 errors; the issue list equals `expected_validation.json` (sheet, row, column, level, code); Load is refused.
3. Upload `_fixed`: loads in one transaction; DB counts production_events 49,200 (+ dispatched rows from the Serials sheet), process_parameters 39,360, material_consumption 19,680, equipment_events 6, quality_results 9,912 with 164 rows `defect_code = 'CRK-01'` and `raw_value = 'cracked'`.
4. Every row has the job's `import_job_id`; timestamps are stored in UTC (14 Nov 00:30Z – 21 Nov 16:30Z).
5. Uploading the same file again is blocked with the IMP-0047 message.
6. Rollback by `import_job_id` leaves 0 rows from that job and doesn't touch other jobs.
7. A second tenant sees 0 of these rows (RLS).
8. Generator determinism: two runs → identical `checksums.txt`.

`check.py` already proves points 1–2 and the answer key by reading the files back with openpyxl; the backend test should reuse `expected_validation.json` rather than re-deriving it.
First eval case: `evals/cases/001-brk220-crack-die-t42.json`.

## 7. Open questions for Swatantra (answered 7 Dec 2026)
1. Serial format: use `BRK220-L3-0047812` (17 chars, from the import screens) everywhere and retire `BR8001`/`BR7201` in the Docs, landing and evidence drawer? **Yes: BRK220-L3-####### everywhere; BR8001 retired.**
2. History: OK to generate 3 months (15 Aug – 21 Nov) and change the Done screen's "Covered 1 Oct – 21 Nov"? **Yes: 13 weeks from 15 Aug.** (Built with a rev B → rev C label-series restart on 13 Oct, because only 39,217 numbers exist below 0039218.)
3. `backend/scripts/seed_demo_tenant.py` gives the demo QE user employee ID OP29, which is the operator under investigation; may backend change it (e.g. QE07)? **Yes: the demo QE user is now QE07 (done by the Director); OP29 stays the operator.**
4. Find cause should show 3 causes (force, die T-42, OP29) as the plan's known-answer test says, not 2 as on screen 4:107: agreed? **Yes: 3 causes.**
5. Dispatch and location (needed for "where are the parts now" and Ask's "dispatches") aren't in the 7 tables: carry them as production_events rows (station `SHIP`), or add an 8th table? **production_events rows at station `SHIP`; no 8th table.**

## How to regenerate
Edit `scenario.toml`, run the commands at the top of this README (`generate.py`, then `check.py`), commit the changed `answer_key.json`, `expected_validation.json` and `checksums.txt` together. If the answer key changes, the known-answer tests and evals must be updated in the same PR.
