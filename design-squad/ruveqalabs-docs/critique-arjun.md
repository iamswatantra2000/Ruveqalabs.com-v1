# Critique: Arjun (UX Architect), step 5

Scope: rubric B (Usability and flow) and C (Accessibility) for hi-fi D01–D14.
Pages reviewed: 61:371 (D01–D06), 80:2 (D07–D12), 61:372 (D13, D14, Light check), 61:370 (components), 62:2 (diagrams).
I did not change anything in Figma.

How I checked:
- **Prototype:** read the prototype reactions on every top-level frame (where each link goes, BACK actions, flow starting points).
- **Hit areas:** measured every click or press target. The goal was 32 px on laptop and 48 px on the floor tablet.
- **Contrast:** worked out text contrast for every text node, from the variable values the frame actually resolves to, including the opacity of the layers it sits in.
- **States:** compared the frames on the pages with the states in the `flows.md` inventory.
- **By eye:** screenshots of D02, D05 wrong answer, D09, D12, D13, D14 and the Nav item component.

## Scores

- **B1: 4.** No frame is a dead end. All 42 hi-fi frames have links out, and each one is reachable from a flow start: the D14 error pages and D13 have their own flow starts on 61:372. Learn path, Search, Glossary, Tutorial and Ask the docs all click through end to end. Gaps:
  - D12 has no BACK action and no "Back to results", so a person who came from ⌘K can't get back to their results.
  - "Next lesson" goes to D02, which is acceptable (Zara's decision).
- **B2: 2.** About half of the inventory states are missing; see the table below. D05 (6 of 9 states) and D14 (4 of 4) are the best covered. D02, D06, D08, D11 and D12 are missing error, empty or success states.
- **B3: 4.** Error messages say what happened and how to fix it, next to the problem:
  - Quiz wrong answer: icon, "Not quite", the why, and Try again.
  - Playground: names the serial it missed and offers "Show a good range".
  - Glossary no match: Clear filter.
  - 404: the search box is prefilled from the URL.
  - Offline and failed to load: Try again.

  Missing: D09 search-unavailable state, D12 "Couldn't get an answer" and rate-limit states, and "Did you mean" on D09 no-results.
- **B4: 3.** The shell, breadcrumbs, TOC scroll-spy and top bar are the same everywhere. Two problems with "where am I":
  - The left nav lists sections only. On D03, D04 and D05 the current lesson is never shown in the nav, only in the header eyebrow.
  - Nav item Current and Hover differ only by colour (see C3).

  Also, D12 is a full page with no nav item marked current.
- **B5: 4.** The main job takes few steps. Continue on D01 reaches the lesson in one click. ⌘K reaches any heading in 2 keys and ↵. Quiz is Check, then Next. Nothing extra to cut.
- **C1: 3.** Text tokens pass everywhere: no failures among ordinary text on the three pages. One real failure: genealogy-trace parts that are not on the trace path are drawn at 40 % opacity. Their lot IDs, serials and places then read at:
  - 3.65:1 in dark at 12–13 px (D04 84:5054, 84:5647, 84:5943, 84:6371);
  - 2.64:1 in Light at 17–19 px (D13 89:2, 90:783, 93:11252);
  - 2.1:1 / 1.74:1 for their "STEEL LOT" labels.

  These are data, not disabled controls. Two smaller items are disabled controls, so they are exempt:
  - disabled Check / Ask buttons at 45 % opacity (1.61:1);
  - empty A–Z letters on D08 at 40 % (2.1:1).

  I did not measure the 3:1 non-text contrast of control borders; Leo should check those.
- **C2: 3.** Most targets meet the goal:
  - Laptop: buttons 44, quiz options 48, role tabs 44, nav rows 34, search results 64.
  - Floor: nav rows, buttons and breadcrumbs are 48.

  Fails:
  - D08 clear-filter x icon is 16×16 (83:2222), below the WCAG 24 px minimum.
  - "Clear filter" text links are 20 px tall (83:2282, 83:2529).
  - The progress link on D01 first visit is 20 px tall (I81:578;79:775).
  - The TOC item is 30 px tall (67:1009).
  - On D13, keycaps in the genealogy-trace Part panel are 29×31 and are linked in the prototype (I89:118;68:683;65:952).

  Breadcrumb links are 20 px tall but spaced apart, so they are OK for WCAG and below our 32 px goal.
- **C3: 4.** Colour never carries meaning by itself in these places:
  - Quiz right and wrong: icon plus word, and "Your answer".
  - Status pills: icon plus word.
  - Diagram path: thicker border plus arrows.
  - Citations: [n] in brackets.
  - AI: sparkle plus "Iris" or "AI".
  - Search active row: border, fill and ↵ keycap.

  One gap: Nav item Current (67:878) differs from Hover only by colour (accent-subtle fill and accent text, against a raised fill). The plan in `flows.md` was bar plus weight.
- **C4: 4.** Reading text is 16/26 on laptop (1.63) and 18/28 on the floor tablet. Small text is still used on D13: 22 text nodes at 11–13 px (pills, figure caption, keycaps, eyebrow). The floor rule is +2 px, so these should be at least 14.

## Missing states (inventory in flows.md §3 compared with the frames)

| Screen | Present | Missing |
|---|---|---|
| D01 | returning 81:2, first visit 81:404 | loading skeleton, error (section list failed → plain links), signed-in top bar on a D01 frame |
| D02 | in progress 82:1147 | no progress, all done (success), progress can't be saved (storage blocked), loading |
| D03 | default, part D3, term popover, 2 roles | completed ("Completed" chip in header), loading |
| D04 | backward, forward, too tight, good range | dragging (handle focused + value bubble), TryIt recording fallback, completed |
| D05 | 6 states 84:7870–84:8965 | "Continue anyway" on below 80 % (84:8965; F1-a′, the next lesson is never locked), previously passed ("You passed on 6 Dec · Retake") |
| D06 | 2 of 6, all done | 0 of 6, Start over inline confirm, TryIt recording fallback |
| D07 | default 82:2 | part selected, role switched |
| D08 | default, filtered, no match | entry highlighted when reached by anchor (from Term), "Link copied" toast, missing-anchor note |
| D09 | results, empty, no results, loading | search unavailable or offline (+ Try again), first visit with no recent searches, result with a Planned badge, "Did you mean" |
| D10 | default 84:9171 | feedback sent (success) |
| D11 | signed in, in progress 85:8635 | empty ("Start the Learn track"), visitor (saved in this browser + Sign in), path complete (badge earned), loading or error |
| D12 | streaming, answer, not covered | error (Try again · Back to results), rate limited (Sign in for more) |
| D13 | full scroll, TOC open, drawer open, forward | Term toggletip open, suspect-range playground (48 px handles, dragging), quiz with 48 px option rows (89:2 only has "Take the quiz") |
| D14 | 404, offline, failed, skeleton | — (complete) |

## Fixes (owner · node · fix)

**Zara: D01–D06, prototype, diagrams on 62:2**
1. **genealogy-trace parts below contrast** (68:841, variants 68:679 / 68:760). Parts not on the trace path use 40 % group opacity. Drop the group opacity. Use fg/muted for text and border/subtle for the outline on those parts, so text is at least 4.5:1. Every D04 and D13 instance updates with it. **C1, high.**
2. **Learn-path states.** Add the missing states listed above for D01, D02, D03, D04 and D06. Priority: D02 storage blocked (use Toast 68:305 State=Storage blocked), D02 all done, D06 0 of 6, D06 Start over confirm, and D04 TryIt recording (73:1116 Mode=Recording). **B2.**
3. **D05 states.** Put "Continue anyway" on 84:8965 once Leo has added it to the Quiz card (Leo fix 9). Add a previously-passed frame. **B2, B1.**
4. **D01 first-visit link too small** (I81:578;79:775). Give it a hit area of at least 32 px. **C2.**
5. **Prototype, D12 back path.** Wire "Back to results" and Esc → BACK on 88:8764 / 88:8961 / 88:9120. These frames have 0 BACK actions today. **B1.**
6. **Lesson-level nav.** Once Leo's Nav group supports lesson children, show lessons under "Learn quality and MES" on D03–D05, with the current lesson marked and ✓ / ◐ / ○ status. **B4.**

**Leo: D07–D14, components on 61:370**
7. **Nav item Current needs a non-colour cue** (67:878, Default and Floor 92:6108–92:6117). Add a 3 px left bar or Semi Bold label to Current so it isn't told from Hover by colour alone. **C3, B4.**
8. **Nav group has no lesson children** (67:903). Add an expanded lesson child row (indent, status glyph + word in the accessible name), for Zara's fix 6. **B4.**
9. **Quiz card below 80 % needs "Continue anyway"** (71:1368, End · below 80 %). Add a secondary "Continue anyway" link. Add a helper "Choose an answer first" next to the disabled Check (F1-b). **B1, B3.**
10. **TOC item too short** (67:1009). Raise rows from 30 to 32 px. **C2.**
11. **D08 clear-filter targets too small.** Give the x icon 83:2222 at least a 32×32 hit area. Make "Clear filter" 83:2282 / 83:2529 32 px tall. **C2.**
12. **D08 states.** Add: entry highlighted when reached by anchor, "Link copied" toast, missing-anchor note. **B2.**
13. **D09 states.** Add: search unavailable (+ Try again), first visit with no recent searches, Planned-badge result row, and "Did you mean suspect?" on 84:1524. **B2, B3.**
14. **D10 state.** Add the feedback-sent state for 84:9171. **B2.**
15. **D11 states.** Add empty, visitor, path complete, and loading/error. **B2.**
16. **D12 states.** Add an error state ("Couldn't get an answer" + Try again + Back to results) and a rate-limited state. Add "Back to results" to the D12 header. **B2, B3.**
17. **D13 Part panel keycaps too small.** The genealogy-trace instance in 89:2 / 90:783 / 93:11252 still contains the Default Part panel's 29×31 keycaps (I89:118;68:683;65:952). Hide them or swap them to Floor (48 px). **C2.**
18. **D13 is missing interactive content.** Add the suspect-range playground at Floor density (48 px handles, dragging state), quiz option rows at 48 px, and a Term toggletip-open frame. **B2.**
19. **D13 small text.** Raise the 22 text nodes at 11–13 px (pills, figure caption, eyebrow) to at least 14. **C4.**
20. **D07 states.** Add part-selected and role-switched frames for 82:2. **B2.**
21. **Control-border contrast.** Check that the borders of controls (quiz option default, search field, Secondary button) reach 3:1 in both modes. **C1.**

## Summary
1. B: flows click through with no dead ends (B1 4); errors are clear and close to where they happen (B3 4); the main job takes few steps (B5 4).
2. B2 is 2: about half of the inventory states are missing, worst on D02, D06, D08, D11, D12 and D13. D14 is complete.
3. B4 is 3: the nav shows no lesson-level "you are here", and D12 has no Back to results.
4. C1 is 3: off-path genealogy-trace parts drawn at 40 % opacity fail contrast (3.65:1 dark, 2.64:1 floor). All ordinary text tokens pass.
5. C2 is 3: D08 clear-filter icon 16×16, 20 px text links, D13 keycaps 29×31. C3 is 4 (Nav Current is told apart by colour only); C4 is 4 (11–13 px text on the floor tablet).
