# ADR-017: The Quality agent answers anything about quality, sentence by sentence from sources

- Status: Proposed (Swatantra asked for it on 20 Dec 2026; built, not live)
- Date: 20 Dec 2026
- Extends: ADR-016. The six fixed questions stay as they are.

## Context
Swatantra asked for one agent on the Quality Intelligence pages that covers everything about
quality: NCRs, 8Ds, causes, actions, what is late, how to do something, and general knowledge. Six
fixed questions can't cover that, and their answers are written by code.

## Options
1. **Keep adding fixed questions.** Safe, but never "anything".
2. **The AI searches with tools or SQL.** Widest, but it can count wrongly and reach too far (ADR-016).
3. **Two lanes.** The six stay on tested searches. For the rest, our code gathers what this person may
   see, and the AI writes short sentences that each name their source. Code checks them.

## Decision
Option 3.
- **Small talk** (hi, thanks, bye, who are you, that's wrong) gets a fixed reply. Code knows the plain
  ones, so they need no AI; the AI only names the kind of the rest.
- **Reading:** the AI picks one of the six, "quality", or none.
- **Gathering:** code collects numbered sources from this plant only: counts, late items, open sorting
  tasks, the closest NCRs with their 8D, and guide sections. Code does all counting.
- **Writing:** Haiku 5.5, with no tools, writes one lead sentence and at most five more, each naming
  its sources.
- **Checking:** code drops a sentence whose source doesn't exist or doesn't hold its numbers,
  or that puts a person's name in place of an NCR number. If the first sentence goes, the AI is
  asked once more. If nothing is left, the agent says the records don't tell.
- **General knowledge** is allowed only on its own and labelled, never for a fact about the plant.
- **Names:** customers, people on NCRs and actions, and staff IDs are masked before any AI call.
  Shop-floor staff IDs are never shown in an answer.
- **Access:** a person needs both "ask" and "view NCRs" in that plant. Read only.
- **Chats are saved** for the person who typed them, in their company, and they can delete them.

## Reason
A person can open the source of every sentence. The check makes a made-up number or source
impossible to show.

## Consequences
- The check covers sources and numbers, not meaning. A sentence can still misread its source, so the
  sources are always shown and `evals/runner/ask_quality.py` scores real answers.
- NCR and 8D text now goes to the AI for these answers, masked. ADR-016 sent only the typed question.
  **Elena must review this before real plant data is used (gate of 22 January).**
- One question costs about 5,000 to 10,000 tokens of the company's 2 million a month.
- Chats are a new kind of stored personal data: how long they are kept is still to be decided.
