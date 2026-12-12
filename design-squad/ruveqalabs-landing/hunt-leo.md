# ② HUNT — Leo (Visual Lead): next-level visuals

Lens: award-level, dark-first premium B2B AI landing pages (2025–2026): editorial display type at huge scale, product UI as hero, data viz as art, bento grids, one accent, subtle grid/grain/contour, section rhythm.

**Method note.** 9 web searches + 5 page fetches (WebSearch/WebFetch only; no browser, per Director). WebFetch returns page text, not pixels, so layout and structure below are verified from the fetched pages and published design docs (Resend design.md, Awwwards entry data). Colour, texture and type judgements on Linear, Vercel, Anduril and Grafana come from those sites' published design write-ups plus my own knowledge of the sites, **not from screenshots taken this session**. Zara or the Director should screenshot the top 3 (Linear, Resend, Vercel) before BUILD to confirm the details I give.

Scores: Fit / Clarity / Craft / Freshness / Feasibility, each 1–5. Keep threshold 18/25.

---

## References (10 kept, all ≥ 18)

### 1. Linear — marketing home   score 22/25 (F4 C5 Cr5 Fr4 Fe4)
URL: https://linear.app
What's great: Near-black canvas, achromatic text ramp, one brand accent used only for interactive elements. Real product UI is the hero: the issue view, kanban and thread panel as crisp mockups, not illustrations. Feature blocks are numbered "Fig 0.1 / 0.2 / 0.3", which reads like an engineering document. The rhythm alternates a full-width manifesto statement with a row of three short feature cards, each with a mini UI preview.
Use it for: Hero (product card as the hero object), S06 flagship (numbered figures for the 7 Copilot steps), section rhythm across the page.
Avoid from it: Purple/indigo accent (Iris is AI-only for us), the generic "kanban" product shot, and the soft glows behind mockups.

### 2. Resend — brand + marketing site   score 21/25 (F4 C4 Cr5 Fr5 Fe3)
URL: https://resend.com/design.md (official brand doc) · https://resend.com
What's great: The brand doc says it outright: dark-first, and "accent colors communicate state, not style". That is Signal's "status is sacred" rule word for word. The display face is reserved for headlines and never used in UI. Mono is for code only. A fine noise texture gives the hero depth without colour.
Use it for: The type hierarchy (Funnel Display only for display; Inter for everything else; Plex Mono only for IDs and eyebrows), grain on the hero ground, and discipline about where colour appears.
Avoid from it: The serif display (ours is Funnel Display) and the glass-blur stacks. We keep at most one frosted surface, the hero card, as on the waitlist.

### 3. Vercel — marketing home   score 20/25 (F3 C4 Cr5 Fr4 Fe4)
URL: https://vercel.com
What's great: An engineering grid as the background system. Hairline columns run the full page height, small "+" crosses sit at the intersections, and sections snap to the grid, so the whole page feels drafted. Black canvas, white type, near-zero chroma.
Use it for: Our "engineering grid" graphic language at 4–8 % opacity (24 px cell, 12-col hairlines on 1440). The proof strip as grid cells divided by hairlines, not cards.
Avoid from it: The multi-colour hero gradient (forbidden in Signal), and ultra-low-contrast grey text.

### 4. Instrumental — manufacturing AI (category peer)   score 19/25 (F5 C4 Cr3 Fr3 Fe4)
URL: https://instrumental.com
What's great: Closest category peer: AI on assembly data for yield. One CTA ("Speak to an expert"). Proof is shown as big stat callouts ("14 days", "5.3X", "7X faster") tied to a named case. Product is split into two "engines" cards.
Use it for: The proof strip (numbers as proof, in Bitcount), and the idea of selling the outcome (yield, rating) instead of the software.
Avoid from it: The customer-logo wall (we have none, so we never fake one), the dated card grid, and the stock factory imagery.

### 5. Hexagon Nexus — Awwwards SOTD (smart manufacturing)   score 18/25 (F4 C3 Cr4 Fr3 Fe4)
URL: https://www.awwwards.com/sites/nexus (nexus.hexagon.com, by Parallax; SOTD 7.48, animation 8.0; GSAP + WebGL)
What's great: Proof that a manufacturing platform can win an award on storytelling. The logo transitions straight into the landing page. Text reveals with stroke detail and a horizontal shift. The page is a single scroll-driven narrative.
Use it for: The logo intro handing off into the hero (we already have the 3 s intro), the scroll-driven "defect's journey" (S05), and GSAP as the build path.
Avoid from it: WebGL blobs, wobble spheres and the two-colour teal palette. They are decoration with no evidence in them.

### 6. Anduril — corporate site   score 19/25 (F3 C5 Cr5 Fr3 Fe3)
URL: https://www.anduril.com (analysis: uiuxshowcase.com/industrial-design/anduril-defence-technology, fontsinuse.com/uses/32662)
What's great: Stark black and white with huge grotesk type. Colour appears only in product imagery. Industrial seriousness with no hype, which reads as "built by engineers".
Use it for: The giant hero headline (Funnel Display 112 px), copy restraint, and colour confined to the product card.
Avoid from it: Cinematic hero video and the militaristic tone.

### 7. Palantir IR — style reference   score 18/25 (F4 C4 Cr4 Fr3 Fe3)
URL: https://styles.refero.design/style/6bc3526f-0a25-4198-8a57-07872946988e
What's great: "Data-driven" dark: monochrome, high-contrast type on near-black, delicate borders and subtle geometric line patterns instead of colour. Same polarity and temperature as Signal graphite (#0A0806).
Use it for: Contour/line patterns at low opacity behind S08 Trust and S09 "Start where the plant is", plus hairline-only containers.
Avoid from it: Its academic coldness. We stay warm-graphite and plain-spoken.

### 8. Grafana — marketing site   score 18/25 (F4 C3 Cr3 Fr3 Fe5)
URL: https://grafana.com (design breakdown: webdesignhot.com/design.md/grafana)
What's great: Dashboard heritage: dark canvas, cool hairlines, 4–8 px panel radii, real time-series panels on the marketing page. Shows quality engineers something they already trust.
Use it for: Chart anatomy on the hero card (axis ticks in `fg-muted`, dashed USL, event markers).
Avoid from it: The multi-colour series palette. In Signal the measured series is `accent-bg`, limits and violations are `danger-solid`, context is `border-strong`, and nothing else.

### 9. SaaSFrame "AI page" collection — bento capability grids   score 18/25 (F4 C4 Cr3 Fr4 Fe3)
URL: https://www.saasframe.io/categories/ai-page
What's great: The common 2026 pattern for many capabilities: a bento grid on dark, where each tile carries a live micro-UI instead of an icon and a paragraph.
Use it for: S07 Closed loop (7 modules as bento tiles around the loop) and S10 Value per role.
Avoid from it: Template sameness (purple glows, sparkle icons, gradient borders). Bento collapses badly on mobile, so at 390 px it must become a single column.

### 10. 21st.dev "Chart Recorder" — streaming signal traces   score 18/25 (F4 C3 Cr3 Fr4 Fe4)
URL: https://21st.dev/@rmahammad/components/chart-recorder.md
What's great: The hero background is live, chart-recorder-style traces with event ring markers: data itself as the art.
Use it for: The BRK-220 press-force signal drawing left to right behind and through the hero, with an event marker at die change T-42 and red dots only above the 195 kN USL.
Avoid from it: Glow, neon pen trails and five lanes. We use one evidence line and two pale noise traces, which is our logo's own story.

Dropped (<18): Contra/Dribbble dark-AI concepts (Sova AI, Cortex, Nexus AI infra). They are pretty but fail Feasibility and Fit (indigo gradients, fake data). Framer/Aura templates fail on Freshness (template sameness).

---

## Visual directions (Signal tokens only)

All three use the same rules: dark-first (`bg-canvas` #0A0806 → `bg-surface` #0F0D0A → `bg-raised` #141210), one primary action per view (`accent-bg` #79A4FE with `fg-on-accent` #0F0D0A, 7.9:1), Funnel Display / Inter / IBM Plex Mono / Bitcount (hero numbers only), Iris only on the AI draft, red only on real out-of-spec points, radius 6/8/12/14, hairline borders, shadows only on overlays. Light mode is a variable-mode switch (`bg-canvas` #FDFAF6, `accent-bg` #3667DA, white on accent 5.0:1).
Key contrast on the dark canvas, computed: `fg-primary` 19.2:1 · `fg-secondary` 11.9:1 · `fg-muted` 7.8:1 · `accent-fg` 11.4:1 · `danger-solid` on surface 7.4:1. Graphic layers (`border-strong` 1.7:1) are decoration only and never carry information.

### A. "Traced to the line"   (recommended)
- **Mood:** exact · calm · inevitable. The brand idea, *every answer traced to the line*, becomes the page's single graphic through-line.
- **Layout:** An editorial 12-col grid on 1440 (content 1200, 120 margins) with the Vercel-style engineering grid at 4 % opacity. One continuous evidence line (1.5 px, `accent-bg`) starts in the hero signal and is drawn by scroll through every section. It underlines each section title, turns at section edges, passes through the defect's-journey steps, and ends in the root-cause sphere beside the final CTA. Sections are numbered like figures: eyebrow in Plex Mono `01 / THE PROBLEM` (Linear "Fig" idea, re-styled). Section spacing 160 px, statement rows alternate with 3-up rows.
- **Hero:** Left 6 columns: Funnel Display 112/104, -4.5 tracking, two lines ("Every defect, / traced to the line." or a copy variant), lead in Inter 20/30 `fg-secondary`, then the email field and "Join the waitlist" as one 44 px control group. Right 6 columns: the live NCR-MNS-2026-014 card on `bg-surface` with a `border-default` hairline, radius 12, and a soft cobalt wash behind it (the waitlist's accent wash, no other gradient). Inside the card: Bitcount KPI tiles **1,246** suspect parts · **529** above USL · **14** returned; the press-force chart; an Iris "AI draft" block with Plex Mono citation chips (`ST20`, `T-42`, `OP29`).
- **BRK-220 signal use:** The press-force trace is the hero's art, not just a chart. It runs full-bleed behind the headline at 6 % opacity as two pale noise traces. In the card those traces settle into one crisp `accent-bg` measured line. The dashed `danger-solid` 195 kN USL sits on it. Red filled dots appear only on points above USL from 20 Nov 21:55, and a dotted `accent-fg` event marker reads "Die T-42". Load order: noise fades in, the line draws left to right in 400 ms `ease-out`, red dots pop at 120 ms each. Then the same line leaves the card's right edge and becomes the page's evidence line.
- **Built from:** Linear (product UI as hero, numbered figures, rhythm), Vercel (engineering grid, hairline structure), 21st.dev chart recorder (data as art, event markers), Resend (grain, state-not-style colour).

### B. "Control room"
- **Mood:** dense · live · operational. For the quality head who wants to see the system working.
- **Layout:** Bento-first. Almost every section is a grid of `bg-surface` tiles with live micro-UIs (SPC drift sparkline, genealogy tree, Ask-the-MES query block in `code`, shift-handover summary). Hairline gaps of 8 px, radius 12. The engineering grid is visible at 8 %. Sections are shorter (112 px), and the page feels like a dashboard you scroll.
- **Hero:** A centred Funnel Display 88/88 headline over a single wide (1200 px) composite of the 8D workspace (rail + NCR + evidence panel), cropped at the bottom so it "continues" below the fold. Waitlist field centred above it.
- **BRK-220 signal use:** It is one tile among many: a large 2×2 bento tile with the force chart and a Bitcount **529** beside it. The signal is a data point, not the story.
- **Built from:** SaaSFrame bento AI pages, Grafana (panel anatomy), Instrumental (stat callouts).
- **Risk:** It reads as "another dashboard SaaS". The brand idea gets diluted, it is weak at 390 px, and it is close to the template look we're told to avoid.

### C. "Spec sheet"
- **Mood:** rigorous · quiet · archival. It reads like an IATF control plan or an 8D report done beautifully.
- **Layout:** Document metaphor: wide margins, numbered figures and tables, Plex Mono annotations, and leader lines pointing into the product UI with callouts ("Containment range: serials 0418–1663"). Dark canvas with one or two inverted `light`-mode "paper" sections (S05 journey, S08 principles) using the Light variable mode, so the page breathes.
- **Hero:** Text-led and asymmetric. A huge Funnel Display headline across 9 columns. Below it the press-force chart runs the full 1200 width as an annotated "Figure 1", with callouts for USL, die change and first defect at 21:55, and the email field under the figure caption.
- **BRK-220 signal use:** The press-force chart is a printed exhibit: static and annotated first, then animated on scroll (line draws, annotations type in).
- **Built from:** Linear's figure numbering, Palantir IR (delicate borders, geometric lines), Anduril (type-led restraint).
- **Risk:** Lowest "wow" in the first 3 s. The light sections dilute the dark-first brief. Hardest to make feel "next level" rather than "nice PDF".

### Recommendation: A, "Traced to the line"
- It is the brand idea made visible. The logo's own story (noise traces settle into one evidence line that ends in the root-cause sphere) becomes the page's structure, so the logo intro hands off naturally into the hero line (the Nexus logo-to-page lesson) and the page ends where the logo ends: at the sphere.
- It is the most distinctive. B is the 2026 template look and C under-delivers on "next level". A keeps Signal's restraint (one accent, status sacred, Iris AI-only) and gets its drama from scale (112 px type) and the one animated line, not from colour or gradients.
- It is buildable: one SVG path plus GSAP ScrollTrigger `drawSVG`-style stroke animation, real BRK-220 data, and a reduced-motion fallback where the line is simply present and sections fade.
- It borrows the best of the others where they fit: B's bento for S07 (7 modules on the loop) and S10 (roles), and C's annotated callouts for S06 (8D Copilot steps).
- Please confirm with Maya's research that quality heads respond to the "evidence" story over the "dashboard" story before locking.

### Open questions
1. Hero headline copy: brand line "Every answer, traced to the line." vs outcome line "Every defect solved once." This affects line breaks at 112 px.
2. May the evidence line pass behind text blocks (at 6 %), or must it always route around content? Routing around is safer for legibility; I propose routing around.
3. Bitcount at 96 px (`type/marketing/signal-hero`) is a marketing extension above Signal's 48 px `signal-numeral`. Is that acceptable to the Signal owner, given it is used for figures only?
