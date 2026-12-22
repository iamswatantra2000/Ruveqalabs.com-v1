# Process capability (Cp/Cpk), first version: plan

22 Dec 2026 · **Status: approved 22 Dec by Arjun on Swatantra's instruction ("Arjun, just approve on behalf of me"): scope, the 1.33 / 1.67 colours, and starting task 1. The Figma screens still need Swatantra himself.** Chosen in Founder's Arena on 22 Dec (D-020: quality tools first).
Owners: Kiran (scope), Ingrid (capability rules), Tanvi (answer key), Vikram (design), Elena (safety), Nikhil (AI: none in this version), Maya and Leo (screens), Developers (build).
Fifth application in Quality Intelligence, after NCRs and 8D, Traceability Q&A, Drift warnings and Supplier quality.

## Goal

For every measurement at every station, tell the quality engineer **whether the process can stay inside its limits**, in one colour and one sentence, with the numbers behind it one click away.

**Example, on the demo plant** (from the planted settings in `demo_brk220/scenario.toml`, not from the app):

| Station | Measurement | Limits | Planted | Cpk | Says |
|---|---|---|---|---|---|
| ST10 | press force | 280–340 kN | 310 ± 6 | 1.67 | Capable |
| ST20 on tool T-41 | press force | 160–195 kN | 181.5 ± 3.2 | 1.41 | Capable, but close to the 1.67 target |
| ST20 on T-42 after regrind | press force | 160–195 kN | 192.6 rising to 194.8, ± 3.4 | 0.13 | Not capable: running at the upper limit |
| ST30 | press force | 40–58 kN | 48 ± 2.2 | 1.21 | Not capable: off centre (Cp 1.36 if centred) |
| ST40 | marking force | 0.8–1.6 kN | 1.2 ± 0.08 | 1.67 | Capable |

## Done when

1. On the demo data, every Cp and Cpk is within ±0.10 of an answer key written from the planted settings, not from the app's output.
2. Each measurement shows green (Cpk ≥ 1.67), amber (1.33 to 1.67) or red (below 1.33): the usual automotive targets. The plant can change these numbers later; not in this version.
3. Each one says, in one plain sentence, **why**: "spread too wide", "off centre, closer to the upper limit", or "capable".
4. Cpk is worked out per tool when the tool changed (ST20 above shows two rows, not one blurred number).
5. With too few parts (under 100), no limits, or only one limit, it says so instead of showing a number that can't be trusted (one limit gives Cpk on that side only).
6. When the values are clearly not bell-shaped, it warns "read with care" (parts found outside the limits differ a lot from what Cpk predicts).
7. A weekly trend shows whether capability is getting better or worse.
8. Nobody sees another company's or plant's measurements.
9. Kavya completes a walkthrough in the browser without help.

## What it covers

| Covered | Not covered (and why) |
|---|---|
| Every measurement with limits in the loaded plant files | Pass/fail checks: capability needs numbers |
| Cp, Cpk (short-term, within groups of 25) and Pp, Ppk (whole period) | Changing limits or targets: we only read |
| Per station, machine, tool and part number | Gauge R&R (measurement error): needs a separate study file |
| Last 4 weeks by default; pick another period | PPAP reports and PDFs: version 2, if engineers ask |
| CSV download | Live machine data: later |

## How it works

1. Plant files load as today. Measurements and limits are already in `process_parameters` (150,000 values on the demo plant, 110,000 of them with limits).
2. **Our code** (no AI) groups values per station, machine, tool and part number, in groups of 25 in time order, starting afresh at every tool change. This is the same grouping Drift warnings already uses, read through `mesdata`'s service.
3. Short-term spread comes from inside the groups; long-term spread from all values. Cp, Cpk, Pp and Ppk follow the published AIAG SPC formulas.
4. The list shows one row per measurement, worst first. A row opens a page with a histogram against the limits, the weekly trend, and the sentence.

**Words on the screen.** Most engineers know "Cpk 1.33", but not all supervisors do. The screen leads with the colour and the sentence; the numbers sit underneath. A short Learn lesson, "What Cpk means", is linked from the page (Tara, Devika).

## Who can do what

Uses the existing `ACT_ON_SPC` action in `backend/app/core/permissions.py`, as Drift warnings does: quality engineers, quality heads, process engineers, production supervisors, plant heads and auditors can see it. Nothing to act on yet, so no new action.

## Architecture

```mermaid
flowchart TD
  M[(mesdata: values, limits, tool changes)] --> C[capability: rules and service, NEW]
  C --> A[API: /capability]
  A --> S[Capability screens, NEW]
```

| Part | Job | Today |
|---|---|---|
| `mesdata` | Group statistics per series (already used by Drift), limits per series | Built; maybe one new read for the long-term spread |
| `capability` | `analytics/capability.py`: the pure calculation, no database (built). `service.py`: reads through `mesdata`'s service, never its repository | New |
| Frontend | `features/capability/`, the tile in `portal/catalog.ts` | New |

**No new tables and no migration.** It is worked out when someone opens the page. *Why:* fewer moving parts. If it gets slow on a big plant (Sara's watch point: 150,000 rows today), we add a weekly roll-up then.

**API**

| Call | Does |
|---|---|
| `GET /capability?from&to` | One row per measurement in the person's plants, worst first |
| `GET /capability/{series}` | Histogram bins, weekly trend, the sentence |
| `GET /capability/download.csv` | The list as CSV, recorded in the audit trail |

## Build order

One task at a time; each ends with passing tests.

| # | Task | Owner | Done when |
|---|---|---|---|
| 1 ✅ | **Answer key** from the planted settings, plus small fake series: centred, off centre, wide, one limit, no limits, 60 parts, not bell-shaped | Tanvi, Ingrid | A small script prints the expected table |
| 2 ✅ | **Rules:** `analytics/capability.py`, pure functions, next to the drift rules | Aman | "Done when" 1 to 6 pass against the answer key |
| 3 | **Screens in Figma:** list, one measurement, empty, loading, error, in light and dark | Maya, Leo | Swatantra approves them |
| 4 | **Service and API**, through `mesdata`'s service | Aman, Sara | Every key row within ±0.10 on the loaded demo plant; ST20 shows T-41 and T-42 as two rows (blurred, week 47 reads 0.72); ST10's trend dips red in week 49 (blank die B-07 refitted without regrind, `ncr_pack`); RLS test; another plant sees nothing; same file loaded twice counts once; under a second on the demo plant |
| 5 | **Screens in code**, Signal tokens only | Naina, Ravi | Matches Figma; `make web-check` passes; seen in the browser in light and dark |
| 6 | Kavya's walkthrough, docs page `process-capability.mdx`, Learn lesson, ADR | Kavya, Tara, Devika, Vikram | "Done when" 9 |

## Linking later (D-020's second step), noted now so the design allows it

- **Drift warnings:** each warning shows the measurement's Cpk before and after the drift.
- **8D:** Find cause shows "Cpk at ST20 fell from 1.41 to 0.13 after the tool change" as a lead.
- **PFMEA gap finder:** a low Cpk with a low occurrence rating is a gap.

## Risks

| Risk | What we do |
|---|---|
| **A wrong-looking number loses trust at once.** Engineers check Cpk by hand | Answer key from planted settings; show how each number was made |
| Values that aren't bell-shaped make Cpk misleading | "Read with care" warning ("Done when" 6); proper non-normal methods later if engineers ask |
| Tool changes mixed into one number hide the real problem | Per-tool rows ("Done when" 4) |
| Plants with no limits in their file | Say so plainly and name the missing column |

## What Swatantra approves

1. The scope: Cp, Cpk, Pp and Ppk for every measurement with limits, by our code, no AI, read only.
2. The 1.33 / 1.67 colours as the default.
3. Starting task 1. The screens come back for a separate approval in Figma, before any screen code.
