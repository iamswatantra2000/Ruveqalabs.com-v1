
## Retro — Docs tab design (2026-12-07)
- Running the hunt in parallel and building on separate pages (one writer per page) let three agents build at once without conflicts. Splitting the laptop screens across two pages kept that rule.
- Figma refuses NAVIGATE to a frame on another page; cross-page prototype links have to be /proto/ URL links, which cut without a transition. Keep a whole flow on one page when the transition matters.
- The biggest crit finding was content, not visuals: progress numbers and quiz sizes drifted between screens. Fix one canonical learner state (in brief.md) before building, and check quiz sizes against the .mdx files.
- Persona names creep in (the assistant was called "Iris", a colour name). Name AI features by what they do.
- Layer opacity to dim diagram parts fails contrast for IDs; use fg/muted instead.
- Instances can't resize inner fixed children (table columns, link heights). Build components with FILL children from the start.
- Usage limits stopped agents twice; SendMessage resume continued their work without loss.

## Story redesign (2026-12-20)
- The Raise an NCR guide fell behind in a week (step 4 is now "Check"; there are new fields and a by-hand path). One drawn picture ages better than five screenshots.
- Building the case (2026-12-20): automated checks (overflow, axe) passed while two labels ran into each other on an upright tablet; only the screenshot showed it. Look at every size, don't only measure it.
- A new /docs route must also be added to DOCS_ROUTES in frontend/src/proxy.ts, or it answers 404.
- Read the app's code before rewriting a guide. Raise an NCR had a wrong button name ("New NCR"), a wrong last step, and said plant data was required; The NCR list and Quick start repeated the first two.
- Read an NCR is out of date too: it says a draft can't be finished and that stages 2 to 5 are being built. Rewrite it next.
- When a feature ships, search content/docs for "being built" the same day. Four pages still said it about stages that work.
- Quick start and Block suspect parts still name old buttons ("Confirm range and block", "Hide other ranges"); the app now says "Block 1,246 parts", then "Yes, block them". Rewrite them next.
