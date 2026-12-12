# Dev Squad learnings: Docs tab

- Figma text styles and `tokens.json` drifted (heading weight 600 vs 650, H4 Medium, Caption weight, Code size). Read `get_variable_defs` on a screen before trusting the JSON.
- D13 is drawn in Signal Light, although tokens.json describes the Floor theme. Check variable values per screen, not the mode names in the brief.
- In MDX, `[!NOTE]` stays a plain text node (no link definition), so a callout plugin can match the first text node of the blockquote's first paragraph.
- next-mdx-remote `compileMDX` returns only content + frontmatter; data from remark plugins comes out through a per-call collector object passed in the plugin options.
- A CSS file with `@utility` must go through the same Tailwind build as the theme; import it from globals.css, not from a page.
- zsh: `grep --include=*.mdx` fails as a glob; quote it or drop the flag.

## Retro — Docs tab build (2026-12-07)
- Kabir's file split (Nisha: components; Rohan: routes, shell, loader, progress) let two engineers build at once without touching the same files.
- An import cycle (glossary → loader → mdx-map → Term → glossary) made every MDX component undefined in dev. Load the glossary and loader lazily from leaf components.
- A Suspense boundary around the whole docs shell made 404s return HTTP 200. Call notFound() in a layout above any loading.tsx.
- Fidelity step stopped early at Swatantra's request after he reviewed the screens by eye: app captures and diffs exist for all 16 screens in fidelity/, but scores were not recorded, and the axe, light-mode, responsive and full `npm run check` passes from step ⑥ were not run by Ira. Typecheck and lint pass; Rohan's last production build passed before Ira's edits.
- Usage limits stopped agents several times; SendMessage resume continued their work without loss.

## Retro: step ⑤/⑥ (Ira)
- Pixel diffs on long docs pages mostly measure content length, not fidelity; Figma metadata (get_metadata) gave exact gaps and widths faster than reading diff images. Use the diff only for short, static screens.
- A tall viewport makes the TOC hide itself (a wide figure is "in view"); force it visible or shoot at 900 px with fullPage.
- Signal's global `tnum` changes text width enough to wrap lines Figma keeps on one line.
- axe's label-in-name rule catches `aria-label` that replaces short visible codes; prefer visible text + sr-only extra.
- Next 16 refuses a second dev server per project: reuse the running one (`DOCS_PORT=3000`), don't start another.
