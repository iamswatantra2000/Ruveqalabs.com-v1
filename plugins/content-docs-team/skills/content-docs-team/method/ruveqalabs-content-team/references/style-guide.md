# Ruveqalabs docs style guide

## The voice in one line
A friendly senior quality engineer explaining Ruveqalabs to a smart colleague who is
short on time: professional, warm, plain and exact.

## Principles

1. **Plain first, precise second.** Say what something is in everyday words, then give
   the term. Define every term the first time it appears on a page, and link it to the
   glossary.
2. **Lead with the outcome.** The first sentence tells the reader what they'll be able to
   do or understand.
3. **Short.** Sentences under 20 words on average. Paragraphs of 1–3 sentences.
4. **"You" and active voice.** "Select **Start investigation**", not "The investigation
   can be started by…".
5. **Casual tone, exact content.** Contractions are fine (you'll, it's). Jokes, slang,
   idioms and emoji are not; many readers use English as a second language.
6. **Show, then tell.** An example, screenshot or diagram beats a paragraph.
7. **Respect the reader's expertise.** Quality engineers know 8D. Don't over-explain the
   domain in how-to pages; explain it in explanation pages.

## Words

| Use | Avoid |
|---|---|
| select, open, enter, choose | click on, hit, key in |
| sign in | log in, login (as a verb) |
| investigation | case, ticket (unless the UI uses them) |
| AI suggestion / suggested by AI | AI decided, the AI knows |
| defect, nonconformance (when the UI uses it) | issue, bug |
| plant, line, station, machine | site, thing |
| simply, just, easily, obviously | (never; they make struggling readers feel bad) |

Use the exact UI label in **bold**. Use `code style` only for values the reader types
or sees literally (IDs, field values, file names).

## Formatting

- Headings in sentence case. H1 = page title; H2 for sections; H3 rarely.
- Numbered lists for steps (one action per step; the result after the action:
  "Select **Save**. The investigation appears in **My work**.").
- Bullets for options and non-ordered items. Tables to compare.
- Callouts, sparingly, at most 3 per page:
  `> [!NOTE]` useful extra, `> [!TIP]` a faster way, `> [!WARNING]` risk of losing work
  or a wrong result, `> [!AI]` how the AI is involved and what the person still decides.
- Every screenshot: alt text describing what it shows, and the important area marked.
- Numbers, dates and units: digits ("3 machines"), ISO-like dates in examples
  (6 Dec 2026), SI units.

## Before and after

**Before:** "The Signal Analysis functionality facilitates the identification of
deviations in process parameters correlated with the occurrence of nonconformities."

**After:** "Signal analysis shows you which machine settings changed just before a
defect started. Those changes are the first places to look for the root cause."

**Before:** "In order to create a new 8D you should click on the button."

**After:** "To start an 8D, select **New investigation**."

## AI content

Ruveqalabs uses AI to suggest root causes and actions. Docs must always make clear:
what the AI looks at, that its output is a suggestion with evidence, and that a person
reviews and decides. Never describe the AI as certain or as replacing the engineer.
