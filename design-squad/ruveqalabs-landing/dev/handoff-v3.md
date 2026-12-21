# Hand-off · Landing v3 (approved 21 Dec 2026)

From: Designers team (Maya, Leo, Zara) · To: Developers team (Naina, Ravi)

**Figma** (file `XTW1yitlTpAoDUQXqKsReg`, page "🖥 Landing v2 — Desktop"):
- Desktop 1440: https://www.figma.com/design/XTW1yitlTpAoDUQXqKsReg?node-id=128-416
- Mobile 390: https://www.figma.com/design/XTW1yitlTpAoDUQXqKsReg?node-id=136-521

**Done means:** `/` matches both frames at 1440 and 390 (and reads well at 768 and 1024). It's dark only (the light version is deferred). `make web-check` passes. There is no hard-coded colour: every colour comes from a Signal token or from the existing `landing.css` glass and glyph rules. Every animation stops under `prefers-reduced-motion`. A fidelity check against Figma has been done by Zara.

## Rules
- Signal (`design-system/signal`) is never edited. Use semantic tokens only. Brand gradient tokens are for marketing only; the AI tint (Iris) is for AI only.
- Type: Funnel Display for headings, Bitcount for KPI numbers and clock times, Plex Mono for IDs.
- Honesty: BRK-220 is always labelled "Example NCR". "Minutes" is labelled a pilot target. "36 minutes" is "on the example data". Show no numbers that aren't in Figma.
- Keep the copy in `features/landing/content.ts`; take the text from Figma word for word.

## Section order (top to bottom)
| # | Figma section | Build from | Notes |
|---|---|---|---|
| 01 | Hero | `hero.tsx` (rewrite) | Centered 112 px headline (desktop), 50 px (mobile); line 2 uses the brand gradient text. hero.jpg grayscale with a cobalt→iris colour tint. The evidence stage has the camera window (hero-mill.jpg, detection box, scan line), the 529 KPI float with sparkline, the genealogy float, the AI D4 card and the "Approved" toast. **The evidence line** is a glowing SVG path from the defect dot to the cards, running down into section 02. The glass trust strip becomes 2×2 on mobile. |
| 02 | Product console | `product-tabs.tsx` + new console | Glass tabs (they swipe on mobile). A 1200 px console: sidebar, 8D ladder, SPC press-force chart (USL dashed, die T-42 marker), suspect range, AI D4 draft with citations, Edit / "Accept and sign". There are 3 callouts on desktop; they become a list on mobile. |
| 03 | Quality suite bento | `sections.tsx` `ProductSection` | Mini-UIs inside the cards: the NCR card's D1–D5 stack, the Traceability Q&A chat, the SPC drift chart. Status chips: NCRs = Pilot; Q&A and SPC = Preview. "Coming next" is a row of 4 quiet chips. |
| 03b | Quality agent promo | new | One card: the **Tracer mark** (reuse `features/ask/tracer.tsx`, `size="large"`, which turns once as it scrolls in), the chip "New · Quality agent · Preview", "Meet your Quality agent.", one line of description, and a **"Watch the agent"** play button that opens the video in the existing `video-dialog.tsx` pattern. **The video doesn't exist yet: hide the button until a `src` is set in content.ts.** |
| 04 | One NCR story | `HowSection` | A rail with Bitcount clock times 21:55 / 21:58 / 22:06 / 22:31; the rail glow fills on scroll. Vertical on mobile. |
| 05 | Before / with | new | Spreadsheet chaos card ("Days") vs a gradient-border card with a mini console ("Minutes", pilot target). |
| 06 | Orbit and security | `SourcesSection` + `WhySection` | The orb.jpg core, 2 rings, 7 glass source pills (they wrap under the orb on mobile), then 3 security pillars. |
| 07 | FAQ | `FaqSection` | Sticky header on the left on desktop. Accordion, first item open. |
| 08 | CTA | `CtaSection` + `access-form.tsx` | cta.jpg floor feathered to the left. Glass form (email, role, "Book my demo") and a "What happens next" note: **the "1 working day" reply time is a placeholder; confirm it with Swatantra.** |
| 09 | Footer | `Footer` | Link columns plus the giant fading "Ruveqalabs" wordmark. The Products column now lists Quality agent. |

**Removed:** the Solutions card grid (it stays in the nav and footer) and the "Docs coming soon" section (`DocsSection`).

## Motion (keep it calm)
- The evidence line draws in once on load (about 1.2 s, ease-out); after that only the scan line moves, slowly.
- Floats and cards fade up 12 px as they enter the viewport, 60 ms apart.
- The story rail fills with scroll.
- The Tracer turns once as it enters. There are no loops anywhere else.
- Every one of these is off under reduced motion.

## Assets
`frontend/public/landing/` already has hero.jpg, hero-mill.jpg, hero-line.jpg, cta.jpg, orb.jpg, teaser.mp4 and teaser-poster.jpg. Nothing new is needed.

## Open (not blocking)
- The reply time and the agent video (above).
- The SPC drift "Preview" label holds only once `feat/any-plant` merges.
