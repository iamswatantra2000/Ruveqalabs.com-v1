# design-system — Signal

`signal/` is the Signal design system package, copied in unchanged from the design source
(Signal v1, 5 Dec 2026). It is the **single source of truth** for colour, type, space, radius,
motion, icons, logos and fonts. Read `signal/README.md` first.

## What the app uses
- `signal/tokens.css` — runtime CSS variables; themes via `<html data-theme="dark|light|floor">`
  (dark is the default).
- `signal/exports/tailwind.css` — Tailwind v4 `@theme`; the default palette is removed, so only
  Signal colours exist (`bg-surface`, `border-subtle`, `text-fg-primary`, `type-title-1`…).
- `signal/fonts/*.woff2` — Inter, Funnel Display, Bitcount Grid Double, IBM Plex Mono (SIL OFL),
  self-hosted through `@font-face` in `frontend/src/styles/globals.css`.
- `signal/assets/Logos/*.svg` — imported by the frontend (top bar, favicon).
- Icons: `lucide-react@0.460.0`, only the names in `signal/assets/Icons/`, stroke 1.5.

`frontend/src/styles/globals.css` imports these files directly (`next.config.ts` sets the
Turbopack root to the repo), so there is no copy or build step.

## Updating Signal
Replace `signal/` with the new package as a whole, never edit files inside it, then run
`make web-check` and look at the app in dark, light and floor. One commit per Signal version.

## Rules
- Components use **semantic** tokens only; no hex, `rgb()` or arbitrary colour classes
  (`frontend/scripts/check-no-raw-colours.mjs` fails the lint).
- Iris = AI only. Green/amber/red/blue = quality status only.
- `signal/components/*/preview.html` are the reference specimens (contrast matrix, type, logo).
