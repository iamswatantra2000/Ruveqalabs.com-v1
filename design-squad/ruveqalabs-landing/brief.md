# Brief: Ruveqalabs — marketing landing page (ruveqalabs.com)

**Figma file:** https://www.figma.com/design/XTW1yitlTpAoDUQXqKsReg
**Date:** 2026-12-05

## His thoughts (as written)
> we are done with creating the waitlist page for now. its time to create the landing page. but before that we have to design the landing page on figma. use you squad and design some next level, brilliant, hi-fi and modern design with full animation, transition and all. use /ruveqalabs-signal-design-system for everything and we already have the full end to end information artifact with 16 tabs. use as for your reference

## What we understood
- "next level, brilliant, modern" → award-grade marketing site, editorial scale type (Funnel Display), product-as-hero (real UI, real BRK-220 data), restraint: black, paper and one accent (Cobalt).
- "full animation, transition and all" → every section has a defined entrance, scroll and hover motion, shown in Figma as Smart Animate prototype states plus a motion spec (timings, easing) the build can follow with GSAP.
- "Signal for everything" → Signal tokens, 4 typefaces with fixed jobs, logo files only, Iris only on AI elements, status colours only for quality status, no decorative gradients except the logo's own shading and soft accent washes already on the waitlist.

## Product (from the 16-tab doc)
- What it is: Ruveqalabs, an AI quality analyst that sits beside the MES. One data layer from MES data + quality documents, seven sub-products: 8D/CAPA Copilot (flagship), SPC Drift Early Warning, Traceability Q&A (Ask the MES), Downtime & OEE Analyzer, Supplier Quality Scorecard, PFMEA Gap Finder, AI Shift Handover.
- Brand idea (tab 16): **Every answer, traced to the line.** Noise settles into one evidence line that ends in the root cause.
- Purpose (tab 02): connect production data to quality decisions, so every defect is understood quickly, fixed once, never repeated. North star: *every defect solved once.*
- Positioning: "the quality engineer's AI analyst: it reads your MES and past 8Ds, finds the root cause with evidence, and makes sure the lesson reaches every line." Sold as protection of the supplier's OEM rating, not as software.
- Audience: Tier-2/3 automotive & engineering suppliers (200–2,000 people) in Manesar, Pune, Chennai; IATF 16949. Buyer = quality head / plant head / owner; daily user = quality engineer.
- Canonical case: BRK-220 bracket, NCR-MNS-2026-014, Line 3, ST20 press, die T-42, 1,246 suspect parts, 529 above the 195 kN USL, 14 returned, defects start 20 Nov 21:55, inspector OP29.
- Platform: web, desktop-first 1440 px, plus mobile 390 px.

## Scope — sections of the one page
1. Nav (logo, Product, How it works, Security, FAQ, primary CTA "Join the waitlist"); scrolled state; mobile menu.
2. Hero: Funnel Display headline, one email field + one primary action, live product card (NCR-MNS-2026-014: KPI tiles in Bitcount, the press-force limit chart, an AI draft with citation chips).
3. Proof strip: plant facts instead of fake logos (IATF 16949 ready, read-only to MES, India region, Excel on day one).
4. Problem: "A day in the life" — the 8:30 am complaint to "six weeks later" timeline (today), the two worlds that never connect.
5. The defect's journey: today vs with Ruveqalabs, step by step (scroll-driven).
6. Flagship: 8D Copilot deep-dive — genealogy trace → containment range → good-vs-bad → change scan → similar cases → draft with citations → engineer approves.
7. The closed loop: prevent → react → learn → prevent better; 7 modules placed on the loop.
8. Principles / trust: evidence before opinion, math by code words by AI, humans decide, read-only, row-level security, no training on your data, India region / private / on-prem.
9. Start where the plant is: Excel/CSV day one → MES connectors (Apriso) → ERP.
10. Value per role (QE, quality head, supervisor, maintenance, plant head, owner) with their quote.
11. FAQ.
12. Final CTA (waitlist) + footer.
- Added by squad: waitlist form states (default, focus, invalid, sending, joined, already joined, network error); nav scrolled; mobile menu open; section hover states; reduced-motion notes.
- Out of scope: pricing (price points open after pilots), blog, sign-in page (exists in app).

## Look and feel
- Signal (design-system/signal), Cobalt brand A. Dark-first page (brand tab 16: "a dark-first landing page"), light mode delivered by switching variable mode.
- Type: Funnel Display (display/titles), Inter (UI/body), IBM Plex Mono (IDs), Bitcount Grid Double (hero numbers only).
- Graphic language: engineering grid, the signal (real press-force data vs limit), the trace (part-to-cause path), contours, at 4–8% opacity. Red only on real out-of-spec points.
- Motion: lines trace left→right 200–400 ms with Signal easing; logo intro is the only logo motion; reduced motion = fades only.
- Voice: short, plain, plant words, numbers not adjectives. No emoji, no exclamation marks, no hype.
- Baseline: live waitlist page (light, airy, frosted card, cobalt washes, rings, GSAP entrance).

## Assumptions
- One long scrolling page, desktop 1440 + mobile 390; the waitlist stays the single conversion action (no demo booking yet).
- No customer logos or testimonials exist yet → use plant facts and role quotes framed as "what they'd say", never fake customers.
- Figma file created in the user's drafts.

## Definition of Done
- [ ] Best-Of Board (inspiration.md) with a steal list for every section
- [ ] All 12 sections hi-fi at 1440 (dark) + key sections at 390, light mode via variables
- [ ] Waitlist form: all 7 states
- [ ] Signal variables (light + dark), text styles, components with variants
- [ ] Clickable prototype: scroll/section nav, hero form flow (all states), card hover/tilt, mobile menu, with Smart Animate
- [ ] Motion spec per section (trigger, duration, easing) for the GSAP build
- [ ] Every rubric item ≥ 4 or listed as a known limitation
- [ ] Handoff: file link, prototype links, decisions, retro

## Rescope v2 (2026-12-06, his words)
> i dont need the landing page for waitlist. i need the actual real landing page. jsut create images, use those images, apply animations, use less content but valuable content / dont make too long landing page. create navbar, main body of landing page with lots of interactive components and a beautiful footer.
> use gradients, glass, use quality components, but make sure the website should looks modern + 2026 new gen + professional too

- v1 (waitlist landing, 12 sections) is archived on its own pages.
- v2 = a real product landing page. Short: glass nav → hero with art → interactive product tabs → bento of interactive cards → CTA band → rich footer.
- Primary action: "Book a demo" (assumption; no waitlist form). Secondary: "See it work".
- Gradients and glass are allowed (his call, overrides Signal's "no decorative gradients"); colours stay in the Signal cobalt/iris/graphite ramps.
- Images: Figma AI credits are exhausted until 23 Dec, so the art is rendered in code (art/hero.png, orb.png, cta.png) in brand colours.
