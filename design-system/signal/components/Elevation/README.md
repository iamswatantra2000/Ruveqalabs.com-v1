# Elevation

Surfaces separate by tone, in this order: `bg-canvas` → `bg-surface` → `bg-raised`; `bg-sunken` sits below the surface it is in (table headers, citation chips, query blocks).

- Cards and panels: `bg-surface` + 1 px `border-subtle`. No shadow.
- Overlays only (dialog, drawer, command bar): `bg-raised` + `shadow-overlay` + `radius-overlay`. Toasts, popovers, tooltips: `shadow-toast`.
- Floor theme: borders do the separating (`border-subtle` is 3:1 there); never rely on a shadow alone in glare.
- Never nest a card inside a card; use a hairline divider instead.
