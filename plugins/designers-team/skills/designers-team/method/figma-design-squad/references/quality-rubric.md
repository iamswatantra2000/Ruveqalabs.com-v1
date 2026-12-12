# Squad quality rubric

Score each item 1–5. The squad ships when every item is at least 4, or the gap is listed
as a known limitation in the handoff. Record the scores in critique.md as
`A1: 4 — note`.

## A. Problem fit (Maya)
1. Every screen traces back to a top-3 user problem or a JTBD in research.md.
2. The main value is obvious on the first screen within 5 seconds.
3. The primary action on each screen is unmistakable (one primary button per view).
4. The best patterns on the Best-Of Board's steal list are actually used, recombined into
   our own design, and no screen is a recognisable copy of a single reference.
5. Complete: every screen in the inventory and every state exists; nothing is placeholder.

## B. Usability and flow (Arjun)
1. Each core flow completes with no dead ends; every pushed screen has a way back.
2. Every state in the inventory exists (empty, loading, error, success).
3. Errors say what happened and how to fix it, next to where it happened.
4. Navigation is consistent and the user always knows where they are.
5. The number of steps for the main job is the minimum that makes sense.

## C. Accessibility (Arjun)
1. Text contrast ≥ 4.5:1 (body) and ≥ 3:1 (large text, icons, borders of controls).
2. Touch targets ≥ 44×44 on mobile, ≥ 24×24 on web.
3. Colour never carries meaning by itself (icons/labels accompany status colours).
4. Body text ≥ 14 px on mobile, ≥ 16 px preferred; line height 1.4–1.6.

## D. Visual system (Leo)
1. 100% of fills, strokes, radius and spacing bound to variables; no raw hex.
2. Only text styles from the type ramp; no more than 5 sizes on a single screen.
3. Spacing on the 4/8 grid; consistent rhythm between sections.
4. Clear hierarchy: a squint test shows the title, the primary action, then the content.
5. Dark mode works by switching the variable mode (no broken contrast).
6. The look is distinctive and matches the chosen direction, not a generic template.

## E. Craft and prototype (Zara)
1. Auto-layout on every container; nothing breaks if text gets 30% longer.
2. All components are instances; none are detached.
3. Content is realistic and consistent across screens (same user, same numbers).
4. Every flow in the interaction map clicks through from its starting point.
5. Transitions are purposeful and consistent (same type for the same kind of move).
6. Layers named sensibly; frames named by screen id; pages organised.

## F. Content (Maya)
1. Copy is short, specific and human; buttons use verbs ("Send invoice", not "Submit").
2. Empty states explain what goes here and offer the first action.
3. No lorem ipsum, no "Title here", no placeholder avatars with initials "AB" everywhere.
