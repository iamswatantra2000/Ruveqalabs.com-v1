# Council learnings

- 2026-12-07 · Four of five members independently raised the employment-contract check as the top risk. Treat it as a gate before any outreach that names a price.
- 2026-12-07 · The v1 spec was written for a team pace (~37 h/week). Plans for a part-time founder need a scope check against hours, not only against features.
- 2026-12-07 · Data residency must be stated precisely: client production data stays in India; the waitlist lives in Neon US East.
- 2026-12-07 · Time saved alone barely pays for the product in the ROI example; repeat defects avoided is the real value and must be measured in pilots.
- 2026-12-16 · "Built" and "complete" are different checks: every 8D step existed, but no test or person had gone from a saved draft to a closed NCR, and both ends had dead ends. Walk the whole record once before calling a module done.
- 2026-12-16 · Removing a dead end can just move it one step on. Test an escape route to the end of the flow, not to the next screen.
- 2026-12-18 · An answer key written from the planted facts, not from the app's own output, caught a wrong root cause that every other test had passed.
- 2026-12-19 · A filler value that code needs ("Not given") will reach a customer unless one function turns it back into "nothing" where people read it. Reading the finished report as the customer found what the tests had not.
- 2026-12-19 · Ask the demo data a question before planning around it. The demo plant holds week 47 twice, from two slightly different files, so a simple search put 4,874 parts in 4,928 places. The 8D already had the right rule; a new application must reuse it, not count again.
- 2026-12-20 · Walk a spec's own example through every path before trusting its checks. The Studio PDF's Station 4 example had a branch that could never run and an endless retest loop, and its seven listed checks do not clearly rule out either.
- 2026-12-21 · Check a recommendation against the founder's latest decisions before giving it. "Freeze features until the gate" was proposed while D-012 already said more applications come first.
- 2026-12-21 · Plans go stale the moment work starts: `spc-drift.md` still said "nothing is built" after the drift warnings were committed. Update the plan's status in the same commit as the work.
- 2026-12-22 · A test command piped into `tail` reports tail's exit code, not pytest's, and can cut off the summary line. A run that hides its result proves nothing; write the log to a file and keep the exit code.
- 2026-12-22 · A scheduled job that works from the terminal can fail under launchd: macOS blocks background jobs from ~/Desktop. Prove a scheduled job by running it through the scheduler (`launchctl kickstart`), not by hand.
- 2026-12-22 · When a new test set scores badly on its first run, check the cases before the app: 20 of 23 first failures were mistakes in the simulated plants. Fix only what was wrong with the plant, never a case to fit the app's answer.
- 2026-12-22 · Before fixing a test that fails, check that the data can answer it at all. Two escape cases asked for an inspector who, with 12 returned parts, looked exactly like the innocent ones; "fixing" the app to pass them would have blamed people.
- 2026-12-22 · The project's pytest config already has `-q`; adding `-q` again hides the pass/fail summary. Run plain `uv run pytest` and keep the exit code.
