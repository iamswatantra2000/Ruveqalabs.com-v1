# Learnings

- The spec's workflow tab (phones for approvals and floor NCRs) and the auth tab (no phones on site) disagree; check the newest tab before drawing device-specific flows.
- Most AI-specific UX risk sits in two screens (S10 progress, S11 citations); the rest is standard B2B workflow.

## Round 2 retro (7 Dec 2026)
- Prototype links can only point to frames on the same page; split pages by writer for parallel building, then consolidate onto one page before wiring.
- Overlay position and background dim are read-only in the plugin API; leave them as a manual step.
- Bulk copy edits by regex over-match (an "of 5" fix hit export page counts). Target node ids instead.
- Both build agents hit the account's 5-hour usage limit mid-task; resuming them with a message continued the work with nothing lost.

## Round 4 retro (8 Dec 2026)
- Changing fills or fontName on nodes inside a clone of a Dark-mode frame sometimes leaves them rendering in the wrong colours (tabs, action bar). Rebuilding the frame fresh (or cloning a healthy sibling) fixes it; property reads look correct, so trust the screenshot.
- LAYER_BLUR on large ellipses renders dark artefacts in screenshots; gradient paints with variable-bound stops are the reliable "soft wash".
- `figma.createAutoLayout` spacers with no children default to 100 px tall; give them a fixed 1 px height.
- `resize()` on a component resets hug sizing; set primary/counter axis sizing back to AUTO after it.
- use_figma rolls back the whole script on an error, so a failed batch is safe to retry once the cause is fixed.
