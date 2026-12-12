# Elevate: making the build better than the design

Figma shows how the product looks at fixed sizes with fixed data. Code has to handle
everything else. Improve these **without changing the approved look**. Anything that
would change the look is written as a suggestion for Swatantra (and the design squad),
not made.

## Motion and feel
- Real transitions from the prototype, plus what Figma can't show: hover and press
  feedback, focus rings, skeleton-to-content fades, optimistic updates, toast enter/exit.
- 150–300 ms, ease-out on enter; shared-element transitions with `layoutId`.
- `prefers-reduced-motion` turns movement into simple fades.

## Responsive
- Design for the Figma size first, then check 360, 768, 1024 and 1440 wide.
- Use fluid type and spacing only where the design system allows it; containers with
  max widths; tables become cards or scroll on small screens; navigation collapses sensibly.

## Accessibility
- axe-core: no serious or critical issues.
- Every flow can be completed with the keyboard alone; logical focus order; focus is
  trapped in dialogs and returned after close.
- Labels on every input, alt text on meaningful images, status messages announced
  (`aria-live`), contrast ≥ 4.5:1 for text.

## Robust content
- Long names, large numbers, empty lists, slow and failed loads, 200% zoom.
- Number, currency and date formatting with `Intl` in the brief's locale.

## Real input behaviour
- Correct input types and `inputMode`, autocomplete attributes, inline validation on
  blur, the submit button shows loading and prevents double submission.

## Performance
- Production build; fonts with `next/font` (no layout shift); images sized and lazy-loaded;
  route-level code splitting; no huge dependencies for small jobs.
- Target: Lighthouse performance ≥ 90 and CLS < 0.1 on the main screens, when Lighthouse
  can run.

## Theme
- Dark mode from the Figma variable modes, a toggle, and the system preference by default.

## Report
List every improvement in the handoff under "Elevated", and every design suggestion
under "Suggestions for the design squad".
