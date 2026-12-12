# Hunt — Zara (motion, micro-interactions, polish)

Date: 2026-12-05 · Lens: hero entrances, text reveals, scroll-triggered and scroll-scrubbed
sequences, pinned walkthroughs, line draw-on, count-up, card tilt and cursor highlight,
magnetic buttons, button states, calm form success, section transitions, reduced motion.

Method: 11 web searches/fetches (WebSearch + WebFetch only, no browser, as the run
requires). Several galleries (Awwwards, GSAP showcase, Codrops) returned listing pages
or a 403 to fetching, so a few observations come from write-ups about the sites rather
than from frame-by-frame viewing. Each entry says which. Nothing here is to be copied;
we take the principle and re-make it in Signal.

Signal limits we hold every reference against: fast 120 / base 180 / slow 240 ms,
`ease-out` cubic-bezier(0.2, 0, 0, 1) for entering, `ease-in` cubic-bezier(0.4, 0, 1, 1)
for leaving, lines trace left→right in 200–400 ms, AI text streams 30 ms/word (block
capped at 1.2 s), the logo intro is the only logo motion, reduced motion = fades only.

---

### Vercel homepage (rauno.me craft write-up) — restraint rules for a whole page   score 22/25
URL: https://rauno.me/craft/vercel
What's great: A written rule set rather than a single effect. High-novelty motion (a
tooltip that travels a long way on the graph) is never placed in two sections in a row and
is always next to calm sections; anything that "felt pompous, or out of rhythm" was cut.
The heavy hero layer (a shader) fades in after first paint, on top of CSS/SVG that is
already readable. Looping ambient motion is paused under reduced motion (play-state),
while direct responses to the user's own input stay.
Use it for: the page-level motion budget in motion-spec.md (one "loud" moment per two
sections), hero (content readable before any motion), reduced-motion policy (pause loops,
keep instant feedback).
Avoid from it: the pixelated icon hover and floating cursors; too playful for a quality tool.
Scores: Fit 4 · Clarity 5 · Craft 5 · Freshness 4 · Feasibility 4

### Apple product pages (via WebKit "Responsive Design for Motion") — sticky scrubbed stage   score 21/25
URL: https://webkit.org/blog/7551/responsive-design-for-motion/
What's great: The scroll-scrubbed product story (scroll position is the playhead, scrolling
back rewinds) sits on a tall section with a sticky 100vh stage. The reduced-motion variant
is designed, not just switched off: the scaling effect and background video stop, and an
animated 2.5D illustration becomes a still image showing the final state.
Use it for: §6 8D Copilot walkthrough (the one pinned, scrubbed sequence on the page);
reduced-motion rule "show the finished state, never a blank start state".
Avoid from it: video and image-sequence scrubbing. Our story is UI and data; we draw it
with SVG and real components, not frames.
Scores: Fit 4 · Clarity 4 · Craft 5 · Freshness 3 · Feasibility 5
Note: the technique is long-standing; the 2025 freshness comes from current product pages,
not this article.

### Linear homepage — word-by-word blur-in headline + product frame rising in   score 21/25
URL: https://linear.app (observed from prior knowledge of the live page; not re-opened this
session because browser use was off-limits)
What's great: The headline arrives in words with a short blur-to-sharp and a small rise,
then the real product UI rises in a beat later at a slight 3D angle and settles flat. The
UI frame is the hero, not an illustration. Motion is short and stops; nothing keeps moving
in front of the text.
Use it for: §2 hero (our live waitlist already does this; the landing keeps the pattern but
on Signal timings), §6 product panel.
Avoid from it: dark gradient glows behind the product frame (Signal: no decorative gradients
beyond the existing accent washes).
Scores: Fit 4 · Clarity 5 · Craft 5 · Freshness 4 · Feasibility 3 (needs SplitText + a
perspective transform; already in our repo, so cost is low)

### Chrome "Scrollytelling" guide — CSS view-timeline steps with progressive enhancement   score 21/25
URL: https://developer.chrome.com/docs/modern-web-guidance/guides/ui-behaviors/scrollytelling
What's great: Steps ("tracked") drive separate visuals ("animated") via named view
timelines and `animation-range` for enter/exit. Wrapped in `@supports`; without support an
IntersectionObserver fallback runs; content is visible if JS never runs; under reduced
motion all sections are reset to full opacity with no transform. Only transform/opacity
are animated.
Use it for: §4 Problem timeline and §5 Defect's journey (scroll-linked but not pinned),
the "visible without JS" rule for every section.
Avoid from it: nothing to avoid; the gap is that it is a pattern, not a design.
Scores: Fit 4 · Clarity 4 · Craft 3 · Freshness 5 · Feasibility 5

### Vercel Ship 2025 site — sticky chapters with a header that adapts to section tone   score 19/25
URL: https://vercel.com/blog/designing-and-building-the-vercel-ship-conference-platform
What's great: "What you can expect" is sticky full-screen sections with a scroll-linked zoom
(`useTransform`). The sticky header switches between light and dark sections with
`mix-blend-mode` rather than per-section JS.
Use it for: §1 nav scrolled state (solid surface + hairline appears after the hero; on light
or dark section bands the nav reads correctly without flicker), §6 pinned chapter handover.
Avoid from it: the ferrofluid / ray-marched liquid hero; spectacle, not evidence.
Scores: Fit 3 · Clarity 4 · Craft 5 · Freshness 4 · Feasibility 3
Note: our nav sits on Signal surface tokens, so we take the "one header, two section tones"
principle and solve it with tokens, not blend modes.

### Linear "Method" page (third-party teardown) — clamp motion when people scroll fast   score 18/25
URL: https://webtrends.pages.dev/posts/linears-method-page-teardown
What's great: Pinned chapters with headings fading in as each enters. The teardown's useful
finding: copy fading up over ~600 ms feels late when a reader scrolls fast; it proposes
clamping to 250 ms at high scroll velocity.
Use it for: a global rule in the spec: no scroll-triggered entrance longer than `slow`
(240 ms) for text; reveals fire once and never replay on scroll-up.
Avoid from it: velocity-dependent timing (too clever, hard to test). Our fix is simpler:
short durations everywhere.
Scores: Fit 4 · Clarity 4 · Craft 3 · Freshness 4 · Feasibility 3
Note: source has no named author; used only for the principle, which matches Signal anyway.

### Codrops "From SplitText to MorphSVG" (May 2025) — GSAP SplitText words/lines with masks   score 18/25
URL: https://tympanus.net/codrops/2025/05/14/from-splittext-to-morphsvg-5-creative-demos-using-free-gsap-plugins/
What's great: Since GSAP's plugins became free, SplitText (words/lines, with masking so lines
rise from behind a clip) and DrawSVG are standard tools. Line-masked reveals keep text
legible at every frame, unlike per-character scrambles.
Use it for: section titles (§4–§12) as line-masked rise, the hero as words with blur (already
in `site-motion.tsx`); DrawSVG for the press-force chart, the trace and the loop.
Avoid from it: character scrambles, morphing logos (logo intro is the only logo motion).
Scores: Fit 3 · Clarity 4 · Craft 4 · Freshness 4 · Feasibility 5 (scored without reading the
article body; the search snippet and the GSAP docs cover what we use)

### Spotlight cards (Framer "Spotlight" component, Aceternity hover blocks) — cursor-follow light, info visible at rest   score 18/25
URL: https://www.framer.com/community/marketplace/components/spotlight/ ·
https://ui.aceternity.com/blocks/feature-sections/simple-with-hover-effects
What's great: A radial highlight under the cursor plus a slightly brighter border gives focus
"instead of flashy animation". The better guidance in the same results: hover is decoration;
every piece of information is in the resting state, and the layout is checked on a phone
where hover does not exist.
Use it for: §7 module nodes, §8 principle cards, §10 role cards (highlight follows pointer,
border to `border-strong`, no lift beyond 2 px), hero product card (we already have the
`--cx/--cy` highlight).
Avoid from it: animated gradient borders, rainbow glows, scale-up of whole cards.
Scores: Fit 3 · Clarity 4 · Craft 3 · Freshness 4 · Feasibility 4

---

## Considered and dropped (< 18)

- **Rive state-machine hero (Codrops "Valley Adventures", May 2025; rive.app hero use case)**:
  17/25. Idle + input-driven states are well done, but it adds a second runtime and an
  illustrated look; our hero is a real product card with real data. Keep Rive in mind only
  if the loop diagram (§7) later needs a hand-tuned idle state.
- **Count-up stat cards (Framer "Counter Stats Card", Ceros template)**: 16/25. The useful
  detail is "start at 30% visible; show ranges without animating". But counting 0→1,246 on a
  quality site reads as a slot machine and briefly shows wrong numbers. Dropped; see
  decision below.
- **Magnetic buttons (21st.dev components)**: 14/25. Pointer-only, moves the target away from
  where the user aimed, no help for touch or keyboard, and reads as "magic". Dropped.
- **Stripe Sessions 2024 card gallery wave (Awwwards element)**: 15/25. Lovely but playful and
  event-flavoured; no fit for an IATF buyer.

## Motion notes for inspiration.md (to merge into the Best-Of Board)

1. **Readable first, then motion** (Vercel, Chrome guide): every section is legible with JS
   off; motion only adds the arrival.
2. **One loud moment, then quiet** (Vercel/rauno): the page has exactly three high-novelty
   moments: hero chart trace + AI stream, §6 pinned 8D walkthrough, §7 loop draw. They are
   never adjacent; the sections between them use a plain fade/rise.
3. **The line is the motion** (brand idea + DrawSVG): noise settles into one line; lines
   trace left→right 200–400 ms. Red points appear only as the trace reaches them.
4. **Words, not characters** (Linear, Codrops): hero words blur-in; section titles line-mask
   rise. No scrambles, no typewriters except the AI draft (30 ms/word).
5. **One pinned sequence** (Apple, Linear Method): only §6 pins. §4/§5 are scroll-linked
   without pinning, so the page never feels "stuck".
6. **Hover is light, not lift** (spotlight cards): cursor-follow highlight + border token
   change; information never depends on hover.
7. **Calm success** (our own waitlist `rq:joined`): the button resolves into a confirmed state
   and the ring swells once. No confetti, no bounce.
8. **Reduced motion shows the finished state** (Apple/WebKit): charts drawn, text complete,
   loops paused; transitions become 120 ms fades.

Sources consulted: rauno.me/craft/vercel · webkit.org/blog/7551 ·
developer.chrome.com scrollytelling guide · vercel.com/blog/designing-and-building-the-vercel-ship-conference-platform ·
webtrends.pages.dev/posts/linears-method-page-teardown · tympanus.net/codrops/2025/05/14 ·
framer.com Spotlight + Counter Stats Card · ui.aceternity.com · rive.app/use-cases/hero-animations ·
awwwards.com Stripe Sessions 2024 elements.
