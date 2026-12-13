# Docs content review (2026-12-13)

By Tara (Head of Docs), with Devika and Omar. Scope: the **content** of the Docs tab (what we
write, how much, how well), not the site design. For Swatantra to choose from.

## Where we are

| Measure | Today |
| --- | --- |
| Published pages | 14: product 4, quality 8, MES 2 |
| Pages about the live product | 2 (What is Ruveqalabs, Quick start). Glossary and one Roadmap page make up the rest |
| Live screens with no docs page | NCR list, Raise an NCR (guided flow with import), MES import (map, validate, done), containment, sign-in (Employee ID, activate, invite, forgot password, plant picker), admin, audit, documents, Ask |
| Open `[!TODO] Confirm` notes | 16, on 11 of the 14 pages. Most wait on screens that now exist |
| Glossary | 26 terms |
| Average sentence length | 13–18 words (good); 59 sentences over 25 words |
| Words that point by position ("above", "below") | 4 in body text |

**The main finding:** your brief said "Ruveqalabs docs" is *the actual real docs*. Today it
has the fewest pages. The quality and MES teaching pages are in good shape, but someone
using the live app can't find out how to raise an NCR, fix an import error or sign in.

## What the research says

| Source | What it says | What it means for us |
| --- | --- | --- |
| Nielsen Norman Group, heuristic 10; Microsoft Windows UX guide | Help should be task-based, not feature-based, list concrete steps, and be easy to search | Product pages should be named after tasks ("Fix import errors"), not screens ("The Validate screen") |
| Stripe, as the usual benchmark | Real data in examples, and error docs that give the fix | Each import error type gets its cause and fix; examples use the BRK-220 data, not placeholders |
| Worked-example research (Sweller; MIT Teaching + Learning Lab) | Novices learn faster from studying a full worked example, then trying a similar case. Watching passively doesn't work, and the benefit fades as readers become expert | One BRK-220 case, solved end to end, is our strongest teaching tool. Point each concept page to "try it on the demo plant" (a link, not a quiz) |
| ASD-STE100 Simplified Technical English (an international standard since 2025); Google's "Write for a global audience" | Short sentences, one word for one meaning, no "above / below", no idioms or cultural references | A light house version for second-language readers, and a term list |
| ASQ CQE body of knowledge; AIAG core tools (APQP, PPAP, FMEA, MSA, SPC, control plan) | The recognised map of what a quality engineer must know | Check our quality plan against it: we cover most of it, but we're missing design of experiments and supplier quality |
| MESA-11 model; ISA-95 Part 3 (production, quality, maintenance and inventory operations) | The recognised list of MES functions | Our MES plan misses **maintenance and tool management**, **training and qualification records** and **change records**. In the demo case, those hold the root cause (the T-42 die regrind) and the escape cause (OP29's expired inspection cert) |
| Docs metrics (Document360, Docsy, Mintlify) | Watch searches with no results, and treat "Was this page helpful?" as a direction, not proof | Review the zero-result searches each month and write the missing pages |

## Recommendations, ranked

### 1. Document the live product first (Omar, with Tara)

Write task pages for what customers can use today, in this order:

1. **Sign in with your Employee ID** (and activate an invite, reset your password, pick a plant).
2. **Raise an NCR** (the guided flow, including the import step).
3. **Import MES data** and **Fix import errors**: one entry for each of the error and warning types in the demo file (22 errors, 164 warnings), each with its cause and fix.
4. **Find the suspect range** and **Contain suspect parts** (Slice 2).
5. **The NCR list**: statuses, filters and the peek panel.

Then resolve the 16 Confirm notes against the real screens. **Done when:** every live screen
has at least one how-to, and no published page has a Confirm note about a live screen.
Needs our own screenshots (from the demo tenant), not web images.

### 2. One worked case, start to finish (Devika)

A hub page: **"The BRK-220 cracked brackets: a full investigation"**. It follows the demo plant
from the customer complaint (CC-2026-118) to closing. Each step links to the concept page that
explains it and the product page that shows how to do it in Ruveqalabs. It uses the false leads
in the demo data, so readers learn what *not* to conclude:
- the ST10 slug alarm
- the ST30 punch refit
- the coil swap that didn't stop the cracks

**Done when:** every quality and product page is linked from one step of the case. No quiz:
the case ends with "open the demo plant and try it yourself".

### 3. Fill the content gaps the benchmarks show (Devika, MES facts from Rohan)

Add to `STRUCTURE.md`:
- **Quality, Problem solving:** *Verify a root cause: simple experiments (DOE light)*. D4 asks for proof, and we don't teach how.
- **Quality, Prevention:** *Supplier quality and incoming inspection*.
- **MES, Production data:** *Tool and die records*, *Training and qualification records*, *Change records*. They follow MESA-11 and ISA-95, and they're where the demo case's two causes are hidden.

### 4. Write for second-language readers (Tara)

A one-page house rule set, taken from ASD-STE100 and Google's global-audience guide:
- At most 20 words per sentence in steps, and 25 elsewhere.
- One word for one meaning, with a term list (for example, always "suspect range", never "suspect window").
- No "above / below"; name the thing instead.
- Active voice, and no idioms.

Then do an edit pass on the 59 long sentences and the 4 position words. **Done when:** a small
script in `scripts/` reports zero issues on every page.

### 5. Reference pages people keep open (Tara, Devika)

Printable one-page references for the plant floor:
- 8D report fields
- 5W2H and is / is not template
- control chart rules
- Cp / Cpk formulas
- the demo plant's defect codes and stations

Grow the glossary from 26 terms to about 80, one for each term used on any page.

### 6. Keep it current (Omar)

- **What's new:** one entry for each product slice, written when the slice ships.
- **Search:** each month, check the searches that found nothing and add the missing pages or glossary terms.
- **Feedback:** treat "Was this page helpful?" votes as a direction, not proof.

## What we'd do first

**Recommendation 1, then 2**, one page at a time (WIP = 1). Recommendation 1 makes the real
docs real. Recommendation 2 turns the teaching pages we already have into one story. The other
four can follow alongside new pages.

## Sources

- Nielsen Norman Group, Help and documentation: https://www.nngroup.com/articles/help-and-documentation/
- Microsoft Windows UX guide, Help: https://learn.microsoft.com/en-us/windows/win32/uxguide/winenv-help
- Stripe docs teardown (Moesif): https://www.moesif.com/blog/best-practices/api-product-management/the-stripe-developer-experience-and-docs-teardown/
- Worked examples, MIT Teaching + Learning Lab: https://tll.mit.edu/teaching-resources/how-people-learn/worked-examples/
- Worked-example effect: https://en.wikipedia.org/wiki/Worked-example_effect
- ASD-STE100 Simplified Technical English: https://asd-ste100.org/about_STE.html
- Google developer style guide, Write for a global audience: https://developers.google.com/style/translation
- Diátaxis, Start here: https://www.diataxis.fr/start-here/
- ASQ Certified Quality Engineer: https://www.asq.org/cert/quality-engineer
- AIAG Quality Core Tools: https://aiag.org/quality/quality-core-tools
- Manufacturing execution system (MESA-11, ISA-95): https://en.wikipedia.org/wiki/Manufacturing_execution_system
- ISA-95 Part 3 preview: https://www.isa.org/getmedia/506c4c83-c2d3-4807-83e7-682fd98c17f8/ISA-95-00-03-2013-preview.pdf
- Zero-result searches as a docs metric: https://dev.to/missamarakay/why-i-love-zero-result-search-as-a-metric-and-you-should-too-3efj
- Docsy, feedback and analytics: https://www.docsy.dev/docs/content/feedback/
