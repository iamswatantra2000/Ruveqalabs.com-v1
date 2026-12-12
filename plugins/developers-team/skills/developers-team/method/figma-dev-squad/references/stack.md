# Default stack and structure

Use this unless Swatantra names a stack or the repo already has one. Check the latest
stable versions with npm when scaffolding; don't pin versions from memory.

| Layer | Default | Why |
|---|---|---|
| Framework | Next.js (App Router) + TypeScript | routing maps cleanly to prototype flows, easy deploy |
| Styling | Tailwind CSS with CSS variables | tokens become variables; light/dark through one class |
| Variants | class-variance-authority + tailwind-merge (`cn`) | Figma variants → typed props |
| Accessible primitives | Radix UI (dialog, menu, select, tabs, tooltip, toast) | correct keyboard and ARIA behaviour |
| Motion | Motion (`motion/react`) | AnimatePresence + layoutId reproduce smart-animate |
| Icons | lucide-react, or exported Figma SVGs if the design uses custom icons | match the design |
| Fonts | `next/font` with the Figma font families | no layout shift |
| Testing | Playwright (+ @axe-core/playwright) | screenshots, fidelity, accessibility |

Other targets:
- **React + Vite**: same stack minus Next; React Router for flows.
- **React Native / Expo**: NativeWind for tokens, Reanimated for motion, Expo Router.
- **SwiftUI**: load the `figma:figma-swiftui` skill and follow it instead.

## Folder structure

```
src/
  app/                    routes (one per screen id), layout.tsx with theme + fonts
  app/dev/components/     component gallery (development only)
  components/ui/          Nisha's components (Button, Input, Card …)
  components/<feature>/   screen-specific compositions
  lib/mock/               typed mock data, one module per entity
  lib/utils.ts            cn()
  styles/tokens.css       CSS variables generated from Figma variables (:root + .dark)
tests/
  fidelity.spec.ts        screenshot every route/state
  a11y.spec.ts            axe on every route
.dev-squad/               plan, decisions, fidelity report, images
```

## Token mapping

Figma variable `bg/default` → CSS `--bg-default` → Tailwind `bg-bg-default`
(or a semantic alias like `bg-background`). Keep Figma's names so a designer can
find any value in both places. Spacing and radius go into the Tailwind theme scale;
text styles become utility classes or a `Text` component with the style names.
