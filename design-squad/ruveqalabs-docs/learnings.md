
## Retro — Docs tab design (2026-12-07)
- Running the hunt in parallel and building on separate pages (one writer per page) let three agents build at once without conflicts. Splitting the laptop screens across two pages kept that rule.
- Figma refuses NAVIGATE to a frame on another page; cross-page prototype links have to be /proto/ URL links, which cut without a transition. Keep a whole flow on one page when the transition matters.
- The biggest crit finding was content, not visuals: progress numbers and quiz sizes drifted between screens. Fix one canonical learner state (in brief.md) before building, and check quiz sizes against the .mdx files.
- Persona names creep in (the assistant was called "Iris", a colour name). Name AI features by what they do.
- Layer opacity to dim diagram parts fails contrast for IDs; use fg/muted instead.
- Instances can't resize inner fixed children (table columns, link heights). Build components with FILL children from the start.
- Usage limits stopped agents twice; SendMessage resume continued their work without loss.
