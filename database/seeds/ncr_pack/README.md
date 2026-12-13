# NCR test pack · BRK-220 weeks 48–50 + customer complaints (v1.0, 13 Dec 2026)

Owner: Tanvi (MES data) · quality logic: Ingrid · built on `demo_brk220` (week 47, NCR-MNS-2026-014), which it continues without changing.
Everything is fake: company, customer OEM-A, people (OP## IDs), serials, lots, suppliers.

**Regenerate (from `backend/`, ~5 s, same bytes every run):**
```sh
uv run --group seed python ../database/seeds/demo_brk220/generate.py   # week 47 first (needed for the load order)
uv run --group seed python ../database/seeds/ncr_pack/generate.py
uv run pytest tests/integration/test_ncr_pack.py                       # loads weeks 47-50, raises the NCRs, checks the traces
```

## Files (`out/`, git-ignored)

| File | What it is |
|---|---|
| `line3_mes_week48.xlsx` | 23–28 Nov · 8,909 parts `BRK220-L3-0049058`–`0057966` · 71,347 rows. Normal running on T-41 after T-42 was pulled (22 Nov). CAPA of NCR-014 visible: certified OP33 now checks ST30 on C shift. |
| `line3_mes_week49.xlsx` | 30 Nov–5 Dec · 8,852 parts `…0057967`–`0066818` · 70,891 rows. **Burrs**: blank die B-07 refitted 2 Dec 14:45 without its regrind; ST10 force climbs past 340 kN; pulled 4 Dec 16:30. |
| `line3_mes_week50.xlsx` | 7–12 Dec · 8,949 parts `…0066819`–`0075767` · 71,666 rows. **Supplier lot**: clinch nuts CL-3129 (SUP-N02) with undersize threads, 8 Dec 14:20 → 10 Dec 11:05; lab audit fails 10 Dec 10:28. |
| `customer_complaints_dec2026.xlsx` | Sheets: Read me · Complaints (what goes into NCR step 1) · ReturnedParts (serials as the customer wrote them) · Expected (answer key) · PlantFiles. |
| `answer_key.json` | Same answers, machine-readable; read by `test_ncr_pack.py`. |

Same shape as the plant export the import already knows (template "Line 3 export v2", 5 sheets), so they load with no backend change. Load order: week 47 fixed → 48 → 49 → 50.

## Complaints and expected traces

| Complaint | Defect | Serials | Expected suggestion | Parts | Out of limit | Caught in house | Where now |
|---|---|---|---|---|---|---|---|
| CC-2026-118 | CRK-01 | 14 | Tool T-42 at ST20 | 1,246 | 529 | 161 | CUST 525 · WH-2 448 · FG-07 112 · SCRAP 161 |
| CC-2026-129 | SCR-02 | 4, typed messily | no tight range (shortest is a 6,059-part ST40 run) | – | – | – | – |
| CC-2026-133 | BUR-04 | 9 | Tool B-07 at ST10, 2 Dec 14:46 → 4 Dec 16:28 | 3,150 | 242 | 60 | CUST 1,765 · WH-2 1,325 · SCRAP 60 |
| CC-2026-135 | DIM-03 | 6 | Nut lot CL-3129, 8 Dec 14:20 → 10 Dec 11:01 | 2,981 | 0 | 1 (lab audit) | CUST 2,979 · SCRAP 2 |
| CC-2026-136 | CRK-01 | 3 | blocked at step 3: 1 found, 2 unknown (16-char typo, not made yet) | – | – | – | – |

**What each one proves:** a tool change cause (118), a worn-tool cause with a process signal (133), a material-lot cause where the lot really is the cause (135, the opposite of ML-8815 in 118), messy serial input (129), bad serials blocking the flow (136), and a complaint where the data has no answer (129).

**Traps planted (must not be blamed):** 133: coil change ML-8826 → ML-8831 on 3 Dec and nut change CL-3118 → CL-3121 inside the window (returned parts sit on both sides). 135: ST30 punch P-3 → P-4 on 8 Dec 13:00, one hour before the lot (its run is longer), and coil change 9 Dec.

**Realistic noise kept:** `cracked` free text from the QC tablet (one warning per week), supplier codes with trailing spaces, ST30 PC clock 2 min slow, warm-up force after breaks, scratches and dimension rejects spread over each week, trucks to OEM-A only Mon/Wed/Fri (so suspect parts sit in WH-2 and FG-07 at export time).
