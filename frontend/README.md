# frontend

Next.js (App Router) + TypeScript (strict) + Tailwind v4 (CSS-first, no JS config), themed from Signal tokens.

## Layout
- `src/app/(auth)` — laptop sign-in screens S01a–S01h, S01m (light + dark).
- `src/app/(app)` — QE / manager workspace: NCRs (containment, investigation, 8D, CAPA), imports, documents, Ask the MES, audit, admin.
- `src/app/(floor)/floor/*` — shared floor-tablet screens (floor mode): sign-in S01i, lock / switch user S01j, containment tasks.
- `src/components/ui` — Signal primitives (button, status chip, input, table, toast, empty state…).
- `src/components/patterns` — AI patterns (citation chip, AI draft block, confidence, evidence drawer, agent progress).
- `src/features/<area>` — feature logic and hooks that compose components (auth, ncr, eightd…).
- `src/lib` — `api-client` (generated from the backend OpenAPI spec), `auth` (session, guards).
- `src/styles/tokens.css` — **generated** by `design-system/`; do not edit by hand.

## Rules
- Semantic tokens only; no hex in components. Iris is AI-only; status colours mean status.
- One primary action per view; every screen ships empty, loading, error and no-permission states.
- Overlays (session expired S01k, signature dialog S01l) are components, not routes.
- File names in kebab-case.
