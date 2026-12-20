# Screens · Traceability Q&A (approved by Swatantra, 19 Dec 2026)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=36-688 (page "Traceability Q&A")

| Screen | Light | Dark |
|---|---|---|
| 1 Ask | 36:713 | 37:1154 |
| 2 Picked from the list | 36:778 | 37:1218 |
| 3 Looking | 36:819 | 37:1258 |
| 4 Answer, material lot | 36:867 | 37:1305 |
| 5 Answer, one part | 36:961 | 37:1398 |
| 6 Number not found | 36:1059 | 37:1495 |
| 7 Question it can't answer | 36:1091 | 37:1526 |
| 8 No such records | 36:1140 | 37:1574 |
| 9 AI off or over its limit | 36:1177 | 37:1609 |
| 10 Search failed | 36:1235 | 37:1667 |
| 11 Answer, plant that tracks lots | 37:1055 | 37:1702 |

New components: `Ask/Box` 36:707 (Empty, Typing, Filled) and `Ask/Question row` 36:708.
Clickable from screen 1: the question box (to 3, then 4), the part row (to 5), the tool row (to 2), and Change (back to 1).
Not drawn: answers for tool, tool changes, failures and dispatch, which reuse the layout of 4 and 5; and a no-access screen, because every role can ask.
These replace the three older "Ask the MES" frames in the 8D file.

Built (`/ask`), for all six questions: 2 to 6, 8, 10 and 11, and 9 as the start page. Left for typed questions (task 5): 1, 7 and the AI-off message.

## The chat (approved by Swatantra, 19 Dec 2026)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=40-1410 (same page, below the screens above)

| Screen | Light | Dark |
|---|---|---|
| 1 Start | 40:1410 | 40:2708 |
| 2 Looking | 40:1487 | 40:2744 |
| 3 Answer | 40:1550 | 40:2789 |
| 4 Parts open | 40:1620 | 40:2837 |
| 5 Asks back | 40:1729 | 40:2924 |
| 6 Short follow-up | 40:1786 | 40:2960 |
| 7 Can't answer | 40:1869 | 40:3016 |
| 8 Number not found | 40:1932 | 40:3055 |
| 9 Search failed | 40:1987 | 40:3088 |
| 10 AI off | 40:2041 | 40:3121 |

New components: `Chat/Your message` 39:1287, `Chat/Choice` 39:1289, `Chat/Read as` 39:1291.
Clickable from screen 1; 10 stands alone. "Change" opens the approved "Picked from the list" screen.
Not drawn: the date fields behind "Choose dates" (the same fields as the built pages).

## The chat, hi-fi version (picked by Swatantra, 19 Dec 2026)

**Figma:** https://www.figma.com/design/LxUhVPPO3S4NB4lGIu3ASV?node-id=42-2018 (below the approved chat)

| Screen | Light | Dark |
|---|---|---|
| 1 Start | 42:2018 | 42:2499 |
| 2 Looking | 42:2117 | 42:2576 |
| 3 Answer, the flow | 42:2188 | 42:2625 |
| 4 A part's journey | 42:2275 | 42:2685 |
| 5 Asks back, then answers | 42:2376 | 42:2759 |

New components: `Chat/Tracer, large` 42:1983 and `Chat/Tracer, small` 42:2017 (the assistant's mark).
If picked, the other states (can't answer, not found, failed, AI off, parts open) take the same look.
**Motion to build:** the mark's dots turn slowly while it looks; the flow draws from left to right (0.6 s);
the journey's stops appear in order; all still when reduced motion is on.
In the flow, very small amounts are drawn at a minimum thickness so they can be seen. The numbers beside them are exact.
