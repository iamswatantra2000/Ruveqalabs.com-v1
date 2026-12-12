# ⑤ CRIT: Maya (rubric A Problem fit, F Content)

Date: 2026-12-06 · File XTW1yitlTpAoDUQXqKsReg (read-only) · Checked against research.md,
inspiration.md steal list and `frontend/content/docs/*.mdx`.
Method: screenshots of D01 81:2, D02 82:1147, D09 84:1524, D12 88:8764, plus a text dump of
every frame listed below, compared line by line with the MDX.

## Scores

| Item | Score | Notes |
|---|---|---|
| A1 Every screen traces to a top-3 problem / JTBD | **5** | D01/D02 answer "where do I start" (problem 1); D03/D04/D06 put goal + time + doing up front (problem 2); D05, D10, D12, D14 are honest and explanatory (problem 3). Nothing decorative. |
| A2 Main value obvious in 5 s | **4** | D01: title + "Learn the product, and the quality and MES methods behind it" + Continue card + "What do you need to do today?" read in seconds. Minus: two search fields above the fold (top bar and hero) compete, and the "Ask the docs" button in the top bar is the loudest element on the page. |
| A3 One primary per view | **4** | Holds on D02 (Continue), D05 states (Next question / Try again / Next lesson), D06 (Open the demo plant), D09 (Ask row), D12 (Ask). D01: filled Iris "Ask the docs" + filled cobalt "Continue" side by side above the fold read as two primaries. D05 below-80 84:8965: confirm "Try again" is the only filled button and "Next lesson" is secondary. |
| A4 Steal list used, recombined, no clones | **5** | All present and restyled in Signal: Stripe jobs row, Next.js continue card + better visitor-progress copy, Brilliant explain-on-both-outcomes, Mintlify/GOV.UK steps, MDN glossary filter + A–Z, Kapa citations + "docs don't cover this" + send-to-docs-team, NN/g 404 with the slug pre-filled in search. No screen looks like one source. |
| A5 Complete, no placeholders | **4** | Every D01–D14 state in screens.md exists. Minus: progress data contradicts itself across screens (see F1). |
| F1 Copy short, specific, human; verb buttons | **3** | Body copy is Tara's MDX, word for word (checked D03, D04, D06, D07). Buttons are verbs ("Start the quick start", "Show a good range", "Send to the docs team"). It drops to 3 for invented product claims and numbers that contradict each other (fixes 1–8). |
| F2 Empty states explain + offer first action | **5** | D08 no match (Clear filter, Search all docs, Suggest a term, Ask the docs), D09 no results (Ask row), D12 not covered (closest pages + Tell us what you needed), D14 404/offline/error each give search + Home + Learn. Best part of the file. |
| F3 No lorem / placeholder avatars | **3** | No lorem. But "PR" initials avatar on D11 85:8635 and D12 88:8764 / 88:9120. Also authoring status leaks into the product: "written lessons", "Not written yet", "Being written". |

**Section A: 22/25 · Section F: 11/15.** Nothing is broken. Fixes 1–4 are high and should land before handoff.

## Fixes

| # | Sev | Screen / node | Issue | Fix | Owner |
|---|---|---|---|---|---|
| 1 | high | D12 88:8764, 88:8961, 88:9120; D08 83:2321 Ask row | The assistant is called **"Iris"** ("Iris · answers from the docs only", "IRIS" label, "Iris can be wrong"). Iris is the Signal colour token, not a product name; no spec names an assistant. This is an invented persona. | Use **"Ask the docs"** as the label and "AI" as the speaker label. Pill: "AI · answers from the docs only". Footer: "AI answers can be wrong. Check the cited page before you act." Keep the Iris *colour*. | Leo |
| 2 | high | D03 83:873 ("Lesson 4 of 9"), D04 84:5054 + D05 frames ("Lesson 9 of 10"), D02 82:1147 ("10 lessons"), D10 84:9171 ("Lesson 11 · Control charts"), D11 85:8635 ("4 of 9 lessons done", Getting started numbered 01/02) | The track size changes between 9, 10 and 11, and D11 numbers the Getting-started pages 01/02, which collides with Learn lessons 1–2. | One source of truth: Learn track = **10 lessons**. D03 → "Lesson 4 of 10". D11 → "4 of 10 lessons done" and Getting started items unnumbered. D10 → drop "Lesson 11" or show it as "Planned lesson" with no number, and confirm the title with Tara. | Zara (D03, D04, D05) · Leo (D10, D11) |
| 3 | high | D11 85:8635, D10 84:9171 | Quiz facts contradict the MDX and D02. Lesson 5 shows "Best 4 of 5" (it has 4 questions; D02 says 4 of 4). Lesson 7 shows "Quiz · 3 questions" on D10 (MDX has 4; D02 says 4). Lesson 6 is "In progress, quiz not taken" on D11 but "Done, Quiz 4 of 4" on D02. Continue goes to lesson 6 on D11 and lesson 9 on D01/D02. | Same learner, same numbers everywhere: use D02 as the master (done 4, 5, 6, 8; in progress 9; scores 5/5, 4/4, 4/4, 4/4). D11 Continue → Lesson 9. D10 lesson 7 → "Quiz · 4 questions". | Leo |
| 4 | high | D14 offline 91:870 | Invented capability: "Pages you opened earlier still work, and search covers those", "Search pages saved on this device", "We'll reload this page when the connection comes back". Offline caching isn't in the spec or components.md. | Plain and true: "You're offline. This page can't load until you're back online. Your progress is saved in this browser." Keep **Try again** (primary) + Docs home. Remove the offline search field unless Dev confirms a service worker. | Leo |
| 5 | med | D01 81:2, 81:404 | "Set up your plant · How-to · 20 min" points to a page that doesn't exist (no `administration/` content yet), and the 20 min is invented. "Product guides · 6 sections · Start with NCRs and 8Ds" and D10's "6 pages · 25 min" describe sections that have no pages yet. | Keep the job card but mark it **Coming soon** with no time until Tara writes it. On the Product guides card and D10, show "Coming soon" instead of page counts and minutes. Ask Tara for the real figures. | Zara (D01) · Leo (D10) |
| 6 | med | D01 81:2, D02 82:1147 | "4 of 6 **written** lessons done", "Not written yet", "16 min written", "Being written" (D10) are authoring words, not learner words. | "4 of 6 lessons done · 4 more coming". On coming-soon cards, use only the **Coming soon** pill; drop the "Planned · Not written yet" meta. "Planned" is reserved for sub-applications, so on a lesson card it confuses. | Zara · Leo (D10) |
| 7 | med | D01 81:2 | Two search fields above the fold; Iris "Ask the docs" and cobalt "Continue" are both filled. | Pick one: keep the hero search on D01 and hide the top-bar search field on the home only (keep ⌘K), **or** drop the hero search. Make the top-bar "Ask the docs" a ghost/outline Iris button so "Continue" (returning) and "Start the quick start" (first visit) are the only primaries. | Zara |
| 8 | med | D11 85:8635, D12 88:8764, 88:9120 | "PR" initials avatar is placeholder content. | Use the signed-in avatar from the Top bar "Signed in" variant with the demo user's real initials from the seed data, or drop the avatar in the question bubble (the question needs no avatar). | Leo |
| 9 | low | D06 85:5154 | TryIt shows the live **Open the demo plant** button as the default, but the public demo sandbox doesn't exist yet (components.md "Open"). | Keep it, and add a frame (or note on the frame) showing Mode=Recording as the launch state, so Dev knows what ships first. | Zara |
| 10 | low | D09 84:1524 | "Try a shorter word, or check the glossary." The glossary isn't a link. | Make "glossary" a link to D08. | Leo |
| 11 | low | D05 84:8965 | "You need 4 of 4 to pass" is right (80% of 4) but reads harsh. | "You need 4 of 4 to pass this one. Read 'Start and stop points' again, then try again." Fine as is if space is tight. | Zara |
| 12 | low | D02 82:1147 | Module 1 lesson titles (1–3) and lesson 10 aren't in `content/docs` yet. | Confirm titles with Tara's content plan before handoff. | Zara |

## What's working (keep)
- D03/D04/D06 copy is Tara's text, untouched, and the goal line + type + time header is exactly problem 2's fix.
- D05: "Not quite" + the why text + Try again; the passed screen says "Your score is saved in this browser". That's the calm, honest tone the brief asked for.
- D10: "Planned, not built yet … this page has no screens and no steps", plus "What exists today" and "Learn the ideas now". It is a model for honest scope.
- D12 not-covered: "No published page explains an SAP connection, so it won't guess" + "No plant data is sent". This builds trust with evaluators.
- D14 404: the mistyped path in mono and the slug words pre-filled in search follow NN/g's rules.
