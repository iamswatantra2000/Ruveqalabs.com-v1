# Motion spec — Docs tab (Zara)

Source of truth for timing: Signal `tokens.css` (never invent values).

| Token | Value | Use |
|---|---|---|
| `duration-fast` | 120 ms | hover, press, checkbox, toggles, crossfades, **every reduced-motion fade** |
| `duration-base` | 180 ms | popovers, tab indicator, inline reveals, overlay in |
| `duration-slow` | 240 ms | dialogs/overlays with movement, progress fills, completion moment |
| `duration-stream` | 30 ms/word | AI text, whole block capped at 1.2 s |
| `ease-out` | cubic-bezier(0.2, 0, 0, 1) | anything entering or responding |
| `ease-in` | cubic-bezier(0.4, 0, 1, 1) | anything leaving (close, dismiss) — exits run at `duration-fast` |

## Global rules

1. **Calm, never playful.** No confetti, shake, bounce, overshoot, springs, parallax, or
   looping decoration. Wrong answers do not shake. Completion does not burst.
2. **Only `transform` and `opacity`** (plus colour/border-colour for state). Never animate
   `width/height/top/left`; height changes use a grid-rows/clip trick in code, Smart
   Animate in Figma. Never `transition: all`.
3. **Motion is never the only signal.** Every state change also changes an icon, a word, or
   a colour-plus-icon (status never colour-only).
4. **Origin = trigger.** Popovers grow from the word/button that opened them; modals (⌘K)
   from centre.
5. **Frequent = near-instant.** Things a reader does dozens of times per page (TOC
   highlight, ⌘K row move, Steps tick, Diagram arrow-key move) use `duration-fast` or no
   transition at all.
6. **Interruptible.** A new input cancels the running animation and starts from the
   current value. Nothing blocks input while animating.
7. **Loading:** show skeleton/spinner only after 150 ms; once shown keep it ≥ 300 ms
   (Vercel). Skeleton is static `bg-muted` blocks with a slow opacity pulse (1.6 s, 1.0↔0.6)
   — the only loop allowed; static under reduced motion.
8. **Reduced motion (`prefers-reduced-motion: reduce`):** every movement becomes an
   opacity fade at `duration-fast`; no translate/scale; progress bars jump to value; AI text
   appears whole; scroll jumps instead of smooth-scrolling.
9. **Page-to-page navigation** in the docs shell: shell stays put, the content column
   crossfades (fast). No slide transitions between pages — it's a reading surface.

## Figma prototype conventions

- Easing: set **Custom bezier 0.2, 0, 0, 1** (enter) / **0.4, 0, 1, 1** (exit) on every
  transition; durations exactly 120 / 180 / 240.
- **Smart Animate** — state changes inside one component or one screen (variant "Change to",
  or screen-to-screen where layer names match: quiz states, steps, tabs, diagram parts,
  suspect-range handles, feedback).
- **Dissolve** — page navigation (D01 → D02 → D03 …), screen-level state with no shared
  layers (404, offline, loading → loaded).
- **Open overlay** — ⌘K (centred, background dim, close on click outside), Term popover
  (manual position under the word, "While hovering" on laptop frames / "On tap" on D13),
  citation chip popover (D12). Overlay animation = Smart Animate or Dissolve as listed.
- Reduced-motion is not prototyped separately; it is written in each component's
  description for the Dev Squad and noted on the 🧩 Components page.

---

## Per component

### Docs shell (D01–D14)

| Trigger | Property | Token | Easing | Reduced motion | Figma |
|---|---|---|---|---|---|
| Nav item hover | bg → `bg-hover` | fast | ease-out | same (colour only) | Hover variant, Smart Animate 120 |
| Nav group expand/collapse | chevron rotate 90°; children opacity 0→1 + y −4→0 | base | ease-out (in) / ease-in fast (out) | opacity only | Smart Animate 180 |
| Navigate to another page | content column opacity 0→1 | fast | ease-out | same | **Dissolve 120** |
| Current page marker in left nav | 2 px accent bar moves to new item | base | ease-out | jump | Smart Animate 180 |
| Theme switch (dark/light) | none — instant swap | — | — | — | variable mode, no transition |
| Signed-in vs visitor top bar | none | — | — | — | separate variants |

### Breadcrumbs, prev/next pager

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Hover link | colour → `fg-primary`, underline in | fast | ease-out | same | Hover variant |
| Pager hover | card border → `border-strong`; arrow x +2 px | fast | ease-out | border only | Hover variant, Smart Animate 120 |
| Pager click | page change | fast | ease-out | same | Dissolve 120 |

### On-this-page TOC (scroll-spy) — D03, D04, D06, D07

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Heading enters top 30 % of viewport | active bar translates y to new item; text colour `fg-tertiary` → `fg-primary` | base (bar), fast (text) | ease-out | bar jumps; colour fade fast | Smart Animate 180 between TOC variants (`active=n`) |
| TOC item click | page jump-scroll (not smooth > 300 ms); target heading gets `bg-accent-subtle` wash fading out over 240 after 600 ms hold | slow | ease-in (fade out) | instant scroll, wash fade only | Scroll-to in prototype ("Scroll to" action, animation Instant) |

### Page header + callouts (Note / Tip / Warning / AI)

Static. No entrance animation on scroll (reading surface). AI callout: no glow, no shimmer.

### `<Term>` popover — D03, D04, D07, D13

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Hover term (laptop): 300 ms open delay for the *first* term; 0 ms for a second term within 400 ms (peer rule) | popover opacity 0→1, scale 0.96→1, y 4→0, origin = term | base | ease-out | opacity only, fast | **Open overlay**, "While hovering", Smart Animate 180, delay 300 on first |
| Focus term (keyboard) / tap (D13) | same, no delay | base | ease-out | opacity | "On tap" → Open overlay (D13) |
| Pointer leaves (with safe-area path to popover, Linear) | opacity →0, scale →0.98 | fast | ease-in | opacity | Close overlay, Dissolve 120 |
| Term underline hover | dotted → solid `accent-fg` | fast | ease-out | same | Hover variant |

### `<Diagram>` + Part panel — D03 `8d-steps`, D04 `genealogy-trace`, D07 `ncr-lifecycle` (also `fishbone`, `isa95-levels`)

Variants per part: `default · hover · selected · dimmed` (Rive-style state model).

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Hover part | fill → `bg-hover`, stroke → `border-strong` | fast | ease-out | same | Hover variant |
| Select part (click, Enter, arrow keys) | selected: fill `accent-bg`, stroke `accent`, label `fg-primary`; previous returns to default | fast | ease-out | same (colour) | Smart Animate 120 (Change to `selected`) |
| Part panel content swap | old text opacity →0 (fast, ease-in), new text opacity 0→1 + y 4→0 | base | ease-out | opacity crossfade fast | Smart Animate 180 between panel variants (`part=d0…d8`) |
| Panel height change | height eases (no jump of content below) | base | ease-out | instant | Smart Animate (auto-layout hug) |
| First load | first part selected, **no** entrance animation | — | — | — | default state |
| `genealogy-trace` backward/forward | non-path nodes → `dimmed` (opacity 0.4); path edges + nodes light up in order, 40 ms stagger, total ≤ 240 | slow total | ease-out | all at once, fade fast | Smart Animate 240 (single step; stagger noted for dev) |
| `8d-steps` D3 side-branch | no special motion; highlight like any part | — | — | — | — |

### `<RoleTabs>` — D03, D07

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Tab hover | text → `fg-primary` | fast | ease-out | same | Hover variant |
| Tab select | indicator translates x + resizes to tab | base | ease-out | jumps | Smart Animate 180 |
| Panel swap | crossfade, no slide | fast | ease-out | same | Smart Animate 120 |
| Panel height | eases | base | ease-out | instant | Smart Animate |
| Remembered role on next page | appears already selected, no motion | — | — | — | — |

### `<Quiz>` — D04, D05 (and D13)

States: `unanswered · option-selected · checked-right · checked-wrong · retry · end`.

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Option hover | border → `border-strong`, bg → `bg-hover` | fast | ease-out | same | Hover variant |
| Option select | radio fills (dot scale 0.6→1 + opacity), option border → `accent` | fast | ease-out | opacity only | Smart Animate 120 |
| **Check** pressed | button scale 0.97 on press | fast | ease-out | none | Pressed variant |
| Checked — right | chosen option border → `success`, check icon fades/scales 0.9→1, word "Correct" appears; `why` text reveals below (opacity + y 4→0, height eases) | base | ease-out | opacity only, fast | Smart Animate 180 to `checked-right` |
| Checked — wrong | chosen option border → `danger`, x-icon + "Not quite"; correct option is **not** revealed until the learner retries or chooses "Show answer"; `why` reveals | base | ease-out | opacity only | Smart Animate 180 to `checked-wrong` — **no shake, no flash** |
| Retry | marks fade out, selection clears, focus returns to options | fast | ease-in | same | Smart Animate 120 back to `unanswered` |
| Next question | current question opacity →0 (fast, ease-in), next opacity 0→1 + x 8→0 | base | ease-out | crossfade only | Smart Animate 180 (frames `Q1`→`Q2`) |
| Question progress "2 of 5" bar | width via scaleX to new value | slow | ease-out | jump | Smart Animate 240 |
| End screen | see "Lesson-complete moment" | | | | |

### `<Steps>` — D06

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Done checkbox | box fill `accent`, check draws (stroke-dashoffset) | fast | ease-out | check appears, fade | Smart Animate 120 (`done=false→true`) |
| Step marked done | step number swaps to check; title → `fg-secondary` (no strikethrough) | fast | ease-out | same | Smart Animate 120 |
| Progress bar "n of 6 done" | fill scaleX to new value; label text swaps instantly | slow | ease-out | jump | Smart Animate 240 |
| All 6 done | bar becomes `success` fill + "All done — next: …" line fades in | base | ease-out | fade | Smart Animate 180 |
| **Start over** | all checks fade out together; bar returns to 0 | base | ease-in | fade | Smart Animate 180 |

### `<TryIt>` (+ recording fallback) — D04, D06

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Hover / press | bg → `accent-hover`; press scale 0.97; external-link icon x +2 | fast | ease-out | colour only | Hover/Pressed variants |
| Click | opens new tab — no in-page motion | — | — | — | "Open link" action |
| Recording fallback | poster frame; play button; video never autoplays; on play poster crossfades to video | fast | ease-out | same | Dissolve 120 to `playing` |

### `<Playground name="suspect-range">` — D04, D13

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Handle hover / focus | handle grows 1.0→1.1 (thumb only), shows `shadow-focus` on focus | fast | ease-out | no scale; ring only | Hover/Focus variants |
| Drag handle (pointer) | handle follows pointer **1:1, no easing**; range band follows; parts in range → `accent-bg`; text-selection off, rest `inert` | none (direct) | — | same | Prototype: Smart Animate 120 between 3 preset frames (`too narrow`, `good`, `too wide`) — Figma can't do live drag; note for dev |
| Arrow keys on handle | moves one part; Shift+arrow moves 10 | fast | ease-out | jump | — (dev only) |
| Live counts "Parts to block and sort: n", "Defective parts caught: x of y" | number swaps instantly (tabular nums); no counting-up animation | — | — | — | text change in frame |
| Defect falls outside range | warning row (danger icon + "Serial … is outside your range and could reach the customer.") opacity 0→1 + y −4→0; the missed part mark gets a `danger` ring | base | ease-out | fade only | Smart Animate 180 |
| **Show a good range** | both handles animate to die-change → last-before-fix | slow | ease-out | jump | Smart Animate 240 to `good` frame |

### Other Playgrounds (`problem-statement`, `five-why`, `oee`, `cpk`, `control-chart-rules`)

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Input change → result | result number swaps instantly; formula line stays visible | — | — | — | — |
| Gentle check appears/clears (problem-statement) | row opacity + y −4→0 / fade out | base in, fast out | ease-out / ease-in | fade | Smart Animate 180 |
| **Copy** | button label → "Copied" with check for 1.6 s, then back | fast | ease-out | same | Smart Animate 120 + After delay 1600 |
| **Reset** | fields crossfade to example values | fast | ease-out | same | Smart Animate 120 |
| control-chart point drag | point follows pointer 1:1; rule that fires highlights its points (`warning` ring) + rule name row fades in | base | ease-out | fade | 2 preset frames, Smart Animate 180 |
| five-why add a why | new row opacity + y 4→0 | base | ease-out | fade | Smart Animate 180 |

### `<Feedback>` — foot of D03–D08, D10

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Yes | buttons crossfade to "Thanks for letting us know." (same height, no layout jump) | base | ease-out | fade fast | Smart Animate 180 → `thanks` |
| No | **No** becomes pressed; comment box reveals below (height eases, opacity 0→1); focus moves into it | base | ease-out | fade, instant height | Smart Animate 180 → `comment` |
| Send / Skip | box collapses, "Thanks — the docs owner reads these every week." fades in | base | ease-in (out) / ease-out (in) | fade | Smart Animate 180 → `thanks` |
| No toast, no modal. | | | | | |

### `<Next>` + lesson-complete moment — D03, D04, D05 end, D06

The calm "done" moment. Total ≤ 600 ms, then still.

| Order | Property | Token | Easing | Reduced |
|---|---|---|---|---|
| 1 | Next card: check icon in a `success-bg` circle draws its stroke | slow | ease-out | appears, fade fast |
| 2 (+120 ms) | "Lesson complete" + score line ("4 of 5 · You passed") opacity 0→1, y 4→0 | base | ease-out | fade |
| 3 (+120 ms) | lesson progress bar in page header fills to 100 % | slow | ease-out | jump |
| 4 (same time) | left-nav item gets its check (fade) | fast | ease-out | same |
| 5 | primary button "Next: Genealogy and traceability →" is focused (focus ring, no pulse) | — | — | — |

Not passed (< 80 %): same sequence without the check — neutral icon, "3 of 5 · Try again to pass", **Retry** primary, Next secondary. No red banner.
Figma: Smart Animate 240 from `quiz/last-checked` to `quiz/end`; build the stagger as two
After-delay steps (120 ms) only on the end-screen frames.

### ⌘K search overlay — D09

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| ⌘K / "/" / search field click | backdrop opacity 0→1 (fast); panel opacity 0→1 + scale 0.96→1 + y −8→0, origin centre-top | base | ease-out | opacity only, fast | **Open overlay**, centred top 120 px, background dim on, Smart Animate 180; key trigger `⌘K` |
| Typing | results replace instantly; group headers fixed; no per-row stagger | — | — | — | text frames `q=""`, `q="genealogy"` (Smart Animate 120) |
| ↑/↓ | highlight row moves **instantly** (no transition) | none | — | — | "Key: ↓" → Change to `row=n`, Instant |
| No results | "No pages match "…". Try the glossary or Ask the docs." fades in | fast | ease-out | same | Smart Animate 120 → `empty` |
| Enter | overlay closes (fast, ease-in) then page Dissolve 120 | fast | ease-in | same | Navigate to target, Dissolve 120 |
| Esc / click backdrop | panel opacity →0, scale →0.98 | fast | ease-in | opacity | Close overlay |

### Glossary — D08

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| A–Z letter click | jump to letter; letter heading `bg-accent-subtle` wash fades after 600 ms | slow (fade) | ease-in | instant | Scroll to, Instant |
| Filter typing | non-matching entries removed; list crossfades | fast | ease-out | same | Smart Animate 120 |
| Arrive via `#ncr` anchor (from Term popover) | entry wash as above | slow | ease-in | fade | Navigate + Scroll to |

### Ask the docs (AI, Iris) — D12 (P2)

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Submit question | answer card appears (opacity, y 4→0); Iris `loader-circle` + "Reading the docs…" after 150 ms show-delay | base | ease-out | fade | Smart Animate 180 → `thinking` |
| Answer streams | words appear at 30 ms/word, block capped at 1.2 s; caret is a static Iris bar (no blink) | stream | linear | whole block appears at once | After delay 1200 → `answer` (Dissolve 120) |
| Citation chips | fade in after each block completes (never mid-sentence) | fast | ease-out | same | part of `answer` frame |
| Chip hover | page-title popover (same spec as Term) | base | ease-out | opacity | Open overlay, While hovering |
| **Stop** | stream halts where it is; "Stopped" label | fast | ease-out | same | Change to `stopped` |
| "The docs don't cover this" | neutral card fades in, with links to search + feedback | base | ease-out | fade | Dissolve 180 → `not-covered` |
| Feedback (Helpful / Not helpful / Cited the wrong page) | same as `<Feedback>` | | | | |

### Learn track + Academy progress — D02, D11

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| First view in a session | lesson progress bars fill from 0 once (scaleX); path nodes already in final state | slow | ease-out | jump | After delay 0 → Smart Animate 240 from `bars=0` |
| Revisit in same session | no animation | — | — | — | — |
| Lesson row hover | bg → `bg-hover`, chevron x +2 | fast | ease-out | colour only | Hover variant |
| Badge earned (D11) | badge opacity 0→1 + scale 0.96→1 once; "Path complete" text | slow | ease-out | fade | Smart Animate 240 |

### "Progress saved in this browser" note

Inline note under progress, opacity 0→1 (base), stays. Not a toast. Reduced: fade fast.
Figma: part of the frame.

### Loading skeleton, 404, offline — D01, D14

| Trigger | Property | Token | Easing | Reduced | Figma |
|---|---|---|---|---|---|
| Load > 150 ms | skeleton opacity 0→1; slow opacity pulse | fast in | ease-out | static | `loading` frame → After delay 800 → Dissolve 120 → loaded |
| Content ready | skeleton → content crossfade (min 300 ms shown) | fast | ease-out | same | Dissolve 120 |
| 404 / offline | content fades in; **Try again** shows spinner after 150 ms | fast | ease-out | same | Dissolve 120 |

---

## Prototype flows to wire (for ④, per brief DoD)

1. **Flow 1 — Learn:** D01 → D02 → D03 (Term hover, Diagram parts d0→d8, RoleTabs) → D04
   (genealogy trace, suspect-range presets, Quiz) → D05 states → end → next lesson. All
   page hops Dissolve 120; in-page states Smart Animate.
2. **Flow 2 — Search:** any page → ⌘K overlay → results → empty → Enter → D08 glossary entry.
3. **Flow 3 — Tutorial:** D06 Steps 0→6 done → Start over; TryIt link.
4. **Flow 4 — Feedback:** foot of D03: Yes → thanks; No → comment → thanks.
5. **Flow 5 — Ask the docs (P2):** D12 thinking → answer → not covered.
