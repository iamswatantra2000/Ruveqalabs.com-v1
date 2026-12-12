
## v2 landing (2026-12-06)
- Bound-variable paints ignore paint opacity in renders: use solid tokens or gradients for glass tints.
- Footer watermark: use WIDTH_AND_HEIGHT text and let it bleed off the bottom; FILL width makes it wrap.
- Figma AI image credits ran out; canvas + headless Chrome art is a good fallback and stays on-brand.
- `overlayPositionType` is read-only in the Plugin API; set the overlay position by hand in Figma if needed.
- Instances that won't shrink (fixed inner widths) reflow cleanly once a clone is detached.
- Code build: Tailwind v4 utilities lose to unlayered CSS. Put page CSS in `@layer components`.
- Column flex with items-center sizes children to max-content. Give wide children `w-full min-w-0`, or they overflow on phones.
- Headless Chrome has a minimum window width of about 500 px. Check 390 px in the in-app browser's viewport emulation instead.
- SplitText wraps words in their own boxes, which breaks `background-clip: text` gradients. Animate the gradient line as one piece.
- Matching Figma gradients by their first stop colour also hit the footer watermark (same #FDFAF6 start). Match by node name or id, or check the stop count, before restyling in bulk.
- A text line with a mixed fill (H1 with a gradient segment) returns `figma.mixed` for fills, so a findAll on `fills` misses it. Use getStyledTextSegments + setRangeFillStyleIdAsync.
