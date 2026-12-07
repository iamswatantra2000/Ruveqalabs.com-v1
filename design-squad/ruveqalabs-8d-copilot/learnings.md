# Learnings

- The spec's workflow tab (phones for approvals and floor NCRs) and the auth tab (no phones on site) disagree; check the newest tab before drawing device-specific flows.
- Most AI-specific UX risk sits in two screens (S10 progress, S11 citations); the rest is standard B2B workflow.

## Round 2 retro (7 Dec 2026)
- Prototype links can only point to frames on the same page; split pages by writer for parallel building, then consolidate onto one page before wiring.
- Overlay position and background dim are read-only in the plugin API; leave them as a manual step.
- Bulk copy edits by regex over-match (an "of 5" fix hit export page counts). Target node ids instead.
- Both build agents hit the account's 5-hour usage limit mid-task; resuming them with a message continued the work with nothing lost.
