# Notes for Claude Code

- Spec: Claude Doc "Ruveqalabs Platform — Product & Flow Documentation"; tabs 10, 12, 13, 14, 15 are binding.
- Build Method: write "done" first, thinnest slice first, WIP = 1, end each task with Decisions (with why) and Learnings.
- Backend modules never import another module's `repository` or `models`; only its `service`.
- Any new tenant table needs an RLS policy in `database/rls/` and a test in `backend/tests/rls/`.
- UI: Signal semantic tokens only (see `design-system/`); never hard-code hex in components.
- Never touch `~/Desktop/Ruveqa` or `~/Desktop/Ruveqalabs.tar.gz`.
