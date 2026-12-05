# Contrast matrix

Live WCAG 2.2 contrast ratios for every pair Signal relies on, computed in the browser from the current token values in Dark, Light and Floor. If a token is edited and a pair drops below its floor, the row turns red.

- Dark and Light: text ≥ 4.5:1 (AA), non-text UI (control borders, focus ring, status dots, confidence bars) ≥ 3:1.
- Floor: text ≥ 7:1 (AAA), non-text ≥ 3:1. Floor is an added high-contrast theme, not a re-tint.
- Status is never colour-only: every status pairs its colour with an icon and a word.
- Any new colour pair must be added here before it ships.
