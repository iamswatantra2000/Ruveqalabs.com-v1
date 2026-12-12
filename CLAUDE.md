# Notes for Claude Code

- Spec: Claude Doc "Ruveqalabs Platform — Product & Flow Documentation"; tabs 10, 12, 13, 14, 15 are binding.
- Build Method: write "done" first, thinnest slice first, WIP = 1, end each task with Decisions (with why) and Learnings.
- Backend modules never import another module's `repository` or `models`; only its `service`.
- Any new tenant table needs `tenant_id`, forced RLS and a policy in its migration; `backend/tests/rls` checks this automatically.
- Repositories touch tenant data only inside `tenant_transaction(...)`; `unscoped_transaction` is for pre-sign-in lookups only.
- UI: Signal is `design-system/signal` (copied in unchanged; never edit it). Semantic tokens only; never hard-code a colour (`make web-check` fails on one).
- Never touch `~/Desktop/Ruveqa` or `~/Desktop/Ruveqalabs.tar.gz`.
- Teams: Founder's Arena (`founders-arena/README.md`) is the roster of all 10 teams and overrides team plugin rosters; each team is a plugin in `plugins/` (rebuild: `python3 plugins/build.py`).
