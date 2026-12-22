# Defect Pareto and trends, first version: plan

22 Dec 2026 · **Status: built, all 6 tasks done on 22 Dec, not live.** Plan and Figma screens approved by Swatantra the same day. Walkthrough: `defect-pareto-walkthrough.md`. Docs: `product/defect-pareto`, `quality/pareto-charts`. Going live waits for the joint go-live (D-020). Chosen in Founder's Arena on 22 Dec as the tool after Process capability (D-020: quality tools first).
Owners: Kiran (scope), Ingrid (Pareto rules), Tanvi (answer key), Sara (the inspection read), Elena (safety), Nikhil (AI: none in this version), Maya and Leo (screens), Naina and Ravi (build).
Sixth application in Quality Intelligence, after NCRs and 8D, Traceability Q&A, Drift warnings, Supplier quality and Process capability.

## Goal

Tell the quality engineer **which few defects make most of the rejects, and which one is getting worse**, in one bar chart and one sentence, with the parts and stations behind each bar one click away.

**Example, on the demo plant** (from the planted settings in `demo_brk220/scenario.toml` and `ncr_pack`, not from the app):

| Week | What was planted | The Pareto should say |
|---|---|---|
| 47 | 164 cracks (CRK-01) at ST30 after the die change to T-42; 18 scratches; 12 dimension rejects | Cracks are 85% of the week's rejects; "rising" not judged yet (the first week of data has no two earlier weeks) |
| 48 | Normal running on T-41; a few scratches | Nothing rising |
| 49 | Blank die B-07 refitted without regrind: about 60 burrs (BUR-04) until it was pulled | Burrs are new this week and rising |
| 50 | Undersize nut threads: one lab audit fail; normal dimension rejects | Nothing rising (one lab fail is not a trend) |

## Done when

1. On the demo data, every count matches an answer key written from the planted settings, not from the app's output.
2. **Parts, not rows:** a part counts once per defect, however many times its row was loaded. The same file loaded twice counts once. When two loads disagree on the same part and check, the later load wins. (The local demo database has exactly this: week 47 loaded twice, once from a re-export where 29 parts changed from pass to fail.)
3. The Pareto shows defects worst first, with the running share (for example, "2 defects make 80% of rejects"). Rejects with no defect code show as their own bar, "No defect code", never hidden.
4. Each defect has a reject rate per 1,000 parts checked, so a busy week doesn't look worse just for making more parts.
5. **Rising:** a defect is marked rising when its latest-week rate is at least twice its rate over the weeks before and at least 5 more parts were rejected. It needs at least two earlier weeks. Burrs in week 49 are rising; nothing in weeks 48 and 50 is. *(Corrected 22 Dec while writing the key: week 47 was listed as rising, but it is the first full week of data, so the approved rule cannot judge it.)*
6. One defect opens a page with its weekly trend, the stations and part numbers it came from, and the list of rejected parts (each opens in Traceability Q&A).
7. A filter by line, station or part number narrows everything at once.
8. Nobody sees another company's or plant's rejects.
9. Kavya completes a walkthrough in the browser without help.

## What it covers

| Covered | Not covered (and why) |
|---|---|
| In-house inspection rejects with a defect code, from the plant files | Customer complaints and supplier NCRs: Supplier quality and NCRs already show those; linking comes later |
| Count, share and rate per 1,000 checked, by defect, station, line and part number | Cost of each defect (scrap and rework cost): no cost data in plant files yet |
| Last 4 weeks, 13 weeks or all (the same switch as Process capability) | **Split by shift, operator or inspector:** Elena's rule, the app never points at a person. Cracks "caught by B shift" says who inspected, not who caused them |
| CSV download | Changing defect codes: master data already does that |

## How it works

1. Plant files load as today. Inspection results are already in `quality_results` (28,700 rows on the demo plant, week 47 counted twice), with the defect code cleaned at import: the QC tablet writes "cracked", and the row is stored as CRK-01 with the original word kept.
2. **Our code** (no AI) keeps one result per part, check and time, the newest load winning, then counts rejected parts per defect, week, station and part number. Parts checked come from the same rows, so the rate's two numbers come from one read.
3. Rows that carry a quantity instead of a serial (batch checks: `qty_checked`, `qty_failed`) count their quantities.
4. The list page shows the Pareto bars with their running share and the "rising" mark. A bar opens the defect's page.

## Who can do what

Uses the existing `INVESTIGATE_8D` action at view level: quality engineers, quality heads, process engineers, production supervisors, plant heads, supplier quality engineers and auditors can see it. *Why this action:* a Pareto is where an investigation starts. Nothing to act on yet, so no new action.

## Architecture

```mermaid
flowchart TD
  Q[(mesdata: inspection results, defect codes)] --> P[pareto: rules and service, NEW]
  P --> A[API: /pareto]
  A --> S[Pareto screens, NEW]
```

| Part | Job | Today |
|---|---|---|
| `mesdata` | One new read: rejected and checked parts per defect, week, station and part number, one result per part and check | New read in `series.py`'s style |
| `analytics/pareto.py` | The pure rules: order, running share, rate, rising | New, next to `capability.py` |
| `pareto` module | `service.py` reads through `mesdata`'s and `masterdata`'s services, never their repositories | New |
| Frontend | `features/pareto/`, the tile in `portal/catalog.ts` | New |

**No new tables and no migration.** Worked out when someone opens the page, like Process capability. Target: under a second on the demo plant.

**API**

| Call | Does |
|---|---|
| `GET /pareto?weeks&line&station&part_no` | Defects worst first: parts, share, running share, rate, rising |
| `GET /pareto/{defect_code}` | Weekly trend, stations, part numbers, rejected parts |
| `GET /pareto/download.csv` | The list as CSV, recorded in the audit trail |

## Build order

One task at a time; each ends with passing tests.

| # | Task | Owner | Done when |
|---|---|---|---|
| 1 ✅ | **Answer key** from the planted settings: rejects per defect, week and station for weeks 47 to 50, plus small fake cases (no code, batch rows, same file twice, a later load that disagrees) | Tanvi, Ingrid | A small script prints the expected table |
| 2 ✅ | **Rules:** `analytics/pareto.py`, pure functions | Aman | "Done when" 3 to 5 pass against the key |
| 3 ✅ | **Screens in Figma:** list, one defect, empty, loading, error, in light and dark | Maya, Leo | Swatantra approves them |
| 4 ✅ | **Service and API**, through `mesdata`'s service | Aman, Sara | Every key count exact on the loaded demo plant; week 47 loaded twice counts once; the 29 disagreeing parts follow the later load; RLS test; another plant sees nothing; under a second |
| 5 ✅ | **Screens in code**, Signal tokens only | Naina, Ravi | Matches Figma; `make web-check` passes; seen in the browser in light and dark |
| 6 ✅ | Kavya's walkthrough, docs page, Learn lesson "Reading a Pareto" | Kavya, Tara, Devika | "Done when" 9 |

## Linking later (D-020's second step), noted now so the design allows it

- **NCRs:** "Raise an NCR" from a rising defect, with the parts already listed.
- **Process capability and Drift:** a rising defect at a station shows that station's Cpk and any drift warning next to it (week 47: cracks at ST30 next to ST20's Cpk falling to 0.13 on T-42).
- **8D:** Find cause uses "cracks rose from 3 to 164 a week after the die change" as a lead.

## Risks

| Risk | What we do |
|---|---|
| **Counting rows instead of parts doubles a defect** when a file is loaded twice; it already happened on the demo database | "Done when" 2, with the real case as a test |
| A busy week looks like a quality problem | Rate per 1,000 checked ("Done when" 4) |
| Rejects with no or messy codes vanish from the chart | Their own "No defect code" bar; codes cleaned at import |
| "Rising" fires on noise and people stop reading it | At least twice the rate **and** at least 5 more parts **and** two earlier weeks |
| A split by shift or inspector reads as blame | Not built (Elena) |

## What Swatantra approves

1. The scope: in-house inspection rejects by defect, station, line and part number; our code, no AI, read only; no split by shift or person.
2. The rules: parts not rows, the later load wins, and "rising" means at least twice the rate and at least 5 more parts.
3. Who sees it: everyone with view access to 8D investigations, supplier quality engineers and auditors included.
4. Starting task 1. The screens come back for a separate approval in Figma, before any screen code.

## Decisions and learnings at the end (22 Dec)

- **A week with no inspection results is named on the defect's page.** *Why:* the rule compares with the earlier weeks that have data, so "2 weeks before" read as W47 and W48 when W48 was never loaded.
- **The counts are read in one statement instead of two, and one defect's parts in one instead of two.** *Why:* each ran the same heavy one-result-per-check read.
- **Postgres's query compilation (JIT) is off for these reads only.** *Why:* it took 330 of 560 ms, because Postgres guesses over 100 times too many rows after the join to part numbers. *Options:* an index or a cache (more to keep right); off for the whole database (touches every other query).
- **The bare 404 is left for the Designers.** *Why:* every new screen is designed in Figma first, and all the quality tools share the gap.
- **Learning:** time a page on a full month of data, not on what happens to be loaded. With three weeks it just met the target; with four it missed it.
- **Learning:** read the query plan before rewriting a query. Merging the reads alone changed little; the plan showed the real cost.
