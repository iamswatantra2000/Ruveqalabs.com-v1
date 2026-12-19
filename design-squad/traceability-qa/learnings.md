# Traceability Q&A: learnings (19 Dec 2026)

- `bg/sunken` loading bars disappear in dark. Use `border/default`.
- In Figma scripts, text inside a cloned instance can be read only in the next call.
- Check a test's own expectation against the plant file. The app's 14 dispatch notes were right and my 13 was wrong: the parts in WH-2 already had a note.
- While the browser pane is hidden, screenshots can show an old, half-faded frame. Read the page's real opacity before calling it a bug, then take the picture twice.
- Click a button by its reference, not by guessed coordinates. A click on a rounded corner does nothing and looks like a broken button.
- Loading the same week twice in the tests matters for every question, not only the first: it is what proves no part or check is counted twice.
- Copying a Figma screen also copies its prototype starting point. Reset the page's list once after copying.
- In Figma, a see-through fill tied to a colour token can come back solid. Set the see-through level on the shape instead, and look again.
- Try the app's own example question first. The box suggested "Where did PP-5524 go?" and the first reader got it wrong, though the 40 test questions passed.
- Pressing Enter before a page has finished loading reloads it and loses the text. Keep the send button off until the page is ready.
- A test that fakes a failure must put the real thing back even when it stops halfway; mine stayed on and looked like a bug.
