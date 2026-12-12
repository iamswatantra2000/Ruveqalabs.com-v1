# Flows — ruveqalabs.com landing page

Owner: Arjun (UX Architect) · 2026-12-05 · status: draft from ② HUNT, to be refined in ③ BUILD after
inspiration.md. Patterns referenced are in hunt-arjun.md. Motion tokens are Signal's:
`fast 120ms`, `base 180ms`, `slow 240ms`, `ease-out cubic-bezier(0.2,0,0,1)` (entering/responding),
`ease-in cubic-bezier(0.4,0,1,1)` (leaving). "Trace" = the brief's line-draw, 200–400 ms ease-out.

---

## 1. Information architecture

Model: **one long scrolling page with a sticky top nav that jumps to anchors** (hub = the page,
spokes = anchors). Why: a single conversion (waitlist), a buyer who reads top to bottom once, and no
sub-pages in scope. The nav shows only 4 anchors so it stays a jump list, not a sitemap.

| # | Section | Anchor | Nav item | Screen id |
|---|---|---|---|---|
| 0 | Nav (sticky) | — | — | L00-nav |
| 1 | Hero + live NCR card + form | `#top` | logo | L01-hero |
| 2 | Proof strip (plant facts) | — | — | L02-proof |
| 3 | Problem: a day in the life | `#problem` | (in "How it works" group) | L03-problem |
| 4 | Defect's journey: today vs with us | `#how-it-works` | **How it works** | L04-journey |
| 5 | Flagship: 8D Copilot | `#product` | **Product** | L05-copilot |
| 6 | Closed loop + 7 modules | `#modules` | (Product, scroll-spy) | L06-loop |
| 7 | Principles / trust | `#security` | **Security** | L07-trust |
| 8 | Start where the plant is | `#start` | (Security, scroll-spy) | L08-start |
| 9 | Value per role | `#roles` | — | L09-roles |
| 10 | FAQ | `#faq` | **FAQ** | L10-faq |
| 11 | Final CTA (waitlist) | `#join` | CTA "Join the waitlist" | L11-final-cta |
| 12 | Footer | — | — | L12-footer |

Note: brief numbering lists Problem as 4 and Journey as 5 (with nav = 1); ids above are 0-based
from the nav. Sitemap:

- ruveqalabs.com (one page)
  - Nav: Product · How it works · Security · FAQ · [Join the waitlist]
  - Hero → Proof → Problem → Journey → Copilot → Loop → Trust → Start → Roles → FAQ → Final CTA → Footer
  - Footer: Privacy · Terms · Contact (mailto) · app sign-in link (exists in app, out of scope to design)

Scroll-spy: the nav item for the section currently ≥ 40 % in view gets the active indicator
(underline that slides between items). Sections without a nav item inherit the nearest item above
(Loop → Product, Start → Security). Hero/Proof/Problem: no item active.

Nav "Join the waitlist" CTA behaviour: scrolls to **the hero form if it is in view, else #join**, then
focuses the email field (focus is moved, not just scrolled, so keyboard users land in the field).

---

## 2. Core flows

### Flow A — Join the waitlist (hero or final CTA; identical component)

Reuses the live two-step pattern (`waitlist-form.tsx`) and the live API contract
(`/api/waitlist`: 201 created, 200 `already_joined`, 422 invalid, 429 rate limited, 5xx/502 failure).
Two steps because the API requires a role; the email step keeps the hero to "one field + one action".

Happy path
1. F-default → user clicks/tabs into email → **F-focus** (ring, placeholder stays `you@yourplant.com`)
2. F-focus → types → presses Enter or clicks "Join the waitlist" → client check passes → **F-role**
   (role chooser: 6 chips, "Last step: which is closest to your role?", Back link; focus → first chip)
3. F-role → taps a role (one tap sends) → **F-sending** (that chip shows spinner; group `aria-busy`;
   other chips disabled; Back disabled)
4. F-sending → 201 → **F-joined** ("You're on the list", place in line in Bitcount numeral, ticket ID
   in Plex Mono with copy button, "We'll email you when your plant can start."). Focus → the status
   block. Page event `rq:joined` flares the evidence line.

Failure / edge paths
- **F-invalid** (client): on blur after a change, or on submit, with a value that fails
  `name@domain.tld` → inline error under the field, icon + text "Enter an email like
  name@company.com." Empty submit → "Enter your work email to join." Error clears live once fixed.
  No error while still typing. Stays on email step.
- **F-already-joined** (200, `already_joined: true`): same layout as joined, title "You're already
  on the list", body "That email joined earlier, so it keeps its first place." Not an error: neutral
  /success styling, no red.
- **F-invalid-server** (422): back to email step with the server message, focus to field
  ("That email doesn't look right. Go back and check it.").
- **F-rate-limited** (429): stays on role step, form-level alert "Too many sign-ups from this network.
  Try again in an hour." Chips re-enabled; no auto-retry. Secondary link "Back" remains.
- **F-network-error** (fetch fails / 5xx / 502): stays on role step, form-level alert "We couldn't
  reach Ruveqalabs. Try again in a minute." Chips re-enabled; tapping a role again retries. Email kept.
- **Back** from role step → F-focus with email preserved.
- **Double submit**: chips disabled while sending; a second tap is ignored.
- **Both forms on one page**: after joining in the hero, the final CTA (L11) renders F-joined too
  (same state), so nobody is asked twice.

### Flow B — Navigate by anchor
1. L00-nav → click "How it works" → smooth scroll to `#how-it-works` (reduced motion: instant jump) →
   section heading receives focus (`tabindex=-1`) → URL hash updates, scroll-spy marks item active.
2. Edge: anchor target is inside a pinned scroll section → land at the section's first step, not
   mid-pin.
3. Edge: deep link `ruveqalabs.com/#faq` on load → logo intro is skipped/shortened, page opens at FAQ.

### Flow C — Mobile menu
1. L00-nav-mobile (390) → tap menu button (44×44, `aria-expanded=false`, label "Menu") → **L00-menu-open**
   (modal `<dialog>` top sheet: 4 anchors + full-width "Join the waitlist"; page behind inert)
2. Tap an anchor → menu closes → scroll to section → focus heading.
3. Tap "Join the waitlist" → menu closes → focus hero email (or #join).
4. Close paths: × button, Escape, tap scrim, browser back (hash-less). Focus returns to the menu
   button every time.
5. Edge: rotate / resize to ≥ 1024 while open → menu closes.

### Flow D — Read the story with reduced motion
1. `prefers-reduced-motion: reduce` → all pins and scrubs are off; every scroll-driven section
   renders as its **stacked static** variant (all steps visible, in order), entrances are fades only
   (`fast 120ms`), hero card renders its final state (no count-up, no streaming), logo intro skipped.

---

## 3. Screen / frame inventory (Figma)

Desktop frames: 1440 wide, dark mode, one frame per section (heights free). Mobile: 390 wide.
Light mode: hero only (variable mode switch), plus the whole page later if time allows.
States column uses default / empty / loading / error / success and section-specific states.

| id | screen | purpose | key components | states / frames |
|---|---|---|---|---|
| L00-nav | Nav (1440) | jump list + CTA | logo, 4 anchor links, active indicator, Button/primary | default (on hero, transparent) · scrolled (surface + hairline, compact) · active item ×4 · link hover · focus-visible |
| L00-nav-mobile | Nav (390) | same | logo, menu button, CTA hidden in sheet | default · scrolled |
| L00-menu-open | Mobile menu (390) | anchors on mobile | dialog sheet, links ≥ 48 px rows, CTA, close | closed · open · link pressed |
| L01-hero | Hero (1440 dark) | promise + capture | Funnel Display H1, sub, WaitlistForm, LiveNCRCard (KPI tiles in Bitcount, press-force chart, AI draft + citation chips) | card: playing (3 key moments) · rest · hover/tilt · reduced-motion final |
| L01-hero-light | Hero (1440 light) | proves variable modes | same | default |
| L01-hero-m | Hero (390) | mobile capture | stacked: H1, form, card (scaled, no tilt) | default · F-focus with keyboard up |
| L02-proof | Proof strip | plant facts, no fake logos | 4 fact items (IATF 16949 ready, read-only to MES, India region, Excel day one) | default |
| L03-problem | Day in the life | the pain, timeline 8:30 am → six weeks later | horizontal timeline, two-worlds split | step 1…N (Smart Animate pairs) · static stacked |
| L04-journey | Today vs with Ruveqalabs | before/after | sticky stage, step list with progress, toggle Today/With | today-step-n · with-step-n · static stacked |
| L04-journey-m | Journey (390) | same, no pin | stacked cards, segmented toggle | today · with |
| L05-copilot | 8D Copilot deep-dive | flagship walkthrough | sticky app frame + 7-step rail: trace → containment → good-vs-bad → change scan → similar cases → draft with citations → engineer approves | step 1…7 · static stacked |
| L05-copilot-m | Copilot (390) | same | swipeable step cards with step x/7 and prev/next | step 1 · step 7 |
| L06-loop | Closed loop | prevent→react→learn→prevent better | loop diagram, 7 module nodes, module detail | default · module hover/focus ×1 example · static |
| L07-trust | Principles | trust | 7 principle cards | default · card hover |
| L08-start | Start where the plant is | adoption path | 3-step path Excel/CSV → MES (Apriso) → ERP | default · traced |
| L09-roles | Value per role | 6 roles + "what they'd say" quote | role tabs or cards | role selected ×1 example · hover |
| L10-faq | FAQ | objections | accordion (8–10 items) | all closed · one open · item focus-visible |
| L10-faq-m | FAQ (390) | same | same | one open |
| L11-final-cta | Final CTA | second capture | H2, WaitlistForm | default · joined (mirrors hero) |
| L11-final-cta-m | Final CTA (390) | same | same | default |
| L12-footer | Footer | legal + contact | logo, links, India region note | default · link hover |
| F-default | WaitlistForm | — | input + Button/primary | default |
| F-focus | WaitlistForm | — | focus ring | focus |
| F-invalid | WaitlistForm | — | field error (icon + text) | error (empty) · error (malformed) |
| F-role | WaitlistForm | step 2 | 6 role chips, Back | default · chip hover · chip focus |
| F-sending | WaitlistForm | — | chip spinner, disabled group | loading |
| F-joined | WaitlistForm | — | status block, place numeral, ticket ID, copy | success · copied |
| F-already-joined | WaitlistForm | — | same, other copy | success (neutral) |
| F-network-error | WaitlistForm | — | form-level alert | error |
| F-rate-limited | WaitlistForm | — | form-level alert | error |

Count: 21 section frames + 9 form-state frames (form states built as one component with variants,
placed beside the hero frame). Brief's "7 states" = default, focus, invalid, sending, joined,
already joined, network error; rate limited and role step are added (API has them).

---

## 4. Interaction map (for Zara's prototype + GSAP build)

Figma column = how to show it in the prototype. Build column = how it ships. RM = reduced-motion fallback.

| # | From | Trigger | Target | Transition (Figma) | Duration / easing | Build note | RM fallback |
|---|---|---|---|---|---|---|---|
| 1 | L00-nav link | click | section anchor | Scroll to (animate) | 600 ms ease-out (scroll); heading focus | native smooth scroll + focus heading | instant jump |
| 2 | page | scroll past 24 px | L00-nav scrolled | Smart Animate default→scrolled (nav variant) | base 180 ms ease-out | IntersectionObserver on hero sentinel | instant swap |
| 3 | L00-nav active indicator | section enters 40 % | next nav item | Smart Animate indicator x/width | base 180 ms ease-out | scroll-spy | instant |
| 4 | L00-nav CTA | click | hero form or #join, email focused | Scroll to + overlay none | 600 ms ease-out | focus() after scroll | instant |
| 5 | menu button (390) | tap | L00-menu-open | Open overlay, Smart Animate from top (y −8 → 0, opacity) + scrim | slow 240 ms ease-out | `<dialog>.showModal()` | fade fast 120 ms |
| 6 | L00-menu-open | tap ×/scrim/Esc/link | close | Close overlay | base 180 ms ease-in | `dialog.close()`, focus → button | fade fast |
| 7 | F-default | click field | F-focus | Smart Animate (ring) | fast 120 ms ease-out | `:focus-visible` | same |
| 8 | F-focus | submit invalid / blur after change | F-invalid | Smart Animate (error row height 0→auto) | base 180 ms ease-out; no shake | `:user-invalid`, live region +500 ms | fade only |
| 9 | F-focus | submit valid | F-role | Smart Animate (email collapses to chip line, chips stagger in 30 ms) | slow 240 ms ease-out | focus first chip | crossfade fast |
| 10 | F-role | tap chip | F-sending | Change to (chip spinner) | fast 120 ms | `aria-busy` | same |
| 11 | F-sending | after delay 800 ms (proto) / 201 | F-joined | Smart Animate (form → status; numeral counts up) | slow 240 ms ease-out; count-up 400 ms | focus status; fire `rq:joined` → evidence-line trace 400 ms | no count-up, fade |
| 12 | F-sending | alt hotspot / 200 already | F-already-joined | Smart Animate | slow 240 ms | same | fade |
| 13 | F-sending | alt hotspot / fetch fail, 5xx | F-network-error | Smart Animate (alert in) | base 180 ms ease-out | `role="alert"` | fade |
| 14 | F-sending | alt hotspot / 429 | F-rate-limited | Smart Animate | base 180 ms | `role="alert"` | fade |
| 15 | F-role | click Back | F-focus (email kept) | Smart Animate reverse | base 180 ms ease-in | | crossfade |
| 16 | L01 live card | after load (after logo intro) | card key moments 1→2→3 | after-delay Smart Animate chain: KPI count-up → chart line traces, 529 red points appear → AI draft streams, chips land | count 600 ms; trace 400 ms ease-out; stream 30 ms/word cap 1.2 s; plays once | GSAP timeline, plays once, no loop | final state shown |
| 17 | L01 live card | hover / mouse move | tilt (±4° max) + citation chip highlight | Smart Animate hover variant (rotate approx. via 2 states) | base 180 ms ease-out; return slow 240 ms ease-in | pointer-fine only; no tilt on touch | no tilt; chip highlight only |
| 18 | citation chip | hover/focus | evidence tooltip (source row) | Overlay tooltip | base 180 ms | `popover` / tooltip | instant |
| 19 | generic cards (L07, L09) | hover/focus | lifted (border-strong, y −2) | Smart Animate hover | fast 120 ms ease-out | same for `:focus-visible` | border change only |
| 20 | L03-problem | scroll (step n enters) | step n+1 | Smart Animate state pairs (frame per step), triggered by scroll in proto via "after delay" or click | 400 ms trace ease-out | sticky + ScrollTrigger, no scrub on text | stacked static |
| 21 | L04-journey | scroll / toggle Today↔With | same step, other world | Smart Animate pair today-n ↔ with-n | slow 240 ms ease-out; line trace 300 ms | sticky stage ≤ 2 viewports; toggle also clickable (keyboard) | stacked static, toggle swaps instantly |
| 22 | L05-copilot | scroll / click step in rail | step n → n+1 (7 frames) | Smart Animate (app frame content morphs; rail indicator moves) | slow 240 ms ease-out; trace 400 ms | sticky ≤ 3 viewports; rail = real buttons; "Skip walkthrough" link | stacked static (7 panels) |
| 23 | L05-copilot-m | swipe / prev-next | step n±1 | Smart Animate slide | base 180 ms | no pin on mobile | no slide, swap |
| 24 | L06-loop | enters view | loop draws, modules land | Smart Animate pre→drawn | trace 400 ms + stagger 40 ms | once | drawn state |
| 25 | L06 module node | hover/focus/tap | module detail | Smart Animate / overlay | base 180 ms | | instant |
| 26 | L08-start | enters view | path traces Excel→MES→ERP | Smart Animate pre→traced | trace 400 ms ease-out | once | traced |
| 27 | L09 role tab | click / arrow keys | role panel | Smart Animate panel swap | base 180 ms | tabs pattern (arrow keys OK here) | instant |
| 28 | L10-faq item | click / Enter / Space | open | Smart Animate closed→open (height, chevron 180°) | base 180 ms ease-out; close fast 120 ms ease-in | `details/summary`, not exclusive | instant |
| 29 | section entrances | enters 15 % | in | Smart Animate (y 12 → 0, opacity) | base 180–240 ms ease-out, cap 250 ms for body copy | IntersectionObserver, once | fade fast 120 ms |
| 30 | page load | load | logo intro → hero | existing intro | existing | skip if hash or returning within session? (open) | skipped |

Scroll-driven sections are delivered as **Smart Animate state pairs**: one frame per step
(`L05-copilot / step-3`, `step-4` …) with identical layer names so Figma morphs them.

---

## 5. Accessibility plan

- Targets: ≥ 24×24 desktop, ≥ 44×44 mobile (menu button, chips, FAQ rows ≥ 48 px).
- Focus order: skip link "Skip to content" → logo → 4 nav links → nav CTA → hero H1 (not focusable) →
  email → submit → (role step: chips → Back) → live card citation chips → following sections in DOM
  order. Pinned sections keep DOM order = visual step order; rail buttons in step order.
- Focus-visible ring on every interactive element (Signal focus token), never removed.
- Never colour alone: errors = icon + text; out-of-spec chart points = red + shape marker + label
  "529 above 195 kN USL"; active nav = underline, not just colour; Iris only on AI items, plus "AI
  draft" label.
- Live regions: one polite region for form status; alerts for network/rate-limit errors.
- Motion: reduced-motion branch for every row above; no autoplay loop > 5 s (hero card plays once;
  any ambient background is static or has a pause control) to satisfy WCAG 2.2.2.
- Pinned sections: "Skip walkthrough" link before L05; keyboard can step with the rail; no scroll
  hijacking (native scroll speed).
- Mobile menu: native modal dialog, page inert, Escape closes, focus returns.
- Contrast: Leo checks text and the 4–8 % graphic layers (graphics must not sit behind body text
  enough to drop contrast).

## 6. Responsive plan

| Frame | Width | Changes |
|---|---|---|
| Desktop | 1440 (primary) | sticky pins, tilt, hover states, nav links visible |
| Tablet | 834 (spec note only, not drawn) | nav collapses to menu < 1024; pins kept ≥ 834 if height ≥ 700 |
| Mobile | 390 | no pins, no tilt; walkthroughs become swipeable/step cards; form full-width stacked (button under field); hero card below form, scaled; FAQ full width |

Mobile frames drawn: L00 (+menu), L01, L04, L05, L10, L11.

---

## Open questions (for Maya / Leo / Zara)
1. Role step on the landing: keep the live two-step (my recommendation) or a one-step inline role
   select? API needs a role either way.
2. Logo intro: play on every load (current site) or skip on deep links / repeat visits within a session?
3. L09-roles as tabs (one quote at a time) or a 3×2 grid (all visible, better for scanning)?
4. Hero card play: once after intro (my rec) or loop with a pause control?
