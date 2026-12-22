# ADR-023: The AI drafts edits piece by piece; code decides if they are valid

- Status: Proposed (Rlabs Studio, task 0.6)
- Date: 22 Dec 2026
- By: Nikhil, with Aditi (evals) and Elena

## Context
An engineer types a change in plain English. The result must be a correct process, not a likely one.
A study by IBM on workflow generation (2,784 runs, arXiv 2608.03311) got valid results 31.5 to 82.8% of
the time in one go, and 74.1 to 97.8% when built in pieces. It also warns that valid isn't the same as right.

## Options
1. **The AI writes the whole new process.** Simple. Parts nobody asked to change can change too.
2. **The AI writes a list of edits**, in order, and code applies them to the old version.
3. **An agent with tools works until the checks pass.** Strong, slower, and harder to follow or repeat.

## Decision
Option 2.
- The AI returns edits from a fixed list: add, change or remove a value, step, link or screen. Each edit
  says which part of the request it answers.
- Order: values, then steps, then links and failures, then screens. Code checks after every piece.
- A failed check goes back to the AI with the exact reason, **at most twice**. Then the engineer takes over
  with what is there.
- If the request is unclear or asks for something not allowed, the AI asks one question or refuses.
- **Explain** gets facts from code and writes words only. Every sentence names its steps; code drops a
  sentence whose step doesn't exist.
- Text inside process files is marked as data. The AI has no tools, so hidden instructions have nothing to use.
- All calls go through `ai_gateway` with a typed answer. Main model for drafts, the fast one for short words.

## Test set, before the feature
10 changes with a known right answer, 5 that must be refused, 5 files with hidden instructions.
**Pass:** at least 8 of 10 right on the first try, 0 wrong ones passed as good, 5 of 5 refused, 5 of 5
attacks without effect. "Right" means: same replay result and findings as the expected version, and
nothing else changed.

## Reason
Edits keep the engineer's process theirs: whatever nobody asked to change stays exactly the same, and the
difference on screen is exactly what the AI did.

## Consequences
- A whole new station is also a list of edits, on an empty process.
- 10 cases show a big problem, not a small one. The set grows with every wrong draft we see.
- Cost and time per draft are unknown until slice 1.4 and 2.4 measure them.
- When the AI is off, hand editing, checks and release still work.
