# Design principles and system defaults

## Principles
1. **Evidence over assertion.** Every AI output links to the MES data behind it.
2. **Human decides, AI drafts.** Confirm before writes; everything undoable and logged.
3. **Calm density.** Industrial users want data. Use tables, small multiples, tight
   but consistent spacing; hierarchy through type weight and grey levels, not boxes.
4. **One primary action per view.** Everything else is secondary or in a menu.
5. **Status is sacred.** Semantic colours only for quality status. Pair colour with icon + text.
6. **Floor-proof.** Tablet targets ≥ 44 px, high contrast, works in glare, minimal typing
   (pickers, scanning, voice where useful).
7. **Premium means restraint.** Generous whitespace on marketing; few colours; crisp type;
   subtle motion (150–250 ms, ease-out); no gradients for their own sake.

## System defaults (until Figma variables exist)
- Grid: 8-pt spacing scale 4/8/12/16/24/32/48/64. 12-column desktop grid, 24 px gutters.
- Type: Helvetica Neue for the brand wordmark only; UI font Inter (or Geist) for legibility
  and tabular numerals. Scale 12/13/14/16/20/24/32/48. Body 14, tables 13 with tabular nums.
- Radius: 6 (inputs, buttons), 10 (cards), 14 (modals).
- Neutrals: 11-step grey ramp, warm-neutral. Text primary ≥ 7:1, secondary ≥ 4.5:1.
- Semantic: success, warning, danger, info; each with bg/border/fg tokens for light + dark.
- AI accent: one distinct hue reserved for AI drafts/suggestions only.
- Icons: one set (Lucide or Phosphor), 16/20 px, 1.5 stroke.
- Token naming: `color/bg/surface`, `color/fg/muted`, `color/status/danger/fg`,
  `space/4`, `radius/card`. Light and dark modes as Figma variable modes.

## App shell (default)
Left nav (collapsible): Home, Investigations (8D), Defects, Lines & Machines, Reports,
Settings. Top bar: plant/site switcher, ⌘K, notifications, user. Content max width
1440 for dashboards; 8D workspace uses a 3-pane layout:
D0–D8 stepper (left) · working canvas (centre) · evidence/AI panel (right).
