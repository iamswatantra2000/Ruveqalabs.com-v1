# Fidelity: landing v2 code vs Figma (2026-12-06)

| Screen | Reference | Result | Notes |
|---|---|---|---|
| Desktop 1440 · hero | figma/desktop-1440.png | Pass (side by side) | Intended changes: cobalt-led headline gradient, "Above USL" next to 529, nav CTA is a ghost button while the hero CTA is visible, "See it work 0:40" opens the video |
| Desktop 1440 · product tabs | same | Pass | All 4 tabs have real content. The card is vertically centred like in Figma |
| Desktop 1440 · bento | same | Pass | Feature icons are lock / building-2 / file-up instead of 3 shields. The Ask demo works |
| Desktop 1440 · CTA + footer | same | Pass | No pulse dot. The wordmark bleeds off the bottom like in Figma |
| Mobile 390 | figma/mobile-390.png, mobile-menu.png | Pass (checked in the in-app browser at 390×844) | No horizontal overflow. Menu sheet, tabs scroller and Ask demo all checked |

Screenshots were compared side by side, not with a pixel-diff tool. Captures are in app/.
Checks: `npm run check` passes (types, lint, raw-colour rule, production build). The production build blocks the route twice: the proxy redirects it (307 → "/"), and with the proxy off the route returns 404.
