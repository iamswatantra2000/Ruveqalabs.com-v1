# Motion spec — ruveqalabs.com landing

Owner: Zara · Date: 2026-12-05 · Status: draft for ③ BUILD and the GSAP build
Brand test for every row: **calm, exact, not magic.** Motion shows where evidence came
from and where it goes. If a motion does not explain something, it is cut.

## 0. Tokens and global rules

| Name | Value | GSAP | Use |
|---|---|---|---|
| fast | 120 ms | `0.12` | hover, press, focus ring, reduced-motion fade |
| base | 180 ms | `0.18` | chips, tooltips, nav state, panel swap |
| slow | 240 ms | `0.24` | section text entrance, cards, mobile menu |
| trace | 200–400 ms | `0.2`–`0.4` | any line drawing left→right (chart, trace, loop) |
| stream | 30 ms / word, block ≤ 1.2 s | `stagger: 0.03` | AI draft text only |
| display | 400 ms | `0.4` | **proposed exception**: hero words and hero product card only (see open question Q1) |
| ease `signal-out` | cubic-bezier(0.2, 0, 0, 1) | `CustomEase.create("signal-out", "0.2,0,0,1")` | everything entering or responding |
| ease `signal-in` | cubic-bezier(0.4, 0, 1, 1) | `CustomEase.create("signal-in", "0.4,0,1,1")` | anything leaving (menu close, toast out) |
| ease `none` | linear | `"none"` | scroll-scrubbed timelines only (scroll is the clock) |

Rules
1. **Readable without motion.** Content is in the DOM and visible with JS off; the GSAP
   layer sets the "from" state only after it runs (`gsap.matchMedia`, as in `site-motion.tsx`).
2. **Transform and opacity only** (plus `filter: blur` on hero words, `stroke-dashoffset`
   via DrawSVG). Never animate width/height/top on scroll.
3. **Fire once.** Scroll entrances use `ScrollTrigger` with `once: true`, start `"top 85%"`.
   No replay on scroll-up. The only reversible motion is the §6 scrub.
4. **Rise distance**: text 8 px, cards 12 px, hero card 24 px. Never more.
5. **Stagger**: list items 40 ms, cards 60 ms, max 6 items staggered (the rest arrive with the 6th).
6. **Novelty budget**: three high-novelty moments only: hero (trace + stream), §6 pinned
   walkthrough, §7 loop draw. Never adjacent; sections between use the plain entrance.
7. **One pin per page**: §6 only. No other section pins.
8. **Hover is decoration**: information is visible at rest; no hover on touch (`(hover: hover)`).
9. **No count-up, no magnetic buttons, no confetti, no parallax on text.**
10. **Logo**: the intro (logo-intro.tsx) is the only logo motion; nav logo never animates.
11. **Red appears only on real out-of-spec points**, and only as the trace reaches them.

**Plain entrance** (referred to below as `ENTER`): opacity 0→1, y 8→0, `slow` 240 ms,
`signal-out`, stagger 40 ms, trigger top 85%, once.
**Title entrance** (`TITLE`): SplitText `type: "lines", mask: "lines"`; each line y 100%→0
inside its mask, `slow` 240 ms, `signal-out`, stagger 60 ms.

**Reduced motion (global)**: inside `(prefers-reduced-motion: reduce)` every entrance becomes
opacity 0→1 in `fast` 120 ms, no transform, no blur; all lines/charts are drawn in their
final state; AI text is shown whole; ambient loops (rings, washes, marks) are paused at a
still frame; no pin and no scrub (§6 becomes stacked steps); tilt and cursor highlight off;
direct feedback (hover colour, focus ring, button press colour) stays.

**Page evidence line** (Leo's direction A, decisions.md): one 1.5 px `accent-bg` path leaves the
hero card's right edge and runs through every section to the root-cause sphere at the final
CTA. It is split into one SVG segment per section; each segment draws left→right/top→down with
`ScrollTrigger` `scrub: 0.3` from section top 75% to section bottom 60% (ease `none`, scroll is
the clock). It never moves sideways, never glows, never loops. The §5 lane line, §7 loop and
§12 final stroke are the line's own segments, not separate lines. `rq:joined` re-traces the
visible segment once (trace 400 · signal-out), as flows.md row 11 asks. Mobile 390: each segment
draws once on enter (trace 400) instead of scrubbing. Reduced: drawn in full, no scrub.

**Figma Smart Animate setup**: custom bezier 0.2, 0, 0, 1; durations as above. Figma can show
state-to-state motion; it cannot show scroll scrub, pinning, blur-per-word, DrawSVG,
cursor-follow light, 3D tilt or prefers-reduced-motion. Those are marked **code-only**.

---

## 1. Nav

| Motion | Trigger | Property: from → to | Duration · ease | Stagger |
|---|---|---|---|---|
| Entrance | intro hand-off (`data-intro` play→done) or load | opacity 0→1, y −8→0 | slow 240 · signal-out | — |
| Scrolled state | `ScrollTrigger` hero bottom passes nav (≈ 72 px scrolled) | bg transparent → `bg-raised` at 90% + backdrop blur 12; bottom hairline `border-subtle` opacity 0→1; height 72→60 | base 180 · signal-out (reverse uses signal-in) | — |
| Link hover | pointer enter | text `fg-muted`→`fg-primary`; underline scaleX 0→1 from left, 1 px | fast 120 · signal-out | — |
| Active section | section in view (ScrollTrigger per section) | 2 px indicator slides x to active link | base 180 · signal-out | — |
| CTA hover/press | see §13 Button | | | |
| Mobile menu open | tap menu button | sheet y −8→0 + opacity 0→1; links ENTER | slow 240 · signal-out; links stagger 40 | 40 |
| Mobile menu close | tap close / link / Esc | opacity 1→0, y 0→−8 | base 180 · signal-in | — |
| Menu icon | open/close | two bars → X (rotate ±45°, gap closes) | base 180 · signal-out | — |

Figma: scrolled state as a variant (Smart Animate on "While scrolling"/scroll-to frames), menu
open/close as overlay with Smart Animate, icon variant swap. Code-only: backdrop blur,
active-section indicator tied to scroll.
Reduced: scrolled state swaps with fast fade; menu fades 120 ms; icon swaps instantly.

## 2. Hero (high-novelty #1)

Starts when the logo intro hands over. Whole sequence completes ≤ 1.6 s after hand-off
(stream included), ≤ 0.8 s before the email field is usable.

| t (ms) | Element | Property: from → to | Duration · ease | Stagger |
|---|---|---|---|---|
| 0 | Backdrop grid + washes | opacity 0→1 | 600 · power2.out (ambient, already live) | — |
| 0 | Eyebrow pill | opacity 0→1, y 8→0 | slow 240 · signal-out | — |
| 80 | Headline (SplitText words) | opacity 0→1, y 12→0, blur 6→0 px | display 400 · signal-out | 40 / word |
| 320 | Lede | opacity 0→1, y 8→0 | slow 240 · signal-out | — |
| 400 | Email field + button | opacity 0→1, y 8→0 | slow 240 · signal-out | 60 |
| 480 | Product card | opacity 0→1, y 24→0, rotationX 6→0 (perspective 900) | display 400 · signal-out | — |
| 760 | Chart: limit line (195 kN USL, dashed) | DrawSVG 0→100% left→right | trace 200 · signal-out | — |
| 800 | Chart: press-force line | DrawSVG 0→100% left→right | trace 400 · signal-out | — |
| 800–1200 | Out-of-spec points (`danger-solid`) | opacity 0→1, scale 0.6→1, each when the trace x passes it | fast 120 · signal-out | by x position |
| 1000 | KPI tiles (Bitcount: 1,246 · 529 · 14) | opacity 0→1, y 4→0 (numbers appear whole; **no count-up**) | base 180 · signal-out | 60 |
| 1100 | AI draft text | words opacity 0→1 | stream 30 ms/word, cap 1.2 s total | 30 |
| as cited word lands | Citation chips (`NCR-MNS-2026-014`, `die T-42`) | opacity 0→1, x −4→0 | base 180 · signal-out | — |

| Interaction | Trigger | Property | Duration · ease |
|---|---|---|---|
| Card tilt | pointermove over card (mouse only, `(hover: hover)`) | rotationY/X ±4° max (live is 5°; reduce to 4) | quickTo 0.6 s · power3.out (smoothing, not an animation) |
| Card highlight | same | radial highlight at `--cx/--cy`, `accent-subtle` at 6% | follows pointer |
| Card leave | pointerleave | rotation → 0, highlight opacity → 0 | slow 240 · signal-out |
| Chart point hover | pointer over red point | tooltip (part ID, kN, time) opacity 0→1, y 4→0 | base 180 · signal-out |
| Citation chip hover | pointer/focus | chip bg → `ai-bg`; matching point on chart gets a 2 px ring | fast 120 · signal-out |
| Background parallax | pointermove | backdrop x/y ±25/±18 px | quickTo 1.6 s (keep live) |

Figma: two frames "Hero / before" (elements at from-state, chart masked to 0 width) and
"Hero / settled" linked After delay 1 ms, Smart Animate, 400 ms. The trace is faked with a
clip frame whose width animates 0→full (left→right). AI stream as 3 variants (30%, 70%, 100%)
chained After delay 300 ms. Card hover as a variant with highlight and border change (no tilt).
Code-only: word blur, perspective tilt, cursor-follow highlight, per-point timing, parallax.
Reduced: everything visible in final state, fade 120 ms; chart drawn; draft whole; no tilt,
no parallax, rings/washes paused.

## 3. Proof strip (plant facts)

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Entrance | top 90% | ENTER per fact | slow 240 · signal-out | 60 |
| Divider hairlines | same | scaleX 0→1 from left | trace 200 · signal-out | 60 |
| Hover | — | none (facts, not links) | — | — |

No marquee/ticker: facts must be readable at rest. Figma: none needed (static).
Reduced: fade 120 ms.

## 4. Problem: "A day in the life" (calm, not pinned)

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title | top 85% | TITLE | slow 240 | 60 / line |
| Timeline spine (8:30 am → six weeks later) | scroll-linked, scrub 0.3, no pin, from section top 70% to bottom 60% | DrawSVG 0→100% vertical (desktop: left→right) | scroll is the clock · ease none | — |
| Timeline entries | each entry top 80% | ENTER; time stamp in IBM Plex Mono first, then text | slow 240 · signal-out | 40 (stamp→text) |
| "Two worlds" columns (MES / quality documents) | top 80% | each column ENTER from its own side, x ∓12→0 | slow 240 · signal-out | 60 |
| The gap between them | after columns | dashed connector draws 0→50% and **stops** (they never connect) | trace 300 · signal-out | — |

Figma: entries as a scroll section; the "stopped" connector as a static frame. Code-only:
scrubbed spine. Reduced: spine and connector shown complete (connector at its 50% stop), fades.

## 5. The defect's journey: today vs with Ruveqalabs (scroll-linked, not pinned)

Two lanes, same steps. Today's lane is muted (`fg-muted`, `border-subtle`); the Ruveqalabs
lane carries the one evidence line in `accent-bg`.

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title + lane labels | top 85% | TITLE, labels ENTER | slow 240 | 60 |
| Step rows | each row top 80% | ENTER (both lanes together, so they read as a comparison) | slow 240 · signal-out | 40 (today → ours) |
| Evidence line (ours) | scroll-linked, scrub 0.3, section top 60% → bottom 70% | DrawSVG 0→100%, linking the step nodes | ease none | — |
| Step node | when the line reaches it | node fill `bg-surface`→`accent-bg`, 1→1 (no scale) | fast 120 · signal-out | — |
| Elapsed time chip (today: "Day 3", "Week 2", "Week 6"; ours: "21 min", "2 h", "Day 2") | with the row | opacity 0→1 | base 180 · signal-out | — |
| Row hover | pointer | row bg → `bg-sunken`, both lanes' cells together | fast 120 · signal-out | — |
| Today ↔ With toggle (Arjun's L04 control; segmented, keyboard) | click / arrow keys | the unselected lane dims to 40% opacity, the selected lane's cells go to `fg-primary`; indicator x slides | base 180 · signal-out | — |

Mobile 390: lanes stack (Today block, then Ruveqalabs block); line draws per block on enter
(trace 400), not scrubbed. Figma: rows as scroll content; a "line reached" variant of a node.
Code-only: scrubbed line. Reduced: line drawn, nodes filled, fades only.

## 6. Flagship: 8D Copilot walkthrough (high-novelty #2, the only pin)

Desktop: section pins for 7 steps × 60vh of scroll (`pin: true`, `scrub: 0.4`,
`snap: { snapTo: "labels", duration: 0.24, ease: "signal-out" }`). Left: step list with a
progress rail. Right: one product panel whose contents change per step.

| Step | Panel motion (enter of that step) | Duration · ease |
|---|---|---|
| any | rail fill scaleY to step/7; active step text `fg-muted`→`fg-primary`; previous panel content opacity 1→0 y 0→−8 (signal-in, base 180), new content opacity 0→1 y 8→0 | base 180 · signal-out |
| 1 Genealogy trace | part → lot → press ST20 → die T-42 path draws left→right, nodes ENTER as reached | trace 400 · signal-out; nodes stagger 60 |
| 2 Containment range | time axis; band 20 Nov 21:55 → end grows scaleX from left; count "1,246 suspect" fades in whole | trace 300; base 180 |
| 3 Good vs bad | two distributions; the bad one's points above 195 kN USL turn red as the limit line draws | trace 300; points fast 120, stagger by x |
| 4 Change scan | list of changes (die change, shift, material lot); the matching one gets `accent-bg` left border and others dim to 60% | base 180 · signal-out; stagger 40 |
| 5 Similar cases | 3 past 8D cards ENTER; similarity score text appears whole | slow 240; stagger 60 |
| 6 Draft with citations | AI draft streams; chips appear as cited | stream 30 ms/word ≤ 1.2 s; chips base 180 |
| 7 Engineer approves | "Approve" button press (see §13) → status chip "Approved by QE · 14:02" fades in; draft border `ai-border`→`border-default` (AI → human-owned) | fast 120 press; base 180 chip |

Notes: animate the pinned element's children, never the pinned element. `ScrollTrigger.refresh()`
after `document.fonts.ready`. Step list items are buttons: click/keyboard jumps to that step
(`scrollTo` the label, slow 240).
Mobile 390 and reduced motion: **no pin**. Steps stack; each step = heading + its panel in
final state, ENTER on view (mobile) or fade 120 (reduced).
Figma: 7 frames "S06 / step 1…7", Smart Animate 180 ms between them, triggered by clicking a
step in the list and "Next" on the panel; After delay 1200 ms auto-advance for the demo flow.
Code-only: scrub, pin, snap, per-point colour change.

## 7. The closed loop (high-novelty #3)

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title | top 85% | TITLE | slow 240 | 60 |
| Loop path (prevent → react → learn → prevent better) | top 70%, once | DrawSVG 0→100% clockwise from 9 o'clock | trace 400 · signal-out | — |
| Phase labels | as the path passes each | ENTER | base 180 · signal-out | by position |
| 7 module nodes | after loop drawn | opacity 0→1, scale 0.9→1 | base 180 · signal-out | 60 |
| Node hover/focus | pointer/focus | node ring `border-strong`; its arc segment brightens to `accent-bg`; side card shows module name + one line, opacity 0→1 y 4→0 | fast 120 ring; base 180 card | — |
| Ambient | — | **none**. The loop does not rotate (rotation is reserved for the hero rings). | — | — |

Figma: node hover as interactive component variants; module side card as Smart Animate
overlay. Code-only: DrawSVG and label timing. Reduced: loop drawn, nodes shown, card fades 120.

## 8. Principles / trust

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title | top 85% | TITLE | slow 240 | 60 |
| Cards (7) | top 85% | ENTER (y 12) | slow 240 · signal-out | 60, max 6 |
| Card hover | pointer `(hover: hover)` | cursor-follow highlight (`accent-subtle` 6%), border `border-subtle`→`border-strong`, y 0→−2 | fast 120 · signal-out | — |
| "Math by code, words by AI" card | hover | the word "AI" stays `ai-fg`; nothing else changes colour | — | — |

Figma: hover variants (highlight fixed at centre). Code-only: cursor-follow. Reduced: no
highlight, border change only (fast).

## 9. Start where the plant is (Excel → MES → ERP)

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title | top 85% | TITLE | slow 240 | 60 |
| Three stages | top 80% | ENTER | slow 240 · signal-out | 60 |
| Connector between stages | after stages | DrawSVG left→right, Day 1 → Month 2 → later | trace 300 · signal-out | 120 between segments |
| Stage hover | pointer | border to `border-strong`; file/connector icon no motion | fast 120 | — |

Reduced: connector drawn, fades.

## 10. Value per role

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Title | top 85% | TITLE | slow 240 | 60 |
| Role tabs/cards (6) | top 85% | ENTER | slow 240 · signal-out | 40 |
| Tab switch (desktop) | click/arrow keys | indicator x slides; quote panel crossfade opacity 1→0 (signal-in, base) then 0→1 y 8→0 | base 180 · signal-out | — |
| Quote | on tab show | words appear whole (not streamed; streaming is for AI only) | — | — |
| Card hover (mobile has none) | pointer | same as §8 | fast 120 | — |

Figma: tabs as interactive component, Smart Animate 180 ms. Reduced: instant swap with fade 120.

## 11. FAQ

| Motion | Trigger | Property | Duration · ease |
|---|---|---|---|
| Entrance | top 85% | TITLE + rows ENTER, stagger 40 | slow 240 |
| Open | click/Enter/Space | height auto (GSAP `height: "auto"` on the panel wrapper, the one allowed layout tween; short and user-initiated) + content opacity 0→1; chevron rotate 0→180° | base 180 · signal-out |
| Close | same | height → 0, opacity → 0; chevron back | base 180 · signal-in |
| Row hover | pointer | question text → `fg-primary`, row bg `bg-sunken` | fast 120 |

Figma: accordion item as interactive component (closed/open), Smart Animate 180 ms.
Reduced: open/close instant with 120 ms content fade.

## 12. Final CTA + footer

| Motion | Trigger | Property | Duration · ease | Stagger |
|---|---|---|---|---|
| Headline | top 85% | TITLE | slow 240 | 60 |
| Evidence line, last segment | scrubbed with the page line (§0) | draws left→right and ends in the root-cause sphere beside the form; the sphere fades in (opacity 0→1, scale 0.9→1) when the line arrives. Sphere is a graphic, not the logo, and does not orbit here | line: scrub; sphere slow 240 · signal-out | — |
| Form | after line | ENTER | slow 240 | — |
| Footer | top 95% | opacity 0→1 | slow 240 | — |
| Footer link hover | pointer | `fg-muted`→`fg-primary` | fast 120 | — |

Reduced: line drawn, fades.

## 13. Shared micro-interactions

### Button (primary "Join the waitlist")
| State | Property | Duration · ease |
|---|---|---|
| hover | bg `accent-bg`→`accent-hover` | fast 120 · signal-out |
| press | scale 1→0.98, bg `accent-hover` | fast 120 · signal-out; release 120 |
| focus-visible | 2 px `focus-ring` outline, offset 2 (no motion, appears instantly) | — |
| disabled/sending | label crossfade to "Joining…" + 12 px spinner (rotate linear 800 ms loop) | base 180 |

### Waitlist form: 9 states (aligned to Arjun's Flow A in flows.md; one component, hero + final CTA)
| State | Entry trigger | Motion | Duration · ease |
|---|---|---|---|
| default | — | — | — |
| focus | field focus | border `border-control`→`accent-bg`, `focus-ring` in | fast 120 · signal-out |
| invalid | blur after change / submit | error row opacity 0→1, y −4→0 (height opens with it); border `danger-border`, text `danger-fg`; **no shake** | base 180 · signal-out |
| role | valid submit | email collapses to a one-line chip (opacity + y −4); 6 role chips ENTER | slow 240 · signal-out; chips stagger 30 |
| sending | tap a chip | that chip's label crossfades to a 12 px spinner (rotate linear 800 ms loop); other chips to 50% opacity | fast 120 |
| joined | 201 | role block crossfades to the status block: check icon stroke draws (trace 200), title then body ENTER (stagger 40); place-in-line numeral appears **whole** (see Q5); `rq:joined` re-traces the evidence line once and the hero rings swell once (existing) | slow 240 · signal-out; check trace 200 |
| already joined | 200 `already_joined` | same block, neutral icon (no check draw), no red | slow 240 · signal-out |
| network error | fetch fail / 5xx | form-level alert opacity 0→1, y −4→0, `danger-fg`; chips re-enable (fast 120) | base 180 · signal-out |
| rate limited | 429 | same alert motion as network error; chips re-enable | base 180 · signal-out |
| (back) | Back from role | reverse of "role": chips out (signal-in, base 180), email returns | base 180 · signal-in |

Live region: `aria-live="polite"` on the status block, `role="alert"` on errors, so every change
is announced without depending on motion.
Figma: one interactive component with these variants, wired as in flows.md rows 7–15.
Code-only: spinner rotation, evidence-line re-trace, ring swell.
Reduced: every state change is a 120 ms fade; check shown complete; no re-trace, no swell.

### Links, chips, tooltips
- Text link hover: underline scaleX 0→1 from left, fast 120.
- Citation chip appear: base 180, x −4→0; hover bg `ai-bg`, fast 120.
- Tooltip in: base 180 signal-out, y 4→0; out: fast 120 signal-in. Delay 300 ms on hover, 0 on focus.

### Section transitions
None beyond entrances. Section background bands (dark `bg-canvas` ↔ `bg-sunken`) change
on hard edges; the nav adapts via tokens (§1). No full-page wipes, no scroll-jacking, smooth
scrolling left to the browser (no Lenis/inertia: plant PCs and trackpads should feel native).

## 14. Where the live waitlist differs (to reconcile)

`site-motion.tsx` uses `expo.out` with 1.1–1.8 s durations and a 5° tilt. This spec uses
`signal-out` with 240–400 ms and 4°. The hero above keeps the same choreography (blur-in words,
card rising with rotationX, rings, `rq:joined`), only shorter. See open question Q1.

## Open questions
- **Q1 (Director/user):** approve the "display 400 ms" exception for hero words and hero card,
  and shortening the live waitlist from 1.1 s expo to these timings when the landing ships?
- **Q2 (Arjun):** does §6 auto-advance in the Figma prototype (After delay 1200 ms) or wait
  for clicks? Spec supports both.
- **Q3 (Leo):** section background bands: which steps alternate `bg-canvas`/`bg-sunken`? The
  nav scrolled state depends on it.
- **Q5 (Arjun):** flows.md rows 11 and 16 use count-up (KPI tiles 600 ms, joined numeral 400 ms).
  I propose numbers appear whole (fade 180 ms) after the line that produces them: counting
  through wrong values reads as "magic" and briefly shows false data on a quality site. OK to
  drop count-up in both places?
- **Q6 (Arjun):** flows.md pins §4 Problem, §5 Journey and §6 Copilot (three pins in a row). I
  propose only §6 pins; §4 and §5 stay scroll-linked (scrubbed line, rows enter once), keeping
  the Today↔With toggle. That honours "one loud moment, then quiet" and avoids a page that feels
  stuck. Agree?
- **Q4 (Maya):** final copy for the joined / already-joined / error lines and §5 elapsed-time
  chips (the values above are placeholders built from the BRK-220 case).
