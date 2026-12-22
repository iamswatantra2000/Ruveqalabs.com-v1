# Rlabs Studio design package

Studio's own look (Direction A, "Viridian"), chosen by Swatantra on 22 Dec 2026. Signal is untouched.

| File | What it is |
|---|---|
| `tokens.css` | Studio's values for Signal's semantic colour names, light and dark |
| `logos/` | the Fan out logo and the script that draws it |

**How it works:** a page inside `.studio` uses the same names as every other screen (`bg-surface`,
`text-accent-fg`, `pt-btn`), and they show Studio's teal and slate. So buttons, chips and cards keep the
Ruveqalabs shapes with no second set of components.

**Not changed on purpose:** success, warning, danger, info and AI colours. They mean the same thing in
every Ruveqalabs product.

**Rules:** Inter and Funnel Display only (no mono font). One dotted wash per page. Raw colours live here
and nowhere in `frontend/src`. Figma: https://www.figma.com/design/Rh1QdKX2oHnnPDNwBLaf1N
