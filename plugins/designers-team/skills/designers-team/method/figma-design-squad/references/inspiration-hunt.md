# Inspiration hunt: how the squad finds and uses the best designs

Goal: for every screen and flow in brief.md, find how the best products in the world
already solve it, then combine the strongest parts into something better than any one
of them. Time-box: about 10 searches per agent.

## Where to look

| Lens | Good sources |
|---|---|
| Real product UX and flows (Maya, Arjun) | Mobbin, Page Flows, Refero, UXArchive-style flow libraries; the products' own sites and help docs; Baymard Institute (e-commerce/forms UX research); Nielsen Norman Group articles; Apple Human Interface Guidelines; Material Design 3 |
| Next-level visuals (Leo) | Awwwards, Godly, Land-book, Lapa Ninja, SaaS Landing Page galleries, Dribbble and Behance (for direction only: many shots are not real, usable products), Figma Community, design-system sites of top companies |
| Motion and micro-interactions (Zara) | Dribbble/Behance motion shots, Awwwards "interaction" picks, product changelogs and launch videos, Rive/LottieFiles galleries |
| Trends (Leo, Maya) | "UI design trends 2026", "best <category> app design 2026", design newsletters and annual reviews |

Some galleries need a login or block fetching. If WebFetch cannot read a page, open it
in the browser (Claude in Chrome first). If it is still blocked, move on and use another
source; do not try to get round the block.

## Search recipes

Replace the angle brackets:
- `best <product category> app UX 2026`
- `<category> onboarding flow examples`
- `<screen type, e.g. checkout / dashboard / settings> UI design inspiration`
- `<competitor> app redesign case study`
- `<pattern, e.g. empty state / multi-step form / data table> best practices`
- `awwwards <category>` · `site:mobbin.com <category>` · `site:dribbble.com <category> app`

## Look at the real visuals

Text snippets can't show whether a design is great. For the 3–5 strongest references
per lens, open them in the browser and take screenshots. Note the specific details:
spacing rhythm, type scale, how the primary action is placed, how states look, how
motion explains things.

## Score every reference

Score each one 1–5 on:
1. **Fit**: solves our users' job on our platform.
2. **Clarity**: the primary action and hierarchy are obvious.
3. **Craft**: visual polish, consistency, detail.
4. **Freshness**: feels current (2025–2026), not dated.
5. **Feasibility**: buildable with real data and a real component system.

Keep references that score ≥ 18/25. Drop the dribbble-only fantasy shots that fail
Feasibility, however pretty they are.

## Write up each reference like this

```
### <Product> — <screen/flow>   score 21/25
URL: …
What's great: <specific, observable detail, not "clean design">
Use it for: S04-checkout (the sticky total + single CTA), S07-empty-orders
Avoid from it: <anything we should not copy>
```

## Build the Best-Of Board (Director)

From all four agents' finds, write `inspiration.md`:

1. **Steal list**, one row per screen/flow:
   `S04-checkout | sticky summary (Product A) + inline address validation (Product B) + one-tap pay sheet (Product C) | why this combination`
2. **Visual direction**: Leo's 2–3 directions, each tied to its best visual references;
   pick one using the brief's feeling words, with rationale.
3. **Motion notes**: transitions and micro-interactions to use, with the reference for each.
4. **Avoid list**: dated or harmful patterns we saw.

## Originality rule

Take the pattern and the principle, never the exact design. Recombine, re-style with
our own tokens, and write our own copy. Never reuse a reference's logo, brand name,
illustrations, photos or distinctive artwork. The finished design must look like its
own product, not a clone of any one reference.
