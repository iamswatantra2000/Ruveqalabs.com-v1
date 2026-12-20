# ask: answer key for Traceability Q&A

What the app must answer to the six questions in `docs/plans/traceability-qa.md`, on two fake plants: `demo_brk220` week 47 (single parts) and `demo_hsg40` (lots). Worked out from the plant files, never from the app.

| File | What it is |
|---|---|
| `answer_key.json` | each question, the values in it and the right answer |
| `chat_questions.json` | typed questions and how each must be read: 30 to answer, 10 to refuse, 11 follow-ups. `evals/runner/ask_chat.py` scores the AI on them |
| `make_chat.py` | writes it |
| `make_key.py` | writes it; `--verify` compares instead (CI runs this) |

Rules the answers follow:
- **A part is where the newest file says it is.** One case per plant loads a second, newer file on top.
- **A lot still running at a tool change counts whole** (ADR-014). M-191 names the old mould in its own row but is in the answer for M-14.
- **Times and days are plant time.**
- **`"answer": null`** means the app must say it can't answer: the lot doesn't exist (`not_found`), or the plant has never loaded that kind of record (`no_dispatch_data`).
- **First and last don't make a range.** DSP-8844 holds 515 parts, but its numbers span 519.
