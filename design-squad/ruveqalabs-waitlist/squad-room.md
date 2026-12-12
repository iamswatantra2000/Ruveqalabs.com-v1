# Squad room: waitlist update to Signal brand tokens (2026-12-06)

Design squad (Maya, Arjun, Leo, Zara) and dev squad (Kabir, Nisha, Rohan, Ira) on ruveqalabs.com (live).
Scope: bring the waitlist in line with the updated Signal (marketing-only `brand-*` tokens; README rules 6 and 8) and with landing v2. No layout or copy change. The waitlist stays light-first with the theme switch.

## Audit (Leo + Ira)
| Area | Before | Signal now |
|---|---|---|
| Background washes | both cobalt (`accent-bg`, `accent-fg`) | Glows may use the brand gradient: wash A `brand-from`, wash B `brand-to` |
| "Beta" pill | `accent-subtle` + `accent-fg` | Brand pill: `brand-from → brand-to`, `fg-on-brand` (same as landing "New") |
| Pillar icon chips (3) | `accent-subtle` + `accent-fg` | Small brand tiles: brand gradient + `fg-on-brand` (same as landing feature tiles) |
| H1 | solid `fg-primary` | One accent line allowed: "before the next shift starts." in `brand-text-from → brand-text-to` |
| Primary "Join" button | `accent-bg` | Unchanged: rule 8 forbids the gradient on primary buttons |
| Orbit sphere | `accent-bg` | Unchanged: it is the logo's cobalt root-cause sphere |
| Card hover light, focus, status | accent / status tokens | Unchanged |

## Director rulings
| Topic | Ruling | Why |
|---|---|---|
| Headline accent | The accent line fades in from a blur as one inline piece. Only "Find the root cause" is split into words. | Splitting words inside a background-clip gradient hides the text (learned on landing v2). `filter` and `opacity` work on inline spans, so the line still wraps on mobile. |
| Light theme | Light uses cobalt-700 → iris-600 for the text (6.9 / 5.2 : 1) and cobalt-600 → iris-600 for the tiles (on-brand 5.0 / 5.3 : 1). | All pairs meet AA. Computed when the tokens were added. |
| Live site | Nothing is committed or pushed. Swatantra deploys. | It's the public site. |

## Result
- Code: `app/(site)/page.tsx`, `styles/site.css`, `features/waitlist/site-motion.tsx`. `npm run check` passes. Checked light (desktop and narrow), and dark with the full intro and entrance animation in the in-app browser.
- Figma: page 58:2. Desktop Light 58:3, Desktop Dark 58:112, Mobile Light 58:248. `color/brand/*` variables, and brand styles bound to them.
- Not deployed. Nothing committed.
