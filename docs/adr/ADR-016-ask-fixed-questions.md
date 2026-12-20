# ADR-016: Traceability Q&A uses fixed questions

- Status: Accepted (approved by Swatantra on 19 Dec 2026)
- Date: 19 Dec 2026
- Plan: `docs/plans/traceability-qa.md`
- Extended by: ADR-017 (the Quality agent). The rules below still hold for the six questions.
- Changes: spec tab 10, "Ask the MES" (the AI writes SQL against read-only views, checked by a parser)

## Context
People ask about lots, parts, tools, failures and dispatches in their own words. The answers are
counts that a plant acts on, so a wrong number is worse than no answer. Counting is easy to get
wrong: exports overlap, a lot holds many pieces, and only the newest file says where a part is.

## Options
1. **The AI writes SQL** against read-only views; a parser allows one `SELECT` and adds row limits.
   The widest range, but a query can be valid and still count wrongly, and it needs the views, the
   parser and a read-only role built and kept safe.
2. **Fixed questions.** The AI picks one of six and fills in its values; our code runs a tested search.

## Decision
Option 2.
- The AI returns a question ID from a closed list, or "none of these", plus the values it read. It gets the typed
  question, the list, the question before it, the plant's defect codes and the days its data covers,
  never plant records. Staff IDs are masked first.
- When a number is not what the question needs but is one other thing in the plant's records, the
  records decide the question (a lot read as a part becomes the lot's question). The screen shows how
  it was read.
- Code checks every value against the plant's own data before searching. Values are bind parameters.
- Code counts, and code writes the answer sentence.
- Searches belong to `mesdata` and run in `tenant_transaction`; `ask` calls only its `service`.
- With the AI off, the same questions are picked from a list.

## Reason
Each question can be tested against an answer key worked out from the source files. Text typed into
the box can at worst pick the wrong question, which the screen shows and the user can change.

## Consequences
- Questions outside the six are refused. They stay in `llm_calls`, and the most asked come next.
- A new question needs code, a test and an answer key.
- The read-only views, the SQL parser and "SQL for experts" on the old screen design are not built.
- Look at option 1 again if refused questions stay common after the list has grown.

**Added 2026-12-20:** an answer's whole list can be downloaded as an Excel file, built by code from the same search. The
download is recorded in the audit log. A failure question without days takes the last 7 days of data, and the answer says so.
