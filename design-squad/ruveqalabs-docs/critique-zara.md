# Critique: Zara (section E, Craft and prototype)

## Sample checked

- **Screenshots:** D01 81:2, D12 88:8764, D13 Forward 93:11252 and D14 404 91:681.
- **Automated pass:** every frame on 61:371, 80:2 and 61:372, checking:
  - auto-layout
  - detached components
  - generic layer names
  - the counts that appear in copy
  - reachability
- **30% longer text:** run on copies of D01, D06 and D05 q1 (the copies were then deleted).

## Scores (first pass → after fixes)

- **E1: 3 → 4.** No multi-child frame without auto-layout and no fixed-size text on any page.
  - The 30% test clipped one D01 job card: the cards were fixed at 138 px with clipping.
  - Fixed: they now hug their content with a 138 px minimum and no clipping. The re-test found 0 clipped text.
  - Text inside instances was not stress-tested.
- **E2: 5.** No frame carries a component's name (that would suggest a detached copy); everything comes from the library as instances.
- **E3: 3 → 4.** Numbers didn't match across screens.
  - Mine, fixed:
    - D03 said "Lesson 4 of 9" while D04 says "9 of 10".
    - D01 and D02 said "4 of 6 (written) lessons done" while D11 says "4 of 9".
  - Left for others, listed below:
    - the genealogy quiz has 3 questions on D13 but 4 on D05;
    - D11 says the quick start is 6 of 6 while D06 and D09 say 2 of 6.
- **E4: 5.** All 41 screen frames on the three pages are reachable from a flow start, apart from the "Light check" review frame.
  - Flow starts: Learn path, first visit, Quiz, Quick start tutorial, Suspect range playground, Search, Ask the docs, Glossary, Floor tablet lesson, and Error pages (404, offline, failed).
  - Every pushed screen has a way back: breadcrumbs, the pager, an esc/close control, or the Escape key.
- **E5: 4.** One rule throughout:
  - Smart Animate ease-out for changes within a screen (120 ms for a small toggle, 180 ms for a panel or switch, 240 ms for a diagram).
  - Dissolve 120 ms for moving to another screen.
  - The BACK action for back.
  - Timed steps: search loading 0.6 s, Ask streaming 1.2 s, skeleton 1.2 s.
  - The weak spot: links between pages cut instantly with no transition, because Figma only animates between frames on the same page.
- **E6: 3 → 4.** Every screen is named by its id (D01–D14 plus a state suffix), and the pages are organised by area.
  - There were 353, 260 and 74 layers called "Frame" on 61:371, 80:2 and 61:372.
  - I renamed every one I own (15 on 61:371, 96 on 62:2) to "Row/Stack/Group · first words".
  - The ones left are inside Leo's component instances and on his pages.

## Fixes

| Node | What | Owner | Status |
|---|---|---|---|
| 81:253, 81:260, 81:267, 81:275, 81:547, 81:554, 81:561, 81:569 | Job cards: hug height, 138 px minimum, stop clipping | Zara | done |
| 83:995, 83:2567, 83:3045, 88:9310, 88:9641 (Page header text) | "Lesson 4 of 9" → "Lesson 4 of 10" | Zara | done |
| 81:245, 82:1283, I81:284;79:792 | "4 of 6 (written) lessons done" → "4 of 9 lessons done" | Zara | done |
| 61:371 and 62:2 generic "Frame" layers | Renamed by role and content | Zara | done |
| 89:258, 90:944, 90:821, 93:11252 (quiz button) | "Take the quiz · 3 questions" → "4 questions", to match D05 | Leo | open (I left 93:11252 matching 89:2 so the two stay identical) |
| 85:8854 / 85:8855 (D11 quick start row) | "6 of 6 steps · Done" → "2 of 6 steps · In progress", to match D06 and D09 | Leo/Tara | open |
| I81:284 (D01 card meta "2 guides · 6 lessons") | D11 lists lessons 04–10 (7). Confirm the count with Tara | Tara | open |
| Components on 61:370 (Top bar, Left nav, Section card, Lesson card, …) | Rename internal "Frame" layers; about 338 show up through instances on 61:371 | Leo | open |
| 80:2 and 61:372 screen frames | Rename generic "Frame" layers (about 260 and 74) | Leo | open |
| 91:1310 "Light check · D07" | Move to a review page or prefix "_check" so it isn't read as a screen | Leo | open |
| D12 top bar (88:8765) | "Open app" is a white filled button next to the "Ask" primary; check that the view has one primary (A3/D4) | Leo | flag |

Re-score after my fixes: E1 4 · E2 5 · E3 4 · E4 5 · E5 4 · E6 4. The open items are other people's.

## Fix round 1 (Director decisions + Maya and Arjun fixes 1–6) — re-score

What changed is in screens.md under "Fix round 1 — Zara". This round covers Arjun fixes 1, 2, 3, 4 and 6; fix 5 (D12 back path) was skipped because D12 is Leo's page.

- **E1: 4.** New frames are clones of auto-layout screens. The 32 px hotspot on D01 first visit is the only absolute layer.
  - The progress bar fill in Leo's component (61:370) is a fixed number of pixels, so a stretched bar doesn't fill. On the all-done frame I worked around it by setting the fill to FILL.
  - Fix for Leo: make Progress bar fills a percentage of the width.
- **E2: 5.** Toast, Callout, TryIt Recording, Nav lesson and Quiz End · below 80% are all instances.
- **E3: 5 on my screens.**
  - Every number on D01–D06 agrees with D02: 4 of 6 available, Continue → lesson 9, quick start 2 of 6, 8D quiz 5 questions, others 4.
  - There are no authoring words ("written", "Not written yet") and no "Iris" name on my screens.
  - Still open for Leo: D10 "Lesson 11", D11 numbers, and the D13 quiz size.
- **E4: 5.** 61:371 has 26 frames, 522 actions and 10 flow starts. No frame is unreachable and none is a dead end. The new states are wired:
  - 0 of 6 → 2 of 6.
  - Continue anyway → D02.
  - Storage toast → D02.
  - All done → D08.
  - Nav lesson rows → their lessons.
- **E5: 4.** No change. Links between pages still cut with no transition (a Figma limit).
- **E6: 4.** New frames are named by screen id and state. The remaining generic layers are inside Leo's components.

Re-score: E1 4 · E2 5 · E3 5 · E4 5 · E5 4 · E6 4.

Contrast and type (C1, D2 items for my components):
- Genealogy off-path parts are full opacity, with fg/muted text and border/default lines.
- Part panel: Body Docs/Small 14, Title Docs/H4, Counter Docs/Caption, keycaps Docs/Code.
- 62:2 diagram text: 439 → Docs/Caption, 234 → Docs/Code, 80 → Docs/Small.
- Note: Docs/Code is 13 px in the keycaps but was listed as 14 in the style list. Leo should confirm the size.
