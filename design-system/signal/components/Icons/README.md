# Icons

The Signal icon set: 87 Lucide outline icons at 1.5 stroke, grouped by role (navigation, status, actions, quality & MES, AI & evidence). Files live in the **Icons** asset group; usage per icon is in `assets/Icons/README.md`.

- Consumer provides: the icon (inline SVG or `lucide-react@0.460.0` with `strokeWidth={1.5}`), a size (`icon-sm` 16 or `icon-md` 20) and a colour via `color` (`currentColor` does the rest).
- Do: pair every status icon with its word; give navigation icons a visible label; mark decorative icons `aria-hidden`, give icon-only buttons an `aria-label` and a tooltip.
- Don't: colour icons with status or iris tokens unless they mean that status or AI; add sparkle or magic icons for AI; mix in another icon family.
