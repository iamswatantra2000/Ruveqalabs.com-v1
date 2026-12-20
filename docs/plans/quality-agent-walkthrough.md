# Quality agent and Traceability: Kavya's walkthrough

20 Dec 2026 · Kavya (junior quality engineer) · fake data, test copy, desktop and tablet size, light and dark

**Read this first:** this is Claude acting as Kavya in a browser, not a real user. The right answers were
known beforehand, so it shows that the steps work, not that a newcomer would find them.

## In five lines
1. Tested: the corner agent and the Traceability screen, on the bracket plant and the housing plant.
2. Passed: all seven scenarios below, after the fixes listed under "Confusion log".
3. Biggest problem left: "WH-2, new name, not explained yet" doesn't say who must explain it, or where.
4. Next: answers about NCRs take 4 to 7 seconds, sometimes 10. Then: the six-question list doesn't mention NCRs.
5. Who fixes them: Maya and Naina (1 and 3), Nikhil (2).

## Steps
| # | Did | Expected | Happened | Time |
|---|---|---|---|---|
| 1 | Opened the agent by keyboard, typed "where did 88" | Real numbers offered | Four offered; arrows and Enter filled one in | under 1 s |
| 2 | Asked where ML-8815 went | 4,874 parts, 4,778 with the customer | Exactly that | 2 to 3 s |
| 3 | Asked about part 0047815 | Its stations, ST20 over its limit | 195.4 kN against 195, in red | 2 to 3 s |
| 4 | Asked what caused the OEM-A cracks | The two confirmed causes | Both, with the NCR to open | 7 s |
| 5 | Asked who owns the actions | Owners of that NCR | Nothing at first; right after the fix | 6 s |
| 6 | Asked what an NCR cost | "The records don't show it" | That, and what they do show | 4 s |
| 7 | Reopened a past chat, deleted one | Opens whole; asks before deleting | Yes | 1 to 2 s |
| 8 | Signed in as the supervisor | None of Kavya's chats | None | – |
| 9 | Asked about the bracket plant's NCR from the other company | Nothing of it | "This plant has no NCRs yet" | 3 s |

## Acceptance scenarios
1. **Given** I am on an NCR or 8D page, **when** I press the Quality agent button, **then** I can type a question and the page stays in view.
2. **Given** the records hold the answer, **when** I ask about an NCR, **then** every fact has a source I can open.
3. **Given** the records don't hold it, **when** I ask, **then** it says so and shows no guess.
4. **Given** an answer about one NCR, **when** I ask "who owns the actions?", **then** it means that NCR.
5. **Given** I asked something yesterday, **when** I open Past chats, **then** I can read it, and nobody else can.
6. **Given** I work at another company, **when** I type this plant's numbers, **then** I learn nothing about them.
7. **Given** the AI is off, **when** I open the agent, **then** I can still pick the six questions. (Checked by hand: it opens with the six questions.)

## Confusion log
| What | How bad | Now |
|---|---|---|
| "Who owns the actions?" found nothing after an answer with two NCRs | Blocks me | Fixed |
| "Which parts should my line sort today?" was turned away | Blocks me | Fixed: it knows open sorting tasks |
| "How do I write D4?" mixed in an unrelated NCR | Slows me | Fixed |
| "Check the number" when the number was right | Slows me | Fixed: it says what the records show |
| "WH-2, new name, not explained yet": what do I do? | Slows me | Open |
| "What is late right now?" sometimes got no answer, or a garbled one | Blocks me | Fixed: such a sentence is dropped and the AI asked again; correct in the last scores |
| 4 to 7 seconds for an answer about an NCR | Annoys me | Open |
| The same answer can be worded differently when asked twice | Annoys me | Open, part of how AI writes |

## Decisions
- Scores in `evals/reports/` count a person's chat too, not only single questions. *Why:* the worst faults only showed in a chat.

## Learnings
- Ask the second question. First answers were nearly always right; follow-ups were where it broke.
- Scoring uses the same monthly AI allowance as people do. It ran out in one day of testing, so score in a test company of its own.
