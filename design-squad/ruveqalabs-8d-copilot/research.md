# Research (Maya)

## 1. Problem statement
A quality engineer at a Tier-2/3 automotive supplier needs to answer a customer complaint with an evidence-backed 8D because the OEM rates them on it, but today the evidence is spread across MES exports, Excel, logbooks and old 8Ds, so it takes days and root causes are often guessed.

## 2. Personas
**Priya, quality engineer (primary).** Goal: close CC-2026-118 with a root cause her quality head and the OEM accept. Context: company laptop at her desk and in the quality room; 3–5 open complaints at once; customer deadline for D3 within 24–48 h (assumption). Frustrations: hunting data across systems, over-sorting, rewriting 8D text. Tech comfort: high in Excel, medium in MES screens.

**Rakesh, quality head (approver).** Goal: approve only 8Ds that will survive the customer review. Context: laptop, meetings most of the day, approves in short gaps. Frustrations: weak root causes ("operator mistake"), no time to re-check evidence. Tech comfort: medium.

**Floor operator (containment only).** Goal: sort the listed stock and tick it off. Context: shared floor tablet, gloves, noise, shift pressure. Signs in with employee ID + PIN.

## 3. Jobs to be done
1. When a complaint arrives, I want to know exactly which parts are suspect, so I can block only those and protect delivery.
2. When I investigate, I want the system to show what separates bad parts from good ones, so I can find the cause from data, not guesses.
3. When I write the 8D, I want a draft where every sentence shows its proof, so I can edit fast and defend it to the customer.
4. When I approve an 8D, I want the evidence beside the text, so I don't rubber-stamp it.
5. When I sort stock on the floor, I want a short list I can tick off, so the containment record is complete.
6. When anyone asks "where did lot ML-8815 go?", I want an answer with records in seconds, so audits and recalls don't wait for IT.

## 4. Top 3 user problems (ranked; drive the flows)
1. Evidence is scattered and slow to join → F2 investigation runs automatically after one click.
2. Containment is too wide or too narrow → F2 suspect-range panel + F3 floor tasks.
3. 8D writing is slow and weakly evidenced → F4 cited draft with sentence-level review.

## 5. Competitors (positioning, one line each; not re-verified this round)
- Enterprise QMS suites with CAPA modules: complete but heavy and priced for large OEM-tier firms.
- Excel/Word 8D templates: the real incumbent at target plants.
- MES vendor quality modules: hold the data but rarely draft or explain.

## 6. UX trends that fit (from the hunt)
- Inline citation chips + evidence panel (trust in generated text).
- Progressive steps for long AI jobs (liveness, partial results).
- Output staging with approve / edit / reject (human control, audit).

## 7. Content model (demo plant)
- NCR: NCR-MNS-2026-014 · customer complaint CC-2026-118 · part BRK-220 bracket · defect `crack_visual` · 14 returned serials · Line 3 · owner QE · status.
- Suspect range: first part after die T-42 change at 21:55 → last part before fix; serial count; locations (plant, warehouse, at customer).
- Factor: name (press force, die T-42, inspector OP29), effect, chart, record links; ML-8815 shown as "not a cause".
- Timeline event: time, type (recipe change, tool change, alarm), station (ST20, ST30).
- Past case: title, part, root cause, fix, similarity.
- 8D sentence: section D2–D7, text, citations[], state (AI draft / accepted / edited / human).
- CAPA task: action, owner, due date, status, verification evidence.

## 8. Success metrics (UX)
- A new QE completes F2 → F4 on the demo data with only the in-app guide (PRD NFR).
- Time from "Create and investigate" to the first panel visible: under 10 s; all panels under 2 min (PRD).
- 100% of AI sentences reviewed before submit (enforced by the flow).

## 9. Risks and assumptions
- Assumes QEs trust drafts when every sentence shows its source (PRD assumption; test in walkthroughs).
- Floor tablet use with gloves needs large targets; not yet tested on site.
