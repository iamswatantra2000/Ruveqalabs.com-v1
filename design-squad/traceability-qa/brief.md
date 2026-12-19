# Brief · Traceability Q&A, basic version (19 Dec 2026)

Task 2 of `docs/plans/traceability-qa.md`. Maya with Leo, Zara and Kavya's point of view.

## Job
Someone at the plant has a number in hand (a lot, a part, a tool, a dispatch note) and needs to know where it leads.

## Done
A typed or picked question reaches an answer with its records. A wrong reading, a wrong number and a
question the app can't answer are each obvious. Drawn in light and dark; built only after Swatantra approves.

## Rules
- The question stays on top and can be edited, so the next question needs no going back.
- The heading is the answer. Records sit below it, each with its file row.
- The app always shows how it read a typed question.
- Examples in the list come from the plant's own data.
- Every number on the screens is from `database/seeds/ask/answer_key.json` or the plant files.
- Staff IDs are never shown.

## Addition: the chat (19 Dec 2026, asked for by Swatantra)

**Job:** ask in your own words, then ask the next thing without starting again. The six questions stay for anyone who prefers to click.

**Done:** Swatantra approves the screens, in light and dark. They cover start, looking, answer, records open,
short follow-up, asking back, can't answer, number not found, search failed and AI off.

**Rules**
- The AI only picks the question and its values (ADR-016). Code finds the data and writes every answer.
- One short question back when something is missing, with choices to click. Never a form.
- Each answer is a sentence and at most one small table. The records open inside the chat.
- Every answer says how the question was read, so a wrong reading is obvious and can be changed.
- The box stays at the bottom, in reach. No side panel, no avatar, no list of old chats.
