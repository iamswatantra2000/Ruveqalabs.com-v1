
## Wireframes (Arjun, 3b) — page "📚 Docs · Cover & Flows" (61:369)
| id | node | size |
|---|---|---|
| Cover | 65:369 | 1440×900 |
| IA / Sitemap | 65:747 | 2024×1238 |
| Flow F1 Learn path | 67:565 | board |
| Flow F2 Search | 67:694 | board |
| Flow F3 Tutorial | 67:775 | board |
| Flow F4 Glossary and Term | 67:1094 | board |
| Flow F5 Ask the docs | 67:1169 | board |
| Flow F6 404 / offline / error | 67:1230 | board |
| D01-docs-home | 68:842 | 1440×900 |
| D02-learn-track | 68:944 | 1440×900 |
| D03-lesson-8d | 68:1094 | 1440×900 |
| D04-lesson-genealogy | 68:1207 | 1440×900 |
| D05-quiz | 69:679 | 1440×900 |
| D06-tutorial-quickstart | 69:794 | 1440×900 |
| D07-explain-what-is | 69:917 | 1440×900 |
| D08-glossary | 69:1025 | 1440×900 |
| D09-search | 69:2043 | 1440×900 |
| D10-planned-module | 69:2140 | 1440×900 |
| D11-academy-progress | 69:2226 | 1440×900 |
| D12-ask-docs | 69:2345 | 1440×900 |
| D13-lesson-floor-1024 | 71:2 | 1024×768 (Light mode) |
| D14-not-found-offline | 71:35 | 1440×900 |

## Diagrams & Playgrounds (page "📚 Docs · Diagrams & Playgrounds", 62:2) — Zara

| Name | Node id | Variants |
|---|---|---|
| Docs/Part panel (component, props Title / Body / Counter) | 65:943 | single; 288 wide, "n of m" + ← → hints |
| Docs/Diagram frame | 65:991 | Layout=Beside 65:955 (laptop, panel 288 beside) · Layout=Below 65:973 (floor 1024, panel below) |
| Docs/Diagram/8d-steps | 67:564 | Part=D0 67:24 · D1 67:84 · D2 67:144 · D3 67:204 · D4 67:264 · D5 67:324 · D6 67:384 · D7 67:444 · D8 67:504 |
| Docs/Diagram/ncr-lifecycle | 67:1683 | Part=Draft 67:1291 · Investigating 67:1347 · Contained 67:1403 · 8D in review 67:1459 · Actions open 67:1515 · Verifying 67:1571 · Closed 67:1627 |
| Docs/Diagram/fishbone | 67:2168 | Part=Head 67:1804 · People 67:1856 · Machine 67:1908 · Material 67:1960 · Method 67:2012 · Measurement 67:2064 · Environment 67:2116 |
| Docs/Diagram/genealogy-trace | 68:841 | Part=Backward 68:679 · Forward 68:760 |
| Docs/Diagram/isa95-levels | 69:678 | Part=Level 4 69:423 · Level 3 69:474 · Level 2 69:525 · Level 1 69:576 · Level 0 69:627 |
| Docs/Playground/suspect-range | 69:2042 | State=Default 69:1657 · Good range 69:1783 · Too tight 69:1909 |
| Docs/Playground/problem-statement | 71:848 | State=Example 71:649 · With checks 71:712 · Copied 71:782 |
| Docs/Playground/five-why | 72:684 | State=In progress 72:553 · Complete 72:603 · Print view 72:663 |
| Docs/Playground/oee | 73:1344 | State=Default 73:1216 · Invalid input 73:1277 |
| Docs/Playground/cpk | 74:718 | State=Off-centre 74:566 · Centred 74:643 |
| Docs/Playground/control-chart-rules | 77:776 | State=In control 77:573 · Rule 1 fires 77:635 · Rule 2 fires 77:702 |
| Icons used (local copies of Signal Lucide icons, Icon/*) | 65:638 | 18 icon components |

Status: built, dark, every fill/stroke bound to Signal variables; screenshots checked per batch (no clipping/overlap left).

## Docs components (page "📚 Docs · Components", 61:370) — Leo, 3c

All dark by default (sections set Signal = Dark explicitly; switch to Light 2:2 by mode). Every fill/stroke bound to Signal; padding/gap/radius bound to Layout where a step exists. Audit: 0 unbound solid paints on the page.

| Section frame | Node id |
|---|---|
| § 00 · Foundations (icons + Docs/* type ramp) | 65:415 |
| § 01 · Shell | 67:856 |
| § 02 · Primitives | 68:193 |
| § 03 · Reading | 69:1404 |
| § 04 · Quiz | 71:1166 |
| § 05 · Do it (Steps, TryIt, RoleTabs) | 73:966 |
| § 06 · Page end | 75:522 |
| § 07 · Search | 78:552 |
| § 08 · Cards | 79:657 |

| Component | Node id | Variants / props |
|---|---|---|
| Docs/Icon/* (29 Lucide icons, 16 px, 1.5 stroke) | 65:422 … 65:601 | search 65:422, sparkles 65:429, info 65:436, target 65:443, triangle-alert 65:450, check 65:455, x 65:461, circle-check 65:467, circle-x 65:474, circle 65:479, circle-dashed 65:491, circle-half 65:497, chevron-right/down/left 65:502/507/512, external-link 65:519, play 65:524, thumbs-up/down 65:530/536, rotate-ccw 65:542, clock 65:548, arrow-right/left 65:554/560, lock 65:566, corner-down-left 65:572, link 65:578, file-search 65:586, hash 65:594, menu 65:601 |
| Docs/Top bar | 67:1803 | State = Visitor (Open app + Sign in) · Signed in (Open app + avatar) |
| Docs/Nav item | 67:878 | State = Default · Hover · Current · Done · Coming soon; text prop Label |
| Docs/Nav group | 67:903 | State = Expanded (6 item slots, hide unused) · Collapsed; text prop Group |
| Docs/Left nav (264) | 67:904 | single; README.md groups: Start here / Using Ruveqalabs today / Planned / Look things up |
| Docs/TOC item | 67:1009 | State = Default · Hover · Active × Level = H2 · H3; prop Label |
| Docs/TOC (224, "On this page") | 67:1010 | single; 8D lesson headings |
| Docs/Breadcrumbs | 67:1093 | Levels = 2 · 3 · 4 · Truncated |
| Docs/Status pill | 68:235 | Status = Planned · Coming soon · Draft · In progress · Done · Not started |
| Docs/Type pill | 68:250 | Type = Lesson · Tutorial · How-to · Explanation · Reference · Release note |
| Docs/Progress bar | 68:260 | Value = 0 · 33 · 66 · 100 |
| Docs/Code (inline ID chip) | 68:272 | Kind = ID · Serial · Lot · Path |
| Docs/Toast | 68:305 | State = Saved (visitor) "Progress saved in this browser" · Saved (signed in) · Storage blocked |
| Docs/Page header | 69:1499 | Type = Lesson (with Goal line) · Tutorial · Explanation · Reference |
| Docs/Callout | 69:1545 | Type = Note · Tip · Warning · AI; prop Body |
| Docs/Term | 69:1557 | State = Rest · Hover · Focus · Open; prop Term |
| Docs/Term popover | 69:1586 | Mode = Desk (hover) · Touch (toggletip); props Term, Definition |
| Docs/Table row | 69:1611 | Kind = Header · Default · Hover; props C1–C3 |
| Docs/Table | 69:1612 | single; 5W2H table from describe-a-problem.mdx |
| Docs/Quiz option | 71:1202 | State = Default · Hover · Selected · Correct · Wrong; prop Label |
| Docs/Quiz card | 71:1368 | State = Unanswered · Selected · Correct · Wrong · End · passed · End · below 80% |
| Docs/Step | 73:998 | State = Todo · Done; props Title, Body, Connector (boolean) |
| Docs/Steps (block) | 73:999 | single; "2 of 6 done", Start over, 6 quick-start steps |
| Docs/TryIt | 73:1116 | Mode = Button (+ "Demo plant — fake data") · Recording (fallback thumbnail) |
| Docs/Role tab | 73:1136 | State = Default · Hover · Focus · Selected; prop Label |
| Docs/RoleTabs | 73:1215 | Selected = Quality engineer · Quality head · Admin · Evaluator |
| Docs/Feedback | 75:580 | State = Ask · Yes · thanks · No · comment · Sent |
| Docs/Next | 75:613 | State = Default · Hover · Page completed; prop Title |
| Docs/Pager | 75:649 | Show = Both · Previous only · Next only |
| Docs/Search row | in 78:552 | State = Empty · Typing |
| Docs/Search group label | in 78:552 | single |
| Docs/Search result | in 78:552 | State = Default · Highlighted; props Title, Snippet (1 line, truncates) |
| Docs/Search ask row (Iris) | in 78:552 | State = Default · Highlighted; prop Label |
| Docs/Search footer (keycaps) | in 78:552 | single |
| Docs/Search empty | in 78:552 | single |
| Docs/Search overlay (assembled) | 78:751 | State = Results · No results |
| Docs/Lesson card | 79:758 | Status = Not started · In progress · Done · Coming soon · Planned |
| Docs/Section card | 79:856 | Status = Not started · In progress · Done · Coming soon · Planned |

Text styles added (Docs/*): H1 32/40, H2 24/32, H3 20/28 (Funnel Display SemiBold), H4 16/24 (Funnel Display Medium), Lead 18/28, Body 16/26, Small 14/22, Caption 13/20 (Inter Regular), Code 14/22 (IBM Plex Mono Medium), Floor/Body 18/28 (Inter Medium), Floor/H1 34/42 (Funnel Display SemiBold).

## Hi-fi screens D01–D06 (page "📚 Docs · Screens · Home & Learn", 61:371) — Zara, 3d
1440 wide, dark (Signal mode set explicitly on each frame), shell = Top bar 56 + Left nav 264 + content 720 at x 328 + TOC 224 at x 1128; frame height = content.

| Screen / state | Node id | Notes |
|---|---|---|
| D01 · Docs home (returning) | 81:2 | Continue card (primary Continue), jobs row, 4 section cards (Planned pill), What's new rail |
| D01 · Docs home / first visit | 81:404 | no continue card; "New here?" card, primary Start the quick start |
| D02 · Learn track | 82:1147 | 3 modules, lessons 4–9 written (Done / In progress / Not started), 1–3 and 10 Coming soon; progress card, primary "Continue: Lesson 9 · Genealogy and traceability", progress-saved note |
| D03 · Lesson — The 8D method (default, D0 selected) | 83:873 | header + goal/time, Term 8D, Note, 8d-steps (wide 1008), table, AI callout, RoleTabs, quiz, Recap, Next, Further reading, Feedback, pager, TOC active "What 8D is" |
| D03 · … / part selected D3 | 83:2563 | diagram Part=D3, TOC active "The eight disciplines" |
| D03 · … / term popover open | 83:3041 | Term popover (Desk) open under "8D", glossary text |
| D04 · Lesson — Genealogy and traceability (backward, playground default) | 84:5054 | genealogy-trace + suspect-range (wide 1008), Tip + Note, TryIt, quiz, Next |
| D04 · … / forward selected | 84:5647 | |
| D04 · … / playground too tight (missed defect) | 84:5943 | warning names BR8047 |
| D04 · … / playground good range | 84:6371 | 38 parts, 4 of 4 |
| D05 · Quiz — 1 unanswered | 84:7870 | genealogy quiz Q1 |
| D05 · Quiz — 2 option selected | 84:8080 | |
| D05 · Quiz — 3 checked — correct | 84:8300 | primary Next question |
| D05 · Quiz — 4 checked — wrong, try again | 84:8528 | primary Try again |
| D05 · Quiz — 5 end — passed | 84:8759 | 4 of 4, You passed, Next lesson |
| D05 · Quiz — 6 end — below 80% | 84:8965 | 3 of 4, Not passed yet, Try again |
| D06 · Tutorial — Quick start (2 of 6 done) | 85:5154 | Note, TryIt (primary), Steps, What you did, quiz, Next, Feedback, pager |
| D06 · … / all 6 done | 85:5601 | all steps Done, bar 100, Next "Page completed" |

Status: built; each screen screenshot-checked, clipping/overlap fixed. Prototype wiring not done in this step.

### Prototype — D01–D06 (page 61:371) [Zara]

New D03 role frames (Tara's RoleTabs copy, Admin tab dropped): 88:9306 role Quality head, 88:9637 role Evaluator. 83:873 / 83:2563 / 83:3041 show Quality engineer.

Wiring: 177 actions (17 BACK). Every frame reachable from a flow start; every pushed screen has a back path (D01 home frames are roots; the popover-open frame closes back to 83:873).

| Flow | Start | Link |
|---|---|---|
| Learn path | D01 returning 81:2 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=81-2&starting-point-node-id=81-2 |
| Learn path — first visit | D01 first visit 81:404 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=81-404&starting-point-node-id=81-404 |
| Quiz | D05 unanswered 84:7870 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=84-7870&starting-point-node-id=84-7870 |
| Quick start tutorial | D06 2 of 6 85:5154 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=85-5154&starting-point-node-id=85-5154 |
| Suspect range playground | D04 too tight 84:5943 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=84-5943&starting-point-node-id=84-5943 |

## Docs hi-fi screens D07–D14 — Leo, 3d

Page "📚 Docs · Screens · Reference & AI" (80:2), 1440 dark:

| Screen | Node |
|---|---|
| D07 · Explanation — What is Ruveqalabs | 82:2 |
| D08 · Glossary — default / filtered ("Showing 3 terms") / no match | 83:1764 / 83:2074 / 83:2321 |
| D09 · Search — results / empty query (recent, popular) / no results / loading | 84:1027 / 84:1297 / 84:1524 / 84:1748 |
| D10 · Planned module — SPC Drift Early Warning | 84:9171 |
| D11 · Academy progress (P2, signed in) | 85:8635 |
| D12 · Ask the docs — answer with citations / streaming / not covered (P2, Iris) | 88:8764 / 88:8961 / 88:9120 |

Page "📚 Docs · Floor tablet & states" (61:372):

| Screen | Node |
|---|---|
| D13 · Floor tablet lesson, Genealogy — Light, 1024 full scroll | 89:2 |
| D13 · Floor tablet 1024×768 — TOC disclosure open | 90:783 |
| D13 · Floor tablet 1024×768 — nav drawer open | 90:906 |
| D14 · 404 — page not found | 91:681 |
| D14 · Offline | 91:870 |
| D14 · Page failed to load | 91:1016 |
| D14 · Loading skeleton | 91:1164 |
| Light check · D07 (Light mode) | 91:1310 |

Light-mode check issues (91:1310, 89:2):
- Top bar 67:1803 uses Logo/Horizontal/On dark (3:38, unbound vector fills), so the wordmark disappears in Light. Fix: swap to Logo/Horizontal/On light (3:75) by mode, or bind the logo vectors to fg tokens.
- Left nav and Part panel have no Floor density: nav rows stay ~32 px in the tablet drawer and the Part panel title/keycaps stay desktop size. Needs a Density=Floor variant (48 px rows).
- Page header Goal box and breadcrumbs stay at desktop sizes on the tablet.
- Everything else (surfaces, borders, status pills, AI callout, quiz, diagram) reads correctly in Light with no hard-coded colours.

### Prototype — D07–D12 (page 80:2) + cross-links from 61:371 [Zara]

Two pages, 33 frames, 582 actions (167 cross-page URL links, 44 BACK). All 33 frames are reachable from a flow start; everything except D01 first visit is reachable from "Learn path".

- **Glossary:** default → type in filter → filtered → retype → no match; clear (x / Clear filter) → default. On no match, "Search all docs" → D09 no results and "Ask the docs" → D12 not covered. "Used in" links go to D03 / D04.
- **Search:** empty → type → loading (after 0.6 s) → results. Retyping on results → no results, and clearing → empty. Results go to D04 / D04 forward / D08, and the ask row goes to D12. The empty-state rows go to D03 / D06 / D07 / D04 / D08. esc (footer and the Escape key) → back.
- **Ask the docs:** streaming → answer after 1.2 s (Smart Animate 240). Sources go to D04, D08 and D03 (D3 selected). A follow-up → not covered, and a not-covered follow-up → streaming.
- **D11 lesson rows:** go to D07 / D06 / D03 / D04. Rows for lessons 05–08 go to D02.
- **D10:** the lesson 7 card goes to D02.
- **Shell on every frame on both pages:**
  - top-bar search → D09 empty; Ask the docs → D12 streaming; logo → D01.
  - nav Reference → D08, Academy → D11, Planned modules → D10, Learn → D02, Get started → D06.
- **Linked from 61:371 frames:**
  - Popover "Open in glossary" → D08.
  - D01 Planned section card → D10.
  - D01 "What is Ruveqalabs" → D07: the "Start: What is Ruveqalabs" link on first visit, and the Start-here description on returning.
- **Back paths on 80:2:** breadcrumbs → BACK; the Escape key → BACK on every frame.

| Flow (page 80:2) | Start | Link |
|---|---|---|
| Search | D09 empty 84:1297 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=84-1297&starting-point-node-id=84-1297 |
| Ask the docs | D12 streaming 88:8961 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=88-8961&starting-point-node-id=88-8961 |
| Glossary | D08 default 83:1764 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=83-1764&starting-point-node-id=83-1764 |

Note: Figma only allows NAVIGATE between frames on the same page, so links between 61:371 and 80:2 use a URL action that opens the /proto/ link to that frame (in the same tab).

### Fix round — Leo, 3d
- Top bar 67:1803: logo wordmark bound to fg/primary and dot to accent/bg via instance overrides (both variants); Light copy 91:1310 now shows the wordmark. 3:38 / 3:75 untouched.
- Density=Floor variants (61:370): Nav item 92:6108–92:6117 (48 px), Nav group 92:6153 / 92:6175 (48 px header), Breadcrumbs 92:6121–92:6145 (48 px, Docs/Body), Page header 92:6179–92:6271 (Floor/H1, Floor/Body goal box).
- Part panel is now set 92:11727 on 62:2: Density=Default 65:943 (Zara's diagrams unchanged), Density=Floor 92:11715 (H3 title, Floor/Body, 48 px prev/next keys, no "to move" hint).
- Progress bar 68:260: added Value=50 (92:3782); D11 "2 of 4" bar 85:8874 set to 50.
- Applied Floor on D13 89:2, 90:783, 90:906 (page header, part panel, drawer nav); "Question:" / "Use it when:" bold.
- D07 table rows stay detached (see decision).

### Prototype — D13–D14 (page 61:372) [Zara]

New frame: **93:11252** "D13 · Lesson on floor tablet — Genealogy / Forward". It is a copy of 89:2 with the Forward diagram, the part panel set to 2 of 2, and the switch flipped. I added it because the Backward/Forward switch needs a second state to switch to.

- **D13:**
  - Menu → nav drawer 90:906 (Smart Animate 180). The drawer's close and scrim go back. Drawer nav items link to D02 / D06 / D11 / D10 / D08.
  - "On this page" → TOC open 90:783 (Smart Animate 180, keeps scroll). Collapsing it or picking a row goes back.
  - The Backward ↔ Forward switch and the part-panel ←/→ toggle between 89:2 and 93:11252.
  - Search → D09. "Take the quiz" → D05. "Mark as done" → D02: D13 has no Next component, so this stands in for Next → D02. Escape → back.
- **D14:**
  - 404: Go to Docs home → D01, Learn → D02, search → D09.
  - Offline and failed: Try again → loading skeleton; Docs home → D01; Learn → D02; search → D09.
  - Loading skeleton 91:1164 → D03 after 1.2 s.
  - The top bar and nav work as on the other pages.
- **Cross-page links** to 61:371 and 80:2 are /proto/ URL links, opened in the same tab.

| Flow (page 61:372) | Start | Link |
|---|---|---|
| Floor tablet lesson | D13 89:2 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=89-2&starting-point-node-id=89-2 |
| Error pages | D14 404 91:681 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=91-681&starting-point-node-id=91-681 |
| Error pages — offline | D14 91:870 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=91-870&starting-point-node-id=91-870 |
| Error pages — failed to load | D14 91:1016 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=91-1016&starting-point-node-id=91-1016 |

The extra "offline" and "failed" starts exist because nothing in the product links to those states; they are only reached when an error happens. "Light check · D07" 91:1310 is a review frame, not a flow, so I left it unwired.

### Fix round 1 — new components for Zara (Leo) — READY
- **Docs/Nav lesson** (set 96:7086, prop `Label#96:0`): Status Done / In progress / Not started / Coming soon × Current No / Yes × Density Default (32 px) / Floor (48 px). Indented 32 px, status glyph; Current = accent-subtle + 2 px accent bar + Semi Bold. Accessible name "<Label>, <status>" (in description).
- **Docs/Nav group** new variants `State=Expanded · lessons`: Density=Default 96:8280, Density=Floor 96:8370 — lessons lesson1..lesson10 sit under item2 "Learn quality and MES", pre-set to the D02 master state (1–3, 10 Coming soon; 4, 5, 6, 8 Done; 7 Not started; 9 In progress + Current). Hide or re-status per screen.
- **Docs/Nav item** Current (Default and Floor) now has a 2 px accent left bar + Semi Bold label (new styles Docs/Small Strong, Docs/Floor/Strong).
- **Quiz card** 71:1368 `State=End · below 80%` (71:1345) now has a "Continue anyway — your best score is saved" link row (96:8460). Unanswered hint now reads "Choose an answer first · 1–3 to pick".
- Fix round 1 new frames: D08 link copied 96:12382 · D09 search unavailable 96:12886 (overlay State=Unavailable 96:13643) · D11 empty (visitor) 96:12528 · D12 error 96:12188. Toast `State=Link copied` 96:11149. 93:11252 renamed "D13 · Floor tablet — Forward trace". Light check 91:1310 moved into section "Review · not a screen" 96:13981.

### Fix round 1 — Zara (61:371, 62:2)

New frames on 61:371:

| Frame | Id | What |
|---|---|---|
| D06 · Quick start / launch: demo coming soon (recording) | 96:13982 | TryIt Mode=Recording, "Screen recording · Demo plant coming soon": the version that ships first |
| D06 · Quick start / 0 of 6 | 96:14184 | all steps To do, bar 0, "0 of 6 done"; D01 first visit "Start the quick start" lands here; clicking Steps → 2 of 6 |
| D04 · Genealogy / launch: demo coming soon (recording) | 96:14475 | TryIt Mode=Recording |
| D02 · Learn track / storage blocked | 96:14918 | Toast State=Storage blocked; note "won't be saved"; dismissing the toast → D02 |
| D02 · Learn track / all available lessons done | 96:15109 | 6 of 6 available done, all bars 100, "Browse the glossary" → D08 |
| D05 · Quiz — 0 passed before (retake) | 96:15495 | Callout "You passed this quiz on 2 Dec with 4 of 4…" above q1 |

Other changes:

- Learner state follows D02: 4 of 6 available lessons done, Continue → Lesson 9. D04 Next → Lesson 7.
- Quizzes: the 8D method has 5 questions; the others (including the quick start) have 4.
- Lesson pages (D03, D04, D05) show the lessons in the left nav (Leo's Nav group State=Expanded · lessons): D03 marks lesson 4 as current, D04 and D05 mark lesson 9. The lesson rows are links. D06 marks "Get started" as current.
- D05 below 80%: "Continue anyway" (96:8460) → D02.
- D01: the hero search is hidden, the top-bar Ask the docs is an outline button on every 61:371 frame, and "Set up your plant" and Product guides show Coming soon.

| Flow (page 61:371) | Start | Link |
|---|---|---|
| Quick start tutorial (now starts at 0 of 6) | 96:14184 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-14184&starting-point-node-id=96-14184 |
| Quick start — launch (recording) | 96:13982 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-13982&starting-point-node-id=96-13982 |
| Genealogy lesson — launch (recording) | 96:14475 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-14475&starting-point-node-id=96-14475 |
| Learn track — storage blocked | 96:14918 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-14918&starting-point-node-id=96-14918 |
| Learn track — all done | 96:15109 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-15109&starting-point-node-id=96-15109 |
| Quiz — passed before | 96:15495 | https://www.figma.com/proto/XTW1yitlTpAoDUQXqKsReg/?node-id=96-15495&starting-point-node-id=96-15495 |

Read-back for 61:371: 26 frames, 522 actions, 10 flow starts. No frame is unreachable and none is a dead end. The earlier "Quick start tutorial" link (starting at 85-5154) still works, but the flow now starts at 96-14184.

### Fix round 2 — Zara
- Quiz sizes follow the .mdx files. The quick start is back to 3 questions on all four D06 frames, the 8D method has 5, and lessons 5–9 have 4.
- On D02 and its two state frames (storage blocked, all done), Module 3 is now "MES and traceability". The order and grouping were already right: 1–3 Coming soon; 4–7; 8, 9, 10 (Coming soon).
- The D04 Next card (84:5545, 84:5687, 84:5983, 84:6411, 96:14515) is back to "Serialised and lot-based production · Lesson 10 · Module 3", with a Coming soon Status pill beside "Next lesson" (97:11773…97:11793). It links to D02.
- 62:2 check after the text-style change:
  - Every diagram and playground was checked for clipped and overlapping text; screenshots were taken of 8d-steps, genealogy, suspect-range, cpk and control-chart-rules.
  - Fixed: 8d-steps "runs alongside D4–D6" (9 variants, was clipped); suspect-range Start/Stop labels (no longer overlap); cpk LSL/USL labels moved below the axis title; control-chart axis labels and the "Sample data" note (now wraps).
  - The re-check found no clipped or overlapping text left.
