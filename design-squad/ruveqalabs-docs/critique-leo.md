# Crit — D. Visual system (Leo), step 5

Sampled by screenshot: 61:371 D01 81:2; 80:2 D07 82:2, D12 88:8764; 61:372 D13 89:2, 90:906, Light copy 91:1310; 61:370 §01 Shell 67:856, §03 69:1404; 62:2 genealogy-trace 68:841.
Script check (read-only, one page per call): solid fills/strokes without a variable, text with no or non-Signal/Docs style, font sizes per frame, auto-layout spacing off the 4/8 grid and spacing bound to space/*.

## Scores (before → after my fixes)

| # | Criterion | Before | After | Notes |
|---|---|---|---|---|
| D1 | Fills, strokes, radius, spacing bound | 4 | 4 | 61:370 components: 0 unbound paints, 0 unstyled text. Screens: only 2 unbound vectors per frame, both inside the Signal logo. Spacing bound to space/* went from about 70% to 85% on 80:2. What is still off-grid sits in Zara's components on 62:2 (Chip 6/10, Part panel keycaps and footer 6). |
| D2 | Type ramp only, ≤5 sizes per screen | 3 | 3 | Every style is from the ramp except 5 Part panel Body texts (65:946, no style) and the genealogy diagram labels (68:696…, no style), both Zara's. Mixed-style paragraphs are Docs/Body with Semi Bold runs, which is fine. Screens still use 8–10 sizes: content uses 13/14/16/18/20/24/32 and the Signal chrome adds 11/11.5/12. D13 has fractional sizes because the scaled diagram is kept on purpose (see below). |
| D3 | 4/8 grid, steady rhythm | 3 | 4 | I snapped 6→8, 10→12, 14→16, 3→4 on my own nodes and bound them to space/*: 155 values on 61:370, 512 on 80:2, 85 on 61:372. Floor nav rows are a fixed 48. Left as exceptions: 1–2 px pill and keycap padding. |
| D4 | Hierarchy, squint test | 4 | 4 | Title, then the one primary, then content on every screen I own. D12 puts Iris's identity above the H1 and keeps the Ask button as the one primary. |
| D5 | Mode switch works | 3 | 4 | Before: the Top bar logo disappeared in Light. Now the logo text is bound to fg/primary and the dot to accent/bg in Top bar 67:1803 and the D13 tablet logo. Light copy 91:1310 and D13 read correctly. |
| D6 | Distinctive, matches "Field Manual" | 4 | 4 | Funnel Display headings, mono IDs, dot-grid diagrams, hairlines and no shadows, AI only in violet. Risk: the card grids on D01 and D11 lean generic. |

## Fixes I made (owned)
- 67:1803 Top bar (both variants): logo text bound to fg/primary, dot to accent/bg.
- 61:370 Nav item, Nav group, Breadcrumbs, Page header, Progress bar sets: re-laid out vertically to hug, because the Floor Breadcrumbs were clipped by the set bounds (92:6126, 92:6134).
- 61:370 all components: spacing snapped to the 4/8 grid and bound to space/*. Floor nav items 92:6108–92:6117 are a fixed 48 px.
- 88:8764 / 88:8961 / 88:9120 D12: source card titles had no style; now Docs/H4.
- 89:2, 90:783, 90:906, 93:11252 D13: the diagram sits in a bg/sunken "Stage" (radius/input). The tablet logo is bound the same way as the Top bar.
- 80:2 and 61:372 screens: own spacing snapped and bound.

## Fixes for others (not mine; node + what)
- Zara 65:943 Part panel Default: Body has no text style. Use Docs/Small with Semi Bold runs. Keycap and Footer padding 6 → 8.
- Zara 68:841 genealogy-trace (and the other diagrams): label texts (68:696, 68:697, 68:698, 68:714 …) have no style. Use Mono/Small or UI/Label. Chip itemSpacing 6 → 8, paddingRight 10 → 12 (ncr-lifecycle chips).
- Zara 68:841: add a Density=Floor variant (about 1.4× type in whole px). D13 currently scales the instance by 1.43, which gives fractional sizes (15.2, 16.6, 19.4 …). I kept the scale on purpose so floor users can read it.
- 93:11252 (a second D13 copy on 61:372): did it come from prototype wiring? It got the same visual fixes. Confirm which D13 frame is canonical.
- D2 ≤5 sizes: needs a ramp decision, not per-screen fixes. Proposal: merge Signal UI/Caption 12 and Mono/Small 11.5 into Docs/Caption 13 and Docs/Code 13 inside Docs chrome, and drop Lead 18 on reference pages. That leaves 13/14/16/24/32 for content plus 20 for H3.
- D07 82:2 table rows stay detached (Table row columns are fixed). Follow-up: a Columns variant on 69:1611.

## Re-score
D1 4 · D2 3 · D3 4 · D4 4 · D5 4 · D6 4. D2 stays below 4 until Zara's diagram and Part panel text get styles and the ramp decision above is made.

## Fix round 1 — re-score (after director decisions)

| # | Before | After | Why |
|---|---|---|---|
| D1 | 4 | 4 | Still 0 raw colours in components. On screens, only the 2 Signal logo shapes per frame use a raw colour. New components (Nav lesson, Search Unavailable, Toast Link copied) are fully tokenised. |
| D2 | 3 | 4 | Approved ramp applied: inside Docs chrome, UI/Caption 12 → Docs/Caption 13 and Mono/Small 11.5 → Docs/Code (now 13/20); 83 nodes on 61:370, 13 on 80:2, 4 on 61:372. Reference pages (D08) dropped Lead. 11.5 is gone everywhere. D12 uses 5 sizes plus the 11 px nav labels. The only 12 px left on D07/D09 comes from Zara's diagrams. New Docs/Small Strong and Docs/Floor/Strong replace ad-hoc Semi Bold. |
| D3 | 4 | 4 | New parts are on the grid: Nav lesson indent 32, rows 32 / 48, hit areas 32. |
| D4 | 4 | 4 | One primary per view. D14 offline is now Try again + Docs home only. D12 error uses a Secondary "Try again" so Ask stays the primary. |
| D5 | 4 | 4 | Light D13 drawer, with the lesson tree, reads correctly. |
| D6 | 4 | 4 | The AI chip in place of a persona keeps the violet AI language without inventing a name. |

Done this round: Iris → "Ask the docs" + AI chip (D12 ×4 frames, 0 "Iris" left on 80:2). "PR" removed: the Top bar shows "You", and the D12 bubble reads "You asked". D11 aligned to D02: 4 of 6 lessons done · 4 coming soon; quizzes 5/5, 4/4, 4/4, 4/4; Continue = Lesson 9; quick start 2 of 6; no 01/02 numbering; 0 badges. D10: NCRs and 8Ds card is Coming soon with no counts, Lesson 7 quiz has 4 questions, the made-up Lesson 11 card is removed. D13: 4 questions, keycaps hidden in the scaled diagram, no visible text under 14 px on 89:2, 90:906 drawer shows the lesson tree.
Still open (Arjun): 12 anchor-highlight and missing-anchor states; 13 first-visit search with no recent searches, Planned-badge row, "Did you mean"; 14 D10 feedback sent; 15 D11 path complete and loading/error; 16 D12 rate-limited; 18 D13 playground, quiz and toggletip at Floor density; 20 D07 part and role frames; 21 control-border 3:1 check; generic "Frame" layer names.
