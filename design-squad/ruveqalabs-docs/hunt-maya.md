# ② HUNT: Maya (UX lens: best UX for a product docs and learning platform)

Date: 2026-12-06 · Time-box: 12 searches/fetches · Sources read by WebFetch/WebSearch.
No screenshots taken (text-only fetches); visual detail below comes from page structure
and from what I know of the shipped products. Lines marked *(assumption)* were not seen in this hunt's fetches.

Scoring: Fit / Clarity / Craft / Freshness / Feasibility, 1–5 each. Kept only ≥ 18/25.

---

### Diátaxis: the four page types as the docs' backbone   score 23/25 (5/5/4/4/5)
URL: https://diataxis.fr/
What's great: four doc types (tutorial, how-to, reference, explanation), each meeting a different need, and the docs organised around those needs. Its own home is a short overview, one "Start here" primer, then links grouped by purpose (applied first, theory after). Tara's frontmatter `type:` field already maps 1:1 to this, plus `lesson` and `release-note`.
Use it for: D01-home (group cards by the reader's need, not by our org chart), D06/D07/D08 (each page *looks* like its type: tutorial = Steps + progress, explanation = Diagram + prose, reference = scan-first A–Z), page header (a small type label: "Tutorial · 15 min").
Avoid from it: showing the 2×2 Diátaxis map to readers. It is a writing framework, not navigation.

### Next.js Learn: course overview → chapter   score 22/25 (5/5/4/4/4)
URL: https://nextjs.org/learn/dashboard-app
What's great: the overview has one primary CTA ("Start Chapter 1"), a **Next up** block (chapter number, title, one-line outcome), a plain list of what you'll learn, and prerequisites before the start button. Sign-in is offered only to *save* progress, with honest copy: "Progress isn't tracked until you sign in". A "Was this helpful?" box sits at the foot.
Use it for: D02-learn-track (one "Continue: Lesson 5 · 10 min" CTA + Next up block, prerequisites line), D01 ("continue where you left off" card), the visitor note. We go one better: visitors' progress *is* kept in the browser, so our copy is "Progress saved in this browser. Sign in to keep it on any device."
Avoid from it: making progress depend on sign-in. Our evaluators read without an account.

### Stripe Docs: home by job, then by product   score 21/25 (5/4/5/3/4)
URL: https://docs.stripe.com/
What's great: the home opens with **Start here** and a short list of *outcomes* ("Accept payments online", "Collect payments with invoices") before a **Browse by product** grid grouped under plain category headings. Task verbs first, product names second. Also offers the page to agents/terminal, a sign of 2026 docs going machine-readable.
Use it for: D01-home: the top row is jobs ("Run your first 8D", "Learn the 8D method", "Trace a suspect lot", "Set up your plant") and only then the four nav groups (Start here / Using Ruveqalabs today / Planned / Look things up) as a browse grid. D10-planned (Planned modules sit in the same grid with a status pill, not hidden).
Avoid from it: the sheer density of product links. We have 13 sections; show them all but with one-line descriptions, not 40 links.

### Supabase Docs: home layout + ⌘K + Ask AI in the top bar   score 20/25 (4/4/4/4/4)
URL: https://supabase.com/docs
What's great: the top bar holds search (Ctrl+K), **Ask AI** and Sign up side by side; the home is stacked sections of cards with one-line descriptions ("Build your backend", "Extend your database", "Use a client library"), each section a verb phrase. Getting started has its own left-nav group with quickstarts.
Use it for: D01 top bar (search field showing ⌘K hint, Ask the docs button in Iris, Sign in / avatar), D09-search trigger, section cards with a single descriptive line each.
Avoid from it: a marketing-style home that scrolls 8 sections. Ours should fit "Start here" and the Learn track above the fold at 1440×900.

### Kapa.ai: Ask AI in docs, with citations and "I don't know"   score 21/25 (5/4/4/5/3)
URL: https://docs.kapa.ai/integrations/website-widget/guides/best-practices · https://www.kapa.ai/library/how-to-make-an-ai-assistant-give-source-backed-answers
What's great: (1) several entry points: a header "Ask AI" button plus an in-page trigger; making it prominent increased usage (vendor-reported 200%+). (2) Keep the literal label "Ask AI" so nobody thinks it's a support ticket. (3) Answers grounded in the docs, with source pages cited, and an explicit "the sources don't mention X; perhaps you mean Y" instead of a guess. (4) "I don't know" answers flagged as a **content gap** for the docs owner.
Use it for: D12-ask-the-docs: answer with numbered citations → page cards; a "The docs don't cover this yet" state that offers search results + "Tell us what you needed" (feeds the same docs-feedback list as `<Feedback>`). D09: "Ask the docs about '…'" as the last row in search results, so search and AI share one entry. Label: "Ask the docs" (Iris, AI icon), never a chat bubble.
Avoid from it: high-contrast floating launcher colours. Iris only, quiet chrome. Don't add a floating bubble *and* a header button *and* a hero on a reading surface. Two entry points are enough (top bar + search overlay).

### Brilliant: question first, explanatory feedback   score 20/25 (4/4/5/4/3)
URL: https://brilliant.org/resources/choosing-brilliant/how-brilliant-teaches-math/ · https://brilliant.org/practice/guides/trust-and-methodology/
What's great: wrong answers get an explanation of *why*, not a red X; learners are encouraged to read the explanation even when right. Focus moves to the feedback after an answer, status changes are announced, and colour always comes with text or a symbol.
Use it for: D05-quiz: after **Check**, show icon + word ("Right" / "Not quite") + the `why` text *on both outcomes*; focus moves to the result; **Try again** only on wrong. D04 Playground `suspect-range`: the live warning ("Serial … is outside your range and could reach the customer") is this same idea: feedback while the reasoning is fresh.
Avoid from it: streaks, hearts, XP, mascots (and Duolingo-style gamification). The brief says "not a game"; plant engineers want competence, not confetti. The end screen is a score + "You passed" + next lesson.

### Mintlify: Steps component (and the MDX component kit)   score 19/25 (4/4/4/4/3)
URL: https://www.mintlify.com/docs/components/steps
What's great: Steps as a vertical timeline with numbered markers and a connecting line; each step has a title, optional description and an anchor id; in plain-Markdown view it falls back to a numbered list (same as our no-JS rule).
Use it for: D06-quick-start: numbered timeline markers that turn into a check when **Done** is ticked; a sticky "2 of 6 done" bar at the top of the Steps block; per-step anchor so a link can land on step 4; **Start over** as a quiet text link.
Avoid from it: too many marker/variant options. One Steps style is enough.

### MDN Glossary: A–Z with filter, stable slugs   score 19/25 (4/4/3/3/5)
URL: https://developer.mozilla.org/en-US/docs/Glossary
What's great: a filter box above an alphabetical list; display name and slug can differ ("Client-side rendering (CSR)" → `/Glossary/CSR`); ambiguous terms get one sub-entry per sense; footer shows last updated + "Report a problem".
Use it for: D08-glossary: filter field + A–Z jump bar + entries as heading-with-anchor (`#ncr`), acronym in the heading ("NCR (nonconformance report)"); "Used in: The 8D method · Quick start" back-links *(our addition)*; Term popover (D03) links to `#id`. Footer: Updated date + "Report a problem" = our Feedback.
Avoid from it: one page per term (614 pages). We have 23 entries: one page with anchors.

### Linear Method: numbered, terse principles   score 18/25 (3/4/5/3/3)
URL: https://linear.app/method
What's great: a short index with decimal numbering (1.1 to 3.6) that gives every page a stable, sayable reference; titles are verb phrases; copy is short and declarative. Reads like a calm book, not a help center.
Use it for: D02-learn-track: number lessons by module ("2.1 The 8D method") so people can say "do lesson 2.1 before Monday"; D03/D04 tone: short headings, one idea per section.
Avoid from it: the aspirational/manifesto voice. Ours is plain, practical, plant-floor.

### NN/g on error pages (404)   score 18/25 (4/5/3/2/4)
URL: https://www.nngroup.com/alertbox/404_improvement.html (via secondary summaries; primary page only partly visible)
What's great: error messages must be plain language, say exactly what went wrong, and say what to do next; a 404 must offer search and navigation, not a dead end.
Use it for: D14-404: "We can't find that page" + the path they asked for in mono + search field pre-filled with the slug words + 3 likely pages (closest matches) + link to Docs home. Offline/error: "This page didn't load. Your progress is safe in this browser." + **Try again**.
Avoid from it: jokes or illustrations on the error page. A calm reference doesn't joke about broken links.

---

## Picks per screen (for the Best-Of Board)

| Screen | Steal |
|---|---|
| D01 home | Stripe jobs-first row + Diátaxis grouping by need + Supabase card grid with one-line descriptions + Next.js "continue" card |
| D02 Learn track | Next.js single CTA + Next up block + Linear decimal numbering; per-lesson time + state (not started / in progress / done + quiz %) |
| D03/D04 lesson | goal line + time in header (Next.js), Brilliant live feedback in Playgrounds, MDN-style Term → glossary anchor |
| D05 quiz | Brilliant explain-on-both-outcomes, focus to feedback, icon + word; no gamification |
| D06 tutorial | Mintlify timeline Steps + sticky progress + Start over |
| D08 glossary | MDN filter + A–Z + anchors + "Report a problem" |
| D09 search | Supabase ⌘K in top bar; results grouped by section; last row "Ask the docs" (Kapa) |
| D10 planned | Stripe browse grid with status pill; one overview, honest "Planned" |
| D12 ask | Kapa citations + "docs don't cover this" + content-gap flag |
| D14 404/offline | NN/g plain / precise / constructive + search |
