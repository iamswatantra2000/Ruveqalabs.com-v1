# Traceability Q&A: decisions (19 Dec 2026)

- **A page, not the older ⌘K overlay.** *Why:* it opens from the Traceability tile, and an answer with records needs the room.
- **The answer is the heading.** *Why:* most people need one sentence; the records are there for whoever must prove it.
- **"Read as … Change" under the box.** *Why:* the AI only picks the question, so a wrong pick must be visible at a glance.
- **One field per picked question, with dates only where they help.** *Why:* it works with the AI off and asks one thing at a time.
- **No "SQL for experts", export or pin.** *Why:* there is no AI-written search (ADR-016), and saving answers is step 3.
- **Lot-only plants count pieces and list lots.** *Why:* they have no single parts to list.
- **An out-of-limit value is marked in the part history.** *Why:* it is what the engineer is looking for.

## While building question 1 (19 Dec 2026)

- **"Used" instead of "Started" in the parts table.** *Why:* the time is when that material went into the part. For a nut lot, which goes in at the third station, "Started" would be wrong.
- **A place nobody has explained shows its own name and "New name, not explained yet".** *Why:* "In stock" would claim something the plant never said.
- **Dispatch notes are counted only for parts with the customer.** *Why:* parts in stock can already have a note waiting, so counting it would read as shipped.
- **Only questions that work are listed, and there is no typing box yet.** *Why:* a dead row or box wastes the user's time. Questions 2 to 6 come with task 4, typing with task 5.
- **The question is in the address.** *Why:* an answer can be reloaded or sent to a colleague, who sees it only with rights to that plant.
- **A part counts if any loaded file says the material went in.** *Why:* the same rule as the 8D; it can include a part too many, but never misses one.

## While building questions 2 to 6 (19 Dec 2026)

- **One answer shape for all six: a sentence, one split and tables.** *Why:* one screen draws every answer, so a new question needs a search and words, not a new page.
- **"No checks are recorded" is not "nothing failed".** *Why:* an unchecked day must never read as a good day.
- **A failure in any loaded file counts.** *Why:* the same safe side as the 8D; a later export must not hide one.
- **A lot that was running during a tool change counts whole for both tools, and the answer says so.** *Why:* nobody can tell which pieces came from which tool (ADR-014).
- **Who changed a tool, and why, is not shown.** *Why:* the plant's free text can hold names and staff IDs, and every role can ask.
- **A question with no records in this plant is not listed.** *Why:* it could only end in "no records yet".
- **The failures page opens on the newest day with a failure.** *Why:* Find then shows something at once, and the days are easy to change.

## The chat (19 Dec 2026, approved by Swatantra)

- **Chat and the six questions share one page.** *Why:* Swatantra asked for both; people who prefer to click lose nothing.
- **An answer in the chat is one sentence and one small table; the parts open on a click.** *Why:* a long table after every message would bury the conversation.
- **"Read as … Change" stays under each answer, and Change opens the question with its fields.** *Why:* a wrong reading is fixed without typing again, and it joins the chat to what is already built.
- **The box moves to the bottom once a chat starts.** *Why:* that is where people expect it, and the newest answer sits just above.
- **Old chats are not kept in this version.** *Why:* each answer takes seconds to ask again, and a list of chats is one more thing on the screen.
- **Haiku first, Sonnet if it gets fewer than 27 of 30 right.** *Why:* Swatantra wants speed, and the AI only picks the question and its values.

## The chat, hi-fi version (19 Dec 2026, picked by Swatantra)

- **The answer draws the trace: a lot flows to where its parts are, a part travels through its stations.** *Why:* it is the one picture only a traceability tool can show, so it is striking and useful.
- **The assistant is a ball of dots, not a robot or a face.** *Why:* it grows out of the app's dotted style.
- **Violet only on the assistant and its box; records stay cobalt, red and grey.** *Why:* Signal keeps violet for the AI, and the records are not the AI's work.

## While building the chat (19 Dec 2026)

- **The plant's records, not the AI, decide what a number is.** *Why:* the AI read "where did PP-5524 go" as a part's history. Only the plant's data knows PP-5524 is a material lot.
- **Haiku stays.** *Why:* 29 of 30 right, 10 of 10 refused, 11 of 11 follow-ups, and 9 of 10 questions read within 2 seconds. Sonnet is not needed.
- **Quality Intelligence has the chat's question box under the headline (asked by Swatantra).** Enter opens the chat with the question already asked. People without Traceability access don't see it. *Why a box and not a link:* it saves a step.
- **The question is handed over inside the app, not in the address.** *Why:* addresses end up in logs.
- **Small amounts are drawn at least 8 px thick; the numbers beside them are exact.** *Why:* 39 parts of 4,874 would be invisible.
- **A part with more than 5 steps, and tool changes, show the records table instead of a picture.** *Why:* the drawing has no room, and the table already reads well.
- **The chat is kept only while the app is open.** *Why:* Back from "Change" finds it again, and a shared plant computer keeps nothing.
