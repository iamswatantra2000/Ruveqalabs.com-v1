# Hunt — Arjun (UX Architect) — lens: interaction patterns

Date: 2026-12-05 · ~12 searches/fetches (WebSearch/WebFetch only, no browser) · kept 9 of 11 references (≥18/25).
Section ids match flows.md: `L00-nav` … `L12-footer` (0-based, see flows.md §1), `F-*` = waitlist form states.

Caveat: several landing-page details come from third-party teardowns (webtrends, saasframe), not the
companies themselves. They are noted as such; Zara/Leo should eyeball the live pages before relying on
the exact timings.

---

### Linear — "The Method" sticky chapters + minimal sticky nav   score 21/25
URL: https://webtrends.pages.dev/posts/linears-method-page-teardown · https://linear.app/now/behind-the-latest-design-refresh
Fit 4 · Clarity 5 · Craft 5 · Freshness 4 · Feasibility 3
What's great: each chapter is `position: sticky; top: 0; height: 100vh` for its scroll range, with
content scrolling inside one fixed 720 px column; supporting copy fades in (~600 ms) when its chapter
enters. The teardown's own critique is useful: 600 ms is too slow for fast scrollers; cap fades at
~250 ms when scroll velocity is high, so fast readers see sections already settled.
Use it for: L04-journey (today vs with Ruveqalabs, one sticky stage, steps change inside it),
L05-copilot (7 sticky steps).
Avoid from it: velocity-timed sections in the Figma prototype (cannot be shown; spec as note only);
any fade over 300 ms on body copy.

### Apple product pages — pinned scroll storytelling with a real reduced-motion variant   score 22/25
URL: https://webkit.org/blog/7551/responsive-design-for-motion/ · https://web.dev/learn/accessibility/motion
Fit 4 · Clarity 5 · Craft 5 · Freshness 4 · Feasibility 4
What's great: Apple ships a *designed* reduced-motion version, not just "animations off": the
scroll-tilting solar array becomes a still image, scaling and background video stop; the story still
reads top to bottom. Pinned sections are plain `position: sticky`; the static version is the default
and the scroll animation is opted into when motion is allowed.
Use it for: every scroll-driven section (L03, L04, L05, L06) gets a "stacked static" reduced-motion
frame showing all steps at once.
Avoid from it: scroll-scrubbed video, long pins (>2 viewports), hijacked scroll speed.

### Stripe — restraint: motion that never blocks reading   score 19/25
URL: https://webtrends.pages.dev/posts/stripe-website-design-analysis · https://stripe.com/blog/connect-front-end-experience
Fit 3 · Clarity 5 · Craft 5 · Freshness 3 · Feasibility 3
What's great: the hero motion is ambient (slow masked gradient, ~8 s loop) with no parallax and no
"scroll to see the magic" gate; product demos (Connect Express onboarding) are short self-playing
UI sequences built with the Web Animations API, i.e. real UI moving, not illustrations.
Use it for: L01-hero live card (self-plays once: KPI count-up → limit chart traces → AI draft streams →
citation chips land; then rests), L02-proof strip (no motion).
Avoid from it: the decorative gradient itself (Signal forbids decorative gradients beyond the
existing washes); bento walls of every product at once.

### Cursor — product-as-hero, small headlines, statement / framed-product rhythm   score 20/25
URL: https://www.saasframe.io/examples/cursor-landing-page · https://www.saasui.design/pattern/landing/cursor
Fit 4 · Clarity 4 · Craft 4 · Freshness 5 · Feasibility 3
What's great: one headline + one pill CTA above a wide interactive product frame; sections alternate
a short statement with a large framed product view; mockups use the real app UI where diff
red/green are the only strong hues — the same rule as ours (red only on real out-of-spec points).
Use it for: L01-hero layout, L05-copilot (framed app view per step), L06-loop.
Avoid from it: logo wall/testimonials (we have none and must not fake them); small regular-weight
headlines (Leo owns scale: we want editorial Funnel Display).

### Chrome Modern Web Guidance — validate input after interaction   score 23/25
URL: https://developer.chrome.com/docs/modern-web-guidance/guides/forms/validate-input-after-interaction
Fit 5 · Clarity 5 · Craft 4 · Freshness 5 · Feasibility 4
What's great: exact timing rules. No error while typing a partial `name@pl`; error appears on blur
after a change; once shown, it clears live as soon as the value is fixed; a failed submit marks every
field. Errors use text + icon, never colour alone. `aria-invalid="false"` at load; error id added to
`aria-describedby` only while invalid; one polite live region per page, blur errors announced after
~500 ms; on failed submit move focus to the field instead of announcing.
Use it for: F-invalid, F-focus, F-sending in L01-hero and L11-final-cta.
Avoid from it: nothing; it is a spec, not a look.

### Baymard — inline form validation research   score 21/25
URL: https://baymard.com/blog/inline-form-validation · https://baymard.com/guidelines/718-real-time-validation-of-user-input
Fit 4 · Clarity 5 · Craft 4 · Freshness 3 · Feasibility 5
What's great: "avoid premature validation"; remove the error the moment the field is corrected; a
positive inline state helps; inline validation does not replace a clear submit-time error.
Use it for: F-invalid (blur), F-default→F-valid tick (subtle, after blur), F-network-error (separate
form-level message, not a field error).
Avoid from it: green ticks on every keystroke.

### Chrome Modern Web Guidance — accordion (details/summary)   score 22/25
URL: https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/accordion
Fit 5 · Clarity 5 · Craft 4 · Freshness 5 · Feasibility 4
What's great: native `details/summary`; **not** exclusive (users compare answers; one-open-at-a-time
shifts content for magnifier users); open/close animates `block-size` with
`interpolate-size: allow-keywords` only inside `prefers-reduced-motion: no-preference`; closed
answers stay find-in-page searchable; no arrow-key handling; no headings inside `summary`.
Use it for: L10-faq.
Avoid from it: "Expand all" (8–10 FAQs do not need it).

### Native modal `<dialog>` mobile menu (W3C APG + practitioner guidance)   score 21/25
URL: https://www.w3.org/WAI/ARIA/apg/patterns/dialogmodal/ · https://developer.chrome.com/docs/modern-web-guidance/guides/ui-components/navigation-drawer · https://github.com/uswds/uswds/issues/3527
Fit 5 · Clarity 4 · Craft 3 · Freshness 4 · Feasibility 5
What's great: a full-screen mobile menu is a modal: `showModal()` makes the page inert, Escape
closes, focus returns to the trigger. USWDS's bug (dimmed but not inert, VoiceOver walked the page
behind) is the failure to avoid. No hand-rolled Tab trap.
Use it for: L00-menu-open.
Avoid from it: off-canvas drawers that slide from the side (a top sheet fits 6 links + CTA better).

### GSAP `gsap.matchMedia()` — reduced-motion branch   score 22/25
URL: https://gsap.com/docs/v3/GSAP/gsap.matchMedia/ · https://gsap.com/resources/a11y/
Fit 5 · Clarity 4 · Craft 4 · Freshness 4 · Feasibility 5
What's great: motion and reduced-motion are two branches of one `matchMedia`; the reduced branch drops
`pin` and `scrub` and only fades elements in; switching the OS setting reverts ScrollTriggers live,
no reload. Practitioner note: OS setting alone doesn't meet WCAG 2.2.2 for auto-playing motion > 5 s,
so ambient loops need a pause control or must stop.
Use it for: the motion spec handoff (every row of the interaction map has a reduced-motion column).
Avoid from it: n/a.

---

Dropped (< 18): Resend "lessons from a waitlist" (17: useful facts — single field, validate from day
one — but no UI to learn from); generic v0/Vercel waitlist template (15: inline success replaces form,
which we already do).

Baseline worth keeping (not scored, it is ours): the live ruveqalabs.com form is already a two-step
email → role chooser → joined/already-joined ticket (`frontend/src/features/waitlist/waitlist-form.tsx`),
and the API returns 422 invalid, 429 rate-limited, 200 `already_joined`, 201 created, 5xx/502. The
landing reuses that flow rather than inventing a new one.
