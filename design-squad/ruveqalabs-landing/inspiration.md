# Best-Of Board — ruveqalabs.com landing

Merged by the Director from hunt-maya.md, hunt-arjun.md, hunt-leo.md and hunt-zara.md (2026-12-05).
The references give us patterns and principles only. Nothing is copied: no logos, screenshots or brand assets from them go into the file.

## Chosen visual direction: A, "Traced to the line"
- One evidence line, the brand idea made visible. In the hero the BRK-220 press-force trace starts as two pale noise traces that settle into one cobalt line. The same line then runs through every section and ends in the root-cause sphere next to the final CTA. The logo tells this story, and the page repeats it.
- The drama comes from scale and one line: Funnel Display at 112/104, a dark canvas, hairlines and an engineering grid at 4%. It does not come from colour or gradients.
- From B (bento) we keep the S07 module grid and the S10 role cards. From C (spec sheet) we keep the annotated callouts in S06.
- Why A: it is the most distinctive, it stays inside Signal, and Maya's research found that engineers trust real IDs and numbers more than dashboards. B reads as a template, and C makes little impact in the first 3 seconds.

## Steal list (pattern → where it comes from → our section)
| Section | Steal | From |
|---|---|---|
| S01 Nav | 4 anchors with scroll-spy; the transparent bar turns into a raised, blurred bar after 72 px; on mobile the menu is a native modal top sheet | Linear, Vercel Ship, a native dialog pattern |
| S02 Hero | The real product as the hero (the NCR card in a working state); the headline blurs in word by word; one field and one action | Linear, Cursor, Attio |
| S02 Hero | The chart is the art: noise settles into a line, red appears only above the USL, and an event marker sits on the line | 21st.dev chart recorder, our brand idea |
| S02 Hero | A source label beside every AI claim (citation chip) | Hebbia, NN/g explainable AI |
| S03 Proof | Plant facts instead of a fake logo row | Instrumental, Maya's avoid list |
| S04 Problem | A timeline with clock times, and a "two worlds" split (MES / Quality) that never meet | Augury, Instrumental |
| S05 Journey | A side-by-side "today vs with" table, readable without animation and scroll-linked without pinning | Augury, Chrome scrollytelling |
| S06 Copilot | One pinned stage with a step rail you can click and a "Skip walkthrough" link; annotated callouts on the product UI | Apple product pages, Linear Method, direction C |
| S07 Loop | The loop draws on scroll and the 7 modules sit on it in a bento grid | Leo B, Zara |
| S08 Trust | Plain controls listed, with no badge wall | Harvey, Tulip |
| S09 Start | 3 stages with Excel on day one | Tulip |
| S10 Roles | A 3×2 card grid with a cursor spotlight; the content is visible without hover | Framer Spotlight, Aceternity |
| S11 FAQ | Questions ordered by objection; details/summary, and several can be open at once | Vercel FAQ, Chrome |
| S12 CTA | The same waitlist component, ending at the sphere; a calm success state | our live waitlist |

## Motion notes (full detail in motion-spec.md)
1. Every section is readable before any motion runs; motion only adds the arrival.
2. Three high-novelty moments only: the hero trace + AI stream, the S06 pinned walkthrough and the S07 loop draw. They are never next to each other.
3. The line is the motion: it traces left → right in 200–400 ms with signal-out easing (0.2, 0, 0, 1).
4. Words blur in on the hero; section titles rise from a line mask. AI text streams at 30 ms per word.
5. Hover adds light, not lift. Success is calm: no confetti and no count-up.
6. With reduced motion, everything appears in its finished state and transitions become 120 ms fades.

## Avoid list
- Fake customer logo rows, unsourced percentage outcomes and unlabelled testimonials.
- Sparkle icons, AI gradients, glowing orbs used as decoration, and violet anywhere except AI elements.
- Scroll-jacking or long scrubbed pins (only one pin, in S06, of 2–3 viewport heights).
- Count-up numbers, magnetic buttons, parallax on text and autoplay longer than 5 s without a pause.
- Bento-everything dashboards: they read as a 2026 template.
- Validation that fires while the user is still typing.

## Director rulings on the agents' open questions
| Question | Ruling | Why |
|---|---|---|
| Hero headline | "Every defect, traced to the line." | Maya and Leo agree. It is the tab 16 brand idea in 5 words; "solve every defect once" becomes the final CTA headline |
| Form steps | Keep 2 steps (email → role), giving 9 states | /api/waitlist needs a role; the live flow is already tested |
| Citation chip colour | Signal spec: bg-sunken, border-default, an accent marker and Plex Mono text. **Not Iris** | Signal §5 is binding. Iris is only on the AI chip and the draft block. Maya's "system · record · time" text format is kept |
| BRK-220 framing | Labelled "Example NCR" | We have no customers; it must not look like a named client |
| D4 cause line | Facts only, with no invented root cause | The brief gives no cause; the card shows the evidence and "needs engineer approval" |
| Evidence line behind text | Route around content; it can run behind headlines at 6% | Legibility (Leo) |
| Bitcount 96 px | Allowed for hero figures only (marketing ramp) | Same face, same job, larger stage |
| Display 400 ms exception | Approved for the hero words and hero card only | It is the one loud moment |
| Hero card | Plays once, then rests; tilt ±4° on fine pointers only | WCAG 2.2.2 |
| S06 prototype | Click-driven, with an optional After delay 1200 ms auto-advance | Users stay in control |
| Roles layout | 3×2 grid | Easy to scan, works on mobile as a stack |
| Pins | Only §6 pins; §4 and §5 are scroll-linked without pinning | Never three sticky sections in a row (Zara Q6) |
| Count-up | Dropped; numbers appear whole after the line that produces them | Calm, exact, not magic (Zara Q5) |
| Section bands | `bg-canvas` default; `bg-sunken` bands for S04 Problem, S08 Trust, S11 FAQ; S06 sits on `bg-surface` | Rhythm without boxes; the nav scrolled state uses `bg-raised` 90% + blur on any band (Zara Q3) |
