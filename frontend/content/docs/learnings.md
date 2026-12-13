# Docs learnings

What we learned while writing the docs. Separate from decisions. Newest first.

## 2026-12-06

- The DNV IATF comparison matrix PDF can't be read through the web fetch. Download it and extract the text locally with pypdf. It also has the IATF 10.2.3 problem-solving requirements, useful for a later "IATF 16949 in plain words" lesson.
- IATF 16949 asks for traceability by manufactured lot as a minimum, not by serial. Docs must not say serial traceability is required.

- ISA's own ISA-95 page (isa.org) loads for automated fetches, unlike asq.org. It gives the official name (Enterprise-Control System Integration) and the IEC 62264 link.
- Wikipedia's ANSI/ISA-95 article doesn't list the levels and gives different part dates from ISA. For ISA-95 facts, use isa.org first.
- The spec's common data model (7 tables, serial_no or lot + timestamp as key, good parts included) is the clearest bridge from the Learn track to the Data and imports section. The admin pages should reuse the same table.

- Module 2 (Solving problems with 8D) is now complete as drafts: 8D method, 5W2H and is / is not, 5-Why and fishbone, linked is not caused. Module 1 (Quality basics, orders 1–3) is not written yet, so `8d-method` is order 4 with nothing before it in Learn.
- The spec's prerequisites tab asks for AI output phrased as "linked to", not "caused by". The lesson states this as product behaviour behind a `[!TODO] Confirm`; check it against the real panel wording when S10 is built.
- A teaching "what if" that contradicts the running case (new steel lot in the same shift) must be labelled as a variation, or learners think the case changed.

- asq.org refuses automated fetches on every `quality-resources` page tried (8D, fishbone, five whys). Use its PDFs, or IHI, Wikipedia and iSixSigma, and look for an ASQ PDF of each tool before publishing.
- 5-Why's origin is attributed both to Sakichi Toyoda and to Taiichi Ohno. "Comes from Toyota, made widely known by Ohno" is accurate under both versions.
- The 8D, 5W2H and 5-Why lessons now tell one consistent story (die change, force rise, uncertified inspector, first-off check). Any change to the demo case must be made in all three.

- Sources disagree on the second H of 5W2H: ASQ says "how many", AHRQ says "how much". Teach one and name the other.
- Kepner-Tregoe's most common is / is not mistakes (thin "is not", "is not" as the opposite, "when" as only a date, vague distinctions) make a better teaching list than a generic "tips" section.
- The product's Good vs bad panel is a data-driven is / is not. That link is the clearest way to connect the Learn track to the product.

- asq.org pages refuse automated fetches (HTTP 403), but ASQ's PDFs download and read fine. The 8D sheet `ASQ-WQM26-01_EightDisciplines-8D.pdf` has all nine step names and short definitions.
- 8D's exact history is disputed (Wikipedia notes MIL-STD-1520C as a possible model). Only state what sources agree on: Ford published Team Oriented Problem Solving in 1987.
- The spec's sample case already contains real D7 actions (first-off check after tool change, tighter limits, a PFMEA row for "excess force after tool change"). Use the spec's case details rather than inventing new ones.

- The spec's Application workflow tab (phones for quality and plant heads) conflicts with the Auth system tab (no phones on site). Check the Auth tab first for anything about devices or sign-in.
- The spec names the status "In review" in Flow B's steps and "8D in review" in its state list. Pick one when the screen is built and fix the docs to match.
- The demo tenant seed (`backend/scripts/seed_demo_tenant.py`) has only the tenant, plant and one QE user; the BRK-220 data folder `database/seeds/demo_brk220` is still empty. Tutorials that rely on demo findings must stay `draft` until that data exists.
- "Try it in the demo plant" needs a public, resettable demo sandbox. It is the biggest dependency for interactive docs and isn't in the build plan yet.
- MDX treats `<` and `{` in text as code. Keep them out of prose; a grep over `*.mdx` catches them before the Dev Squad's build does.

## 2026-12-12 — Docs v2 restructure

- A nav built from planned sections showed 13 rows with mostly nothing behind them. Readers judge docs by the nav first, so empty rows made the whole tab look unfinished. Now a group appears only once it has a page.
- Mixing "how to use the product" with "learn the method" in one track made both harder to find. Splitting by what the reader came for (product, quality, MES) fixed that without rewriting any page.
- Quizzes and playgrounds cost more to build and maintain than the pages they sat in, and the Founder didn't want them. The lesson text stood on its own once they were taken out.


## 2026-12-13 — Quality basics

- The demo scenario file is the best fact source for teaching pages: it pins every number and the answer key. describe-a-problem had placeholder counts (37 of 480); it now uses the seeded ones (14 returned, 161 rejected in-house, 1,246 suspect), and the two coil lots give the is / is not table a real "is not".
- Commons search turns up firearm gauges for "go / no-go gauge". Look at every image before using it; the file description alone isn't enough.
- A real-world photo works as a metaphor when no chart fits (the iceberg for hidden quality costs), as long as the caption says what it is.

## 2026-12-13 — NCR and 8D pages

- Walking the live flow taught more than the code: the plant's 164 crack rejects include background cracks from before the die change, so using them all gives no suspect range. That became a warning on Raise an NCR and a tip in the quick start.
- The browser pane screenshots at 800 px; a Playwright script at 2× scale gives sharp ones, and hiding `nextjs-portal` removes the dev badge.
- The first request for a new page can 404 while the proxy's search index refreshes; the second succeeds.
- A demo NCR (`NCR-MNS-2026-002`, CC-2026-118) was raised in the local tenant for the screenshots. It is left Investigating, so nothing was blocked.
