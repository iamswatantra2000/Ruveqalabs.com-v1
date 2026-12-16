# Learnings · Quality Intelligence dashboard

- In the Figma plugin API, `{...paint, opacity}` on a variable-bound paint dropped the opacity;
  a JSON clone, then setting `opacity`, kept it.
- `resize()` after `createAutoLayout()` turns hug into fixed: set `primaryAxisSizingMode = 'AUTO'`
  after resizing, or chips and buttons stop hugging their labels.
- A bound paint created with a black fallback colour can render black until refreshed; give the
  fallback a real value.
- A dotted gradient is one vector of dots under an alpha-only radial mask: the mask needs no colour
  token, the dots stay token-bound, and dark mode works for free.
- Skeletons on `bg/sunken` disappear in dark (sunken is darker than surface there); use
  `border/subtle` for skeletons.
- Binding every colour to one Light/Dark collection made the dark set a clone + one mode switch,
  and a 0-unbound audit across 14 frames is cheap to run.

## Build (14 Dec)
- A custom property that uses another variable (`--dots: radial-gradient(var(--dot) …)`) resolves
  on the element that declares it. Declared on `.pt-stage` with `--dot` set only on `::before`,
  it became invalid and `background-image` was `none`. Build the gradient where the variable lives.
- React only animates a `<ViewTransition>` that has no inserted or removed DOM node above it.
  Between route groups (portal → 8D app) the whole layout swaps, so page-level wrappers never
  fired. Fix: also wrap each group layout, outside any DOM node.
- An element with `display: contents` has no box, so it can't be snapshotted for a view
  transition. The device gate wrapper was `contents`; making it `block` changed nothing visually
  (the body is a block) and let the layout transition run.
- A hidden Browser pane only paints when a screenshot is taken, so screenshots catch entry
  animations half-played. Check `document.getAnimations()` for state, not the picture.
- `::view-transition-*` pseudo-elements hang off `<html>`, so variables defined on a page wrapper
  (`.pt { --pt-ease }`) are undefined there and the whole `animation` shorthand is dropped. Use
  literal values (or `:root` variables) in view-transition rules.
- Prettier isn't set up in this repo; running it reformatted whole files (400 lines of noise).
  Edit in the file's own style and don't run a formatter the repo doesn't use.
- Demo data has to agree across steps: a first draft listed a shift as a possible range in Contain
  and ruled the same shift out in Find cause. Check the numbers through the whole flow, not per screen.
- Read limits from config before writing them in a mockup (import is 50 MB, not the 200 first drawn).
- Walk the flow on a copy, not the demo database: the Mac's backend also serves the live site. Copy
  the database, run the API on another port with `LLM_PROVIDER=fake`, and drive it with Playwright.
- Removing navigation can strand pages that aren't in the design (Imports had no way back). List
  every page the old shell wrapped before dropping it.

## Step bar redesign (16 Dec)
- Restyling a standard pattern isn't a redesign. Start from what the component could tell the user,
  then style it, and show it in a real screen from the first round.
- Nodes cloned from a dark board into a light frame can keep dark paints. Clone from the board in the
  same theme, then check the picture.
- `.pt-rise` leaves a stacking context behind, so a tooltip inside one section sits under the next.
  Give the section that owns the tooltip `position: relative; z-index: 1`.
- `grid-template-columns: 0fr → 1fr` animates a label open to its natural width with no measuring.
