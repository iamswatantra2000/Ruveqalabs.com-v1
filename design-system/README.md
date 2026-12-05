# design-system — Signal

Source of truth for Signal tokens (colour, type, space, radius, motion) in DTCG 2025.10 JSON.

## Layout
- `tokens/primitives.json` — OKLCH-built ramps: graphite, cobalt, glow, iris, green, amber, red, blue.
- `tokens/semantic/{light,dark,floor}.json` — semantic roles per mode (bg, border, fg, accent, status, ai).
- `tokens/brands/` — brand accent tokens. **Chosen: A · Cobalt** (decided 5 Dec 2026). B · Night Globe is not used.
- `scripts/build-tokens.mjs` — exports one file, `frontend/src/styles/tokens.css`: CSS variables per `data-theme` (light, dark, floor) plus a Tailwind v4 `@theme` block that maps utilities to those variables. No `tailwind.config.js` (decided 5 Dec 2026).
- `icons/` — Lucide-style outline icons (16/20 px, 1.5 stroke) not in the base set.
- `docs/` — usage notes; the full reference is tab 12 of the spec.

## Rules
- Components use **semantic** tokens only; primitives never reach components.
- Iris = AI only. Green/amber/red/blue = quality status only.
- Any new colour pair is contrast-checked (4.5:1 text, 3:1 large text / UI) before it is committed.
- Edit JSON here, then run `make tokens`; never edit the generated CSS.
