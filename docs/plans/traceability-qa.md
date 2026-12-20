# Traceability Q&A, basic version: plan

19 Dec 2026 · **Status: approved by Swatantra on 19 Dec 2026, with the six fixed questions (ADR-016). Task 1 (answer keys) done the same day: `database/seeds/ask`. Task 2 (screens) approved the same day: `design-squad/traceability-qa/screens.md`. Tasks 3 and 4 (all six questions, picked from the list) built on 19 Dec 2026, not live. Task 5 (the chat, hi-fi look) built the same day, not live: Haiku read 29 of 30 test questions right, refused 10 of 10 and passed all 11 follow-ups. Quality Intelligence has a shortcut to the chat. On 20 Dec 2026 it grew into the Quality agent (ADR-017): a button on the NCR and 8D pages, and the Traceability screen, that answers anything about quality, with saved chats. The walkthrough is done (`quality-agent-walkthrough.md`), and so is the joint test of everyday language (`quality-agent-improvements.md`). Next: going live, after Swatantra approves.**
Owners: Kiran (scope), Vikram (design), Elena (safety). Second application after the 8D, and slice 6 of `8d-capa-v1.md`.

## Goal

Anyone at the plant asks a question in plain English and gets the right answer, with the records that prove it. If the app can't answer, it says so. It never guesses.

**Example, on the demo plant:** "Where did ML-8815 go?"
> Coil lot ML-8815 went into **4,874 parts**, 0043542 to 0048415. **4,778** are with the customer, on 13 dispatch notes. **57** were scrapped and **39** are in WH-2.

## Done when

1. The ML-8815 question gives exactly the numbers above, with the list of parts.
2. All six questions below match the answer keys, on the bracket plant (single parts) and the housing plant (lots).
3. The AI picks the right question for at least 27 of 30 test questions, and refuses all 10 that the app can't answer.
4. A user can never see another company's or plant's records, whatever they type.
5. With the AI switched off, all six questions still work from a list.
6. Kavya completes a walkthrough in the browser without help.

## The six questions

| # | Question | Example | What we have |
|---|---|---|---|
| 1 | Where did a material lot go? | Where did ML-8815 go? | Most of the tracing |
| 2 | What is the history of a part or lot? | Show me part BRK220-L3-0047815 | Data only |
| 3 | Which parts ran on a tool? | Which parts ran on T-42 since 20 November? | Most of the tracing |
| 4 | When was a tool changed? | When was the die changed at ST20? | Ready to reuse |
| 5 | Which parts failed, and for what? | How many cracked parts on 21 November? | Part of it |
| 6 | What was on a dispatch note? | What was on DSP-8844? | Data only |

## How it works

1. The user types a question, or picks one from the list.
2. **The AI only works out which of the six questions it is** and fills in the lot, part, tool, station or dates.
3. Our code checks those values exist in this plant. If not, it says so: "No lot ML-8851 in this plant."
4. **Our code runs a tested search** and counts the result.
5. The screen shows how the question was understood, the answer, the date range of the data and the records. A wrong reading is easy to see and change.

The answer sentence is also written by code, so the AI never supplies a number.

**Model for the chat (Swatantra, 19 Dec 2026):** Haiku or Sonnet, for speed. Start with Haiku, because the AI only picks the question and its values. If it gets fewer than 27 of the 30 test questions right, try Sonnet.

## Decision: fixed questions, not AI-written database searches

The spec (tab 10) has the AI write its own database search, which a checker then approves. We use six fixed questions first.

| | Six fixed questions (chosen) | AI writes the search (spec) |
|---|---|---|
| Wrong numbers | Each search is tested against an answer key | A search can be valid and still count wrongly |
| Safety | The AI never reaches the database | Needs a checker, special views and a read-only login |
| Plant data sent to the AI | Only what the user types | The same, plus our table layout |
| Range of questions | Six; others are politely refused | Much wider |

**What we give up:** range. Refused questions are kept, so we see what people really ask and choose the next ones from that.
**A real example of the counting risk:** the demo plant holds week 47 twice, from two slightly different files. A simple search puts ML-8815's 4,874 parts in 4,928 places. The 8D already has the right rule (a part is where the newest file says), and we reuse it.

## Safety rules (Elena)

- Read only. This application changes no plant record.
- Every search runs inside the user's own company and plant, using the same database rules as the 8D.
- The AI gets the typed question and the list of six, never plant records. Staff IDs in a question are masked first.
- Staff IDs are not shown in answers, because every role can use this application.
- The monthly AI limit and the AI off switch apply here too.
- **Fake data only** until the 22 January gate passes.

## Build order

One task at a time. Each ends with passing tests.

| # | Task | Owner | Done when |
|---|---|---|---|
| 1 | **Answer keys** for the six questions, both plants | Tanvi | Worked out from the source files, not from the app |
| 2 | **Screens** | Maya, Leo | Swatantra approves them in Figma |
| 3 | **Question 1, end to end**, picked from the list, no AI | Aman, Sara, Naina | "Done when" 1 passes in the browser, including the double import |
| 4 | **Questions 2 to 6** | Aman, Sara, Naina | All answer keys match; another plant's records never appear |
| 5 | **Chat**: typed questions, short follow-ups and one question back (screens first, for approval), and the 40 test questions plus a follow-up set | Aman, Aditi, Naina | 27 of 30 right, 10 of 10 refused, the follow-up set passes; most answers within 5 seconds |
| 6 | **Walkthrough and release** | Kavya, Ravi | Walkthrough passes; Swatantra approves going live |

**Screens:** the 8D Figma file already has three for this: suggested questions, an answer, and "can't answer". They need updating: the numbers, the fixed-question design, and a page opened from the Traceability tile on the Quality page. Loading, error, no-data and AI-off states are drawn too. There is no no-access screen, because every role can ask.

**Code:** searches live in `mesdata` and are called through its `service`; `ask` holds the questions, the API and the wording; AI calls go through `ai_gateway`. No new tables expected.

## Not in this version

| Not now | When |
|---|---|
| Visual tree from material to finished part | Step 2 |
| Attach to an NCR, export to Excel, saved reports | Step 3 |
| Hindi and Hinglish questions, the ⌘K shortcut | After step 2 |
| "Why did it fail?" | Never here; that is the 8D's job |
| Charts, trends, live machine connections | Other applications |

## Risks

| Risk | What we do |
|---|---|
| Six questions feel too few | Review refused questions after the walkthrough, then add the most asked |
| No plant has asked for this yet | Stop and review after this version; don't start step 2 automatically |
| It delays the 22 January security work | That work goes first if both need the same person |

## What Swatantra approved

1. The six questions.
2. Fixed questions instead of AI-written searches (a change from the spec, recorded as ADR-016).
3. Starting tasks 1 and 2. The screens come back for a separate approval.
