# Brief: Ruveqalabs 8D / CAPA Copilot (sub-app 1) — application flow

**FigJam flows:** https://www.figma.com/board/vI9zr8edhA4Sf3dIS3xgCq/Untitled
**Date:** 2026-12-06
**Step in this round:** ③ 3b, application flows only (UX seats: Maya, Arjun). Wireframes, design system and hi-fi screens come in the next round.

## His thoughts (as written)
> once [the council is] done just sit with the figma-design-squad UX designers to build the application flow. plan everything, how this sub application will work completely with MES data and so on. Where AI comes into picture. how data flows start application will work on it and so on.

## What we understood
- Source of truth: Architect Council blueprint "Sub-app 1 Blueprint — 8D / CAPA Copilot (finalized)" (https://claude.ai/artifact/Toh3GLGmsbggwv4hsho2L3) and the spec doc tabs 04, 09, 10, 11, 14.
- He wants to see the whole app working end to end: data in → NCR → investigation → containment → cited 8D → approval → CAPA → close, with the AI touchpoints and failure paths visible.
- He prefers diagrams over tables.

## Product
- What it is: AI-assisted 8D / root-cause investigation on the plant's own MES data, read-only toward plant systems.
- Platform: web. Laptop 1440×1024 for office roles; shared floor tablet 834×1194 for containment. No phones on site.
- Primary user: quality engineer (QE). Approver: quality head. Also admin, action owner, auditor/viewer, floor operator (containment only).
- Main job: answer a customer complaint with evidence in hours, not days, and contain only the affected stock.

## Scope (flows)
- F0 Entry: sign-in (email or employee ID), plant picker, role home.
- F1 Data import (admin/QE).
- F2 Complaint → NCR → investigation → containment (QE) — flagship.
- F3 Floor containment on the shared tablet (operator).
- F4 Cited 8D → review → approval / return (QE, quality head).
- F5 CAPA → verification → close → PDF (QE, action owners, quality head).
- F6 Ask the MES (any role).
- Added by squad: AI-unavailable path, unknown-serial path, no-permission states, session-expired overlay, notifications panel, record history panel.
- Out of scope: SPC alerts, PFMEA editing, supplier, OEE, handover, SSO, phone layouts.

## Look and feel
- Signal design system only (cobalt brand, iris violet reserved for AI). Dense but calm; one primary action per view.

## Assumptions
- Council decisions D1–D8 in the blueprint are approved as written (floor tablet = containment only; quality head approves every 8D; no self-approval; English only).
- Screen ids follow the spec (S01–S17, auth S01a–S01m).

## Definition of Done (this round)
- [x] research.md and inspiration.md (UX lenses only)
- [x] flows.md: IA, flows with failure paths, screen inventory with states, interaction map, accessibility and responsive plans
- [x] FigJam: navigation map + one flow diagram per core flow
- [ ] Next round: grey wireframes per screen, then Leo/Zara hi-fi + prototype

---

# Round 2 · 7 Dec 2026 — hi-fi screens + prototype for the v1 pilot cut

**His thoughts:** "its time to start developing the first sub application which is 8D/CAPA one. lets plan the development and then once you planned then sit with figma-design-squad team to develop it."
**Plan it serves:** `docs/plans/8d-capa-v1.md` (council decision D-001, pilot cut). Screens are needed one slice ahead of the build.
**Figma file:** https://www.figma.com/design/xDBuhKqFlWOUsk0iHNofk7 (page "Flows & Wireframes" holds round-1 workspace screens, dark + light).

## Scope changes from round 1 (D-001)
- Remove: the "Similar past case" block in the evidence drawer and any past-cases panel; any D6–D8 verification column or "Verified" stage in Act and close (CAPA = task list → quality head closes).
- Add: export of the approved 8D to the customer's template (Word / PDF) with a preview.

## Screen inventory for round 2 (slice order)
| # | Screen | Status before round 2 | Needed by |
|---|---|---|---|
| 1 | Import wizard: Upload · Map · Validate (with errors) · Done + data-health card | missing | 14 Dec |
| 2 | New NCR (+ unknown-serial error) · Workspace 1 Contain · Floor tablet task list (+ done) | exists, states missing | 18 Dec |
| 3 | Workspace 2 Find cause (loading steps, success) · evidence drawer | exists, remove past case | 22 Dec |
| 4 | Workspace 3 Write 8D (+ AI-unavailable banner, returned-with-comments) | exists, states missing | 26 Dec |
| 5 | Workspace 4 Approve (+ author can't approve, return dialog) · 5 Act and close · Export preview | exists, export missing | 31 Dec |
| 6 | Home (QE "needs me") · NCR list (+ empty) · Ask the MES ⌘K (answer + can't answer) | missing | 3 Jan |

Main size: laptop 1440×900, dark (Signal default). Light versions via the Semantic variable mode where cheap. Floor tablet 1024×768 light (floor polarity).

## Definition of Done (round 2)
- [ ] Every screen above, hi-fi in Signal variables and the existing components, realistic BRK-220 content, auto-layout
- [ ] States listed above present
- [ ] Prototype: one flow start per core flow (Import, Complaint → closed 8D, Floor containment, Ask the MES), back path everywhere
- [ ] screens.md lists screen → node id → status; crit against the rubric; learnings appended

---

# Round 3 queue · from the approved demo dataset (7 Dec 2026)

Source of truth for every number: `database/seeds/demo_brk220/README.md` (v1.0) and its `answer_key.json`. Fix in Figma (page 0:1) before slice 2 screens are built:
1. Find cause 4:107 (+ light 6:460, loading 12:592): 3 causes, not 2 — "Press force at ST20", "Die T-42 after the 18 Nov regrind", "OP29 at ST30 without a valid certificate"; ML-8815 ruled out.
2. Evidence drawer 4:107: replace BR8001–BR8003 with generator serials (format BRK220-L3-0047812).
3. Ask the MES answer 13:1760: ML-8815 = 0043542–0048415, 4,874 parts, 18 Nov 06:10 – 21 Nov 09:50; dispatch rows from the generator.
4. Validate 12:879: Genealogy row 812 value = BRK220-L3-003962; QC warnings shown as "QC · 164 rows, first row N" (N from expected_validation.json).
5. Done 12:1100 data health: "Covered 15 Aug – 21 Nov".
6. Left rail labels and missing chips (Contained, Returned, Actions open) from round 2's known limitations.
Outside Figma (copy owners): landing `frontend/src/features/landing/content.ts` "Inspector OP29 logged the first defect at 21:55" → OP29 started die T-42 at 21:55, first crack logged later that night; Docs lessons "37 of 480 parts rejected" → "14 returned, 1,246 suspect", genealogy "41.8 kN" → an ST20 value near 182 kN.
