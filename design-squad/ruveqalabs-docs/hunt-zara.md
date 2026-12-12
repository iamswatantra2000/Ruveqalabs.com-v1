# Hunt — Zara (UI craft + prototype) · lens: motion, micro-interactions, polish

Date: 2026-12-06 · 11 searches/fetches (time-box ~10). Scored per `inspiration-hunt.md`
(Fit · Clarity · Craft · Freshness · Feasibility, 1–5 each). Kept only ≥ 18/25.

**Honesty note.** Few products publish their motion numbers. Where a value below is a
*published* number it is marked (pub.); where it comes from a third-party breakdown it is
marked (3p); everything else is my reading of the pattern, re-timed to Signal tokens
(`duration-fast` 120 · `duration-base` 180 · `duration-slow` 240 · `duration-stream`
30 ms/word, `ease-out` cubic-bezier(0.2,0,0,1) entering, `ease-in` cubic-bezier(0.4,0,1,1)
leaving). Live screenshots were not taken this round (no browser pass); recommend Leo
or I grab Linear ⌘K and Brilliant lesson captures in BUILD if the Director wants visuals.

---

### Vercel — Web Interface Guidelines (motion, drag, loading, tooltips)   score 23/25
URL: https://vercel.com/design/guidelines
Scores: Fit 5 · Clarity 5 · Craft 4 · Freshness 5 · Feasibility 4 (rules, not screens)
What's great:
- Animate only `transform` + `opacity`; never `transition: all`; anchor motion to where
  it physically starts (transform-origin at the trigger) (pub.).
- Loading indicators: show-delay ~150–300 ms and a minimum visible time ~300–500 ms so
  nothing flickers (pub.).
- First tooltip in a group is delayed; peers open with no delay (pub.).
- Every drag needs a click and keyboard alternative; while dragging, disable text
  selection and make the rest `inert` (pub.).
- Motion is interruptible; > 5 s of motion beside content needs a pause control (pub.).
Use it for: D04/D13 `suspect-range` handles (drag + arrow keys + "Show a good range"),
D03 Term popover peer-delay, D01/D02 loading skeleton timing, D12 streaming (interruptible
"Stop"), every component (transform/opacity only).
Avoid from it: nothing; it is a rulebook, not a look.

### Linear — command menu (⌘K) + "invisible details"   score 22/25
URL: https://linear.app/now/invisible-details · https://linear.app/changelog/2019-12-18-new-command-menu
Scores: Fit 4 · Clarity 5 · Craft 5 · Freshness 4 · Feasibility 4
What's great:
- Command menu is the single keyboard entry point; grouped, fuzzy results; the
  highlighted row moves instantly with ↑/↓ (no easing on the selection — speed is the
  polish).
- Common clones of the pattern enter with fade + scale from ~0.95 + a few px down in
  ~150 ms, backdrop fades separately (3p).
- Submenu "safe triangle": an invisible region lets the pointer travel diagonally to a
  submenu without it closing (pub.) — saves "a fraction to 1–2 s" per action.
Use it for: D09 ⌘K overlay (open/close, grouped results, instant row highlight, no-results
state), D03/D04 Term popover (safe area so the pointer can reach "Open in glossary").
Avoid from it: Linear's dense power-user density; our docs readers include evaluators —
keep keyboard hints visible in the footer.

### Brilliant.org — interactive problems + learning path   score 21/25
URL: https://brilliant.org/resources/choosing-brilliant/how-brilliant-teaches-math/ ·
https://rive.app/blog/how-brilliant-org-motivates-learners-with-rive-animations
Scores: Fit 5 · Clarity 4 · Craft 5 · Freshness 4 · Feasibility 3 (their art is bespoke Rive)
What's great:
- Feedback arrives while the learner's reasoning is still on screen, so a wrong answer
  invites *revision*, not a red stamp (pub.). The answer stays visible; the explanation
  appears under it.
- Feedback answers three questions: where am I going, how am I doing, what next (pub.) —
  maps 1:1 to our Quiz end screen (score · "You passed" · next lesson).
- Learning path: nodes and connecting lines that fill as you progress; state logic in a
  Rive state machine (pub.).
Use it for: D05 quiz (check → right/wrong in place, why-text expands under the chosen
option, Retry keeps the question), D02 Learn track (module path with filled nodes),
D11 Academy paths.
Avoid from it: streak flames, bouncy mascots, celebratory bursts — too playful for Signal.
We take the *structure* of feedback, not the celebration.

### Emil Kowalski — origin-aware popovers + animation standards   score 21/25
URL: https://emilkowal.ski/ui/origin-aware-animations ·
https://raw.githubusercontent.com/emilkowalski/skills/main/skills/review-animations/STANDARDS.md
Scores: Fit 4 · Clarity 4 · Craft 5 · Freshness 5 · Feasibility 3 (values vary between mirrors)
What's great:
- Popovers/dropdowns scale from the trigger (Radix exposes `--radix-popover-content-transform-origin`);
  modals are the exception and scale from centre (pub.).
- Never enter from `scale(0)`; minimum entry scale ~0.95; button press ~0.97 (3p mirror).
Use it for: D03/D04 Term popover (from the underlined word, 0.96→1 + fade, base),
D09 ⌘K (centre origin), button press on Check / Next / TryIt.
Avoid from it: spring physics — Signal uses fixed tokens and ease-out; we do not add springs.

### Apple HIG — Motion   score 20/25
URL: https://developer.apple.com/design/human-interface-guidelines/motion
Scores: Fit 4 · Clarity 4 · Craft 4 · Freshness 4 · Feasibility 4
What's great:
- Don't animate for its own sake; avoid motion on frequent interactions; motion is never
  the only carrier of information; people must be able to turn it off (pub.).
- Motion should obey physical expectations (things come from where they were triggered).
Use it for: the rule that Steps ticks (D06), TOC scroll-spy (D03) and ⌘K row highlight
(D09) get *minimal* motion because they happen dozens of times; right/wrong (D05) always
carries icon + word, never colour or motion alone.
Avoid from it: nothing — principle source.

### Perplexity — inline citation chips + source popovers (teardown)   score 20/25
URL: https://aiuxplayground.com/teardowns/perplexity/citations
Scores: Fit 4 · Clarity 4 · Craft 4 · Freshness 5 · Feasibility 3 (3p teardown)
What's great:
- Small chips at the end of each claim name the source before you click; "+N" for
  several; hover opens a chip popover with the page title (3p).
- "Wrong sources" is its own feedback reason, separate from "inaccurate" (3p).
Use it for: D12 Ask the docs — answer streams at `duration-stream`, citation chips
(page titles, not domains) fade in *after* each block finishes, chip hover = same
popover as Term; feedback row includes "Cited the wrong page".
Avoid from it: domain favicons and publisher branding; our citations are our own pages.

### Nielsen Norman Group — table of contents (scroll-spy)   score 19/25
URL: https://nngroup.com/articles/table-of-contents
Scores: Fit 5 · Clarity 5 · Craft 3 · Freshness 3 · Feasibility 3
What's great: highlight the current section in a sticky TOC so readers know where they
are (pub.); Intersection Observer is the standard implementation (3p demo).
Use it for: D03, D04, D06, D07 right-rail "On this page" — active item = 2 px accent bar
+ `fg-primary`; the bar *moves* between items (base) rather than blinking on/off.
Avoid from it: smooth-scroll animations longer than ~300 ms on TOC click (feel sluggish
when reading); jump-scroll + brief heading highlight instead.

### Mintlify — page feedback (thumbs + optional comment)   score 19/25
URL: https://mintlify.com/docs/optimize/feedback
Scores: Fit 5 · Clarity 4 · Craft 3 · Freshness 4 · Feasibility 3
What's great: thumbs up/down on every page; a comment is optional and stored separately
from the rating (pub.) — the rating alone still counts.
Use it for: `<Feedback>` at the foot of D03–D08, D10: Yes → inline "Thanks" (crossfade in
place, no toast); No → comment box expands under the buttons (Smart Animate height, base),
Send → "Thanks — the docs owner reads these weekly."
Avoid from it: emoji reactions; pop-up modals for the comment.

### Rive — state machines (idle · hover · pressed · selected)   score 18/25
URL: https://rive.app/docs/editor/state-machine/overview · https://rive.app/blog/introduction-to-listeners
Scores: Fit 4 · Clarity 3 · Craft 4 · Freshness 4 · Feasibility 3
What's great: every interactive part has explicit idle → hover → pressed → selected states
driven by pointer listeners (pub.). That is exactly the model for our diagram `<Part>`
buttons and maps cleanly onto Figma component variants.
Use it for: D03 `8d-steps`, D04 `genealogy-trace`, D07 `ncr-lifecycle` — each part is a
variant set (default / hover / selected / dimmed); genealogy `backward`/`forward` path
lights up node-by-node (stagger 40 ms, total ≤ slow).
Avoid from it: shipping Rive files — we build SVG + CSS with Signal tokens; Rive is the
mental model only.

### Motion.dev — Radix Tabs + ⌘K examples (sliding indicator)   score 18/25
URL: https://motion.dev/examples/react-radix-tabs · https://motion.dev/tutorials/react-command-palette
Scores: Fit 4 · Clarity 4 · Craft 4 · Freshness 4 · Feasibility 2 (library-specific)
What's great: the tab indicator travels between tabs via transform (not width), and the
panel height animates so content below doesn't jump (pub. example).
Use it for: `<RoleTabs>` on D03/D07 — indicator slides (base), panel crossfades (fast),
height eases (base). Figma: Smart Animate between tab variants.
Avoid from it: spring presets and overshoot.

---

## Screen map (which reference drives which screen's motion)

| Screen | Motion moment | Ref |
|---|---|---|
| D01 Docs home | skeleton show-delay/min-time; "Continue where you left off" card hover | Vercel |
| D02 Learn track | progress nodes/bars fill once on first view | Brilliant, Rive |
| D03 8D lesson | Term popover, Diagram part select, RoleTabs, TOC scroll-spy, Feedback | Emil, Rive, Motion.dev, NN/g, Mintlify |
| D04 Genealogy lesson | path trace, suspect-range drag + live counts, TryIt, Quiz | Rive, Vercel, Brilliant |
| D05 Quiz flow | select → check → right / wrong (no shake) → retry → end screen | Brilliant, Apple HIG |
| D06 Quick start | Done tick + progress bar "2 of 6 done", Start over | Apple HIG (restraint) |
| D07 What is Ruveqalabs | `ncr-lifecycle` parts, RoleTabs | Rive, Motion.dev |
| D08 Glossary | anchor jump + entry highlight, filter result fade | NN/g |
| D09 ⌘K search | overlay open/close, instant row highlight, no-results | Linear, Emil |
| D10 Planned module | none beyond shell (deliberately still) | Apple HIG |
| D11 Academy (P2) | path nodes, score bars | Brilliant |
| D12 Ask the docs (P2) | streaming, citation chips, "docs don't cover this" | Perplexity, Vercel |
| D13 Floor tablet | same motion; touch = tap, no hover states | Vercel (touch alt.) |
| D14 404 / offline | fade only; retry spinner with show-delay | Vercel |

Motion spec per component: see `motion-spec.md`.

Sources: [Vercel guidelines](https://vercel.com/design/guidelines) ·
[Linear invisible details](https://linear.app/now/invisible-details) ·
[Linear command menu](https://linear.app/changelog/2019-12-18-new-command-menu) ·
[Brilliant teaching](https://brilliant.org/resources/choosing-brilliant/how-brilliant-teaches-math/) ·
[Rive × Brilliant](https://rive.app/blog/how-brilliant-org-motivates-learners-with-rive-animations) ·
[Emil Kowalski origin-aware](https://emilkowal.ski/ui/origin-aware-animations) ·
[Apple HIG Motion](https://developer.apple.com/design/human-interface-guidelines/motion) ·
[Perplexity citations teardown](https://aiuxplayground.com/teardowns/perplexity/citations) ·
[NN/g TOC](https://nngroup.com/articles/table-of-contents) ·
[Mintlify feedback](https://mintlify.com/docs/optimize/feedback) ·
[Rive state machine](https://rive.app/docs/editor/state-machine/overview) ·
[Motion Radix tabs](https://motion.dev/examples/react-radix-tabs)
