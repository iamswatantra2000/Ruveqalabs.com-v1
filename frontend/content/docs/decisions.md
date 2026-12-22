# Docs decisions

Why the Docs tab content is shaped the way it is. Newest first. A changed decision gets a
new entry; old entries are not rewritten.

## 2026-12-12 — First web images

| Decision | Why |
| --- | --- |
| Images live in `public/docs-images/`, not `public/docs/` | Files under `/docs/...` share the page URL space, so the docs 404 check could catch them. A separate folder can't clash. Changes the folder named in the entry below. |
| Images go in through a `<Figure>` component with caption, author, licence and source props | Every image gets the same credit line, and a missing credit is a missing prop that is easy to spot in review. |
| Charts that come as transparent SVG are saved as PNG on white | Black lines on a transparent background disappear in dark mode. |
| The first seven images are all from Wikimedia Commons: three public domain, one CC0, one CC BY 4.0 and two CC BY-SA 3.0 | Licences checked through the Commons API. No vendor or brand-led images; the 1923 assembly line is a public-domain historical photo. |
| Product pages (What is Ruveqalabs, Quick start) get no web images | Their images should be our own screenshots once the screens are built. |

## 2026-12-12 — Docs v2 structure (approved by Swatantra)

| Decision | Why |
| --- | --- |
| The Docs tab has three sections: Ruveqalabs docs (`product`), Quality intelligence (`quality`), MES intelligence (`mes`) | Swatantra found 13 sections, most of them empty, disorganised. Three sections match the three things a reader comes for: the product, quality methods and MES knowledge. |
| Groups live inside a section (frontmatter `group`), not as extra URL levels | Keeps URLs short (`/docs/<section>/<slug>`) and lets a page move between groups without breaking links. |
| A group with no published pages is hidden | Empty nav rows looked unfinished. A page appears when it is written. |
| No quizzes, tick-off steps, playgrounds, Academy, learning progress or lesson numbering | Swatantra asked for simple docs. Supersedes the 2026-12-06 decision "every page has something to do". |
| Kept: glossary hover terms, callouts, search, Ask the docs, "Was this page helpful?" | None of them tests the reader; they help people find and understand answers. |
| Clickable diagrams stay, with their part text readable below them | They explain rather than test, and still read without JavaScript. |
| Images from the web: openly licensed or public-domain only, downloaded into `public/docs-images/`, credited in the caption and in `image-credits.md` | Copyright, no broken links or tracking, works offline in plants. No vendor or employer material. |
| Old URLs (`/docs/learn/...`, `/docs/get-started/...`, `/docs/reference/...`, `/docs/planned/...`, `/docs/academy`) redirect permanently | Links already shared keep working. |

## 2026-12-06

| Decision | Why |
| --- | --- |
| The genealogy lesson is built around start and stop points | IATF 16949 clause 8.5.2.1 states the purpose of traceability as clear start and stop points for suspect product. It also ties the lesson to D3 containment and to the product's Affected range panel. |
| The lesson teaches backward tracing first, then forward | A real complaint runs in that order: find what the bad parts share, then find every other part it touched. |
| The suspect-range playground lets visitors drag the range themselves | Seeing a defective serial fall outside a range teaches "range too tight" better than text. Counting blocked parts teaches "range too wide". |
| The trace examples use `BR8001` and `ML-8815`, marked `[!TODO] Confirm` | Both come from the spec's example questions. The demo data must include them before publishing. |
| The MES lesson gives no time frame per ISA-95 level | Common training material says "seconds at level 2, shifts at level 3", but none of the sources read (ISA, Siemens, Wikipedia) state it. Unsourced facts stay out. |
| The MES lesson lists Ruveqalabs's seven record types with where each usually comes from | Ties the general MES lesson to the product's data model, and warns admins early that the change log and certifications often live outside the MES. |
| The MES lesson says plainly that Ruveqalabs is not an MES and never writes back | Evaluators often assume a quality tool replaces or controls plant systems; the spec's read-only rule is a selling point. |
| "Linked to is not caused by" teaches three traps (common cause, coincidence, reverse direction), not four | Bidirectional causation is rare on a production line and would lengthen the lesson without helping a quality engineer. |
| Proof of a cause is taught as four checks: timing, mechanism, other causes ruled out, test | Wikipedia's causal-analysis elements, with the test (ABS: controlled study; NIST: designed experiment) as the strongest. |
| The lesson gives an explicit wording table ("linked to" before proof, "caused" after) | The product's AI must word findings as links; teaching the same words to engineers keeps 8D reports and the product consistent. |
| The fishbone uses plain category names first (People, Machine, Material, Method, Measurement, Environment), with the 6M names beside them | Many readers use English as a second language; "Mother Nature" and "Manpower" are idioms. iSixSigma notes the plain names are common. |
| The 5-Why examples end at a process gap, never at a person | Matches 8D's aim (fix the system) and the product's D7 actions in the spec (first-off check, certification check). |
| The 5-Why lesson states its known weaknesses | Wikipedia documents them; telling learners why 8D pairs 5-Why with fishbone and data makes the method more trustworthy, not less. |
| The 5W2H lesson uses teaching numbers (37 of 480 parts, 20 November), marked `[!TODO] Confirm` | A D2 lesson without numbers can't teach "make it measurable"; the demo data doesn't exist yet, so the numbers must be aligned before publishing. |
| The 5W2H lesson teaches "How many" and notes "How much" as a variant | ASQ uses how many; AHRQ uses how much; customer templates differ. |
| The is / is not table uses four dimensions (what, where, when, extent) | Kepner-Tregoe's problem specification; extent covers "how many / how big" without repeating 5W2H. |
| The 8D lesson uses ASQ's step names (D0 Plan … D8 Congratulate your team) | ASQ is the most authoritative source we could read; customers' templates vary in wording, and the lesson says so. |
| D4 always teaches two root causes, occurrence and escape | Both ASQ (why it went unnoticed) and Global 8D (escape point) require it, and the product drafts both. |
| Diagram step text lives in the page as `<Part>` children, not in the diagram code | One copy of the words, editable by writers, and readable as a plain list without JavaScript. |
| The 8D lesson is order 4 in Learn, after the three Quality basics lessons | Matches the module order in the content plan; it links forward to the 5W2H lesson. |
| Pages are MDX in `frontend/content/docs/<section>/<slug>.mdx` | Approved by Swatantra. Lives next to the app that renders it; reviewable in pull requests. |
| One section per sub-application, plus Learn, Academy, Reference, What's new, Help | Swatantra asked for sub-sections per sub-application; Learn and Academy kept apart so how-tos stay short and the method can be learned without the product. |
| Only the 8D / CAPA Copilot gets full docs now; planned parts get one overview page each, marked Planned | It is the only part being built; we never document screens that don't exist. |
| Every page has something to do (quiz, tick-off steps, Try it, hover terms, feedback), and none of it needs sign-in | Swatantra asked for docs that are interactive with visitors; evaluators decide before they have an account. |
| Interactive parts are MDX components with plain-text content inside | Pages still read, print and index correctly if JavaScript fails; authors write content, not code. |
| `[!TODO] Confirm` callouts are hidden in production and must be gone before `status: published` | Unverified facts can sit in drafts without ever reaching a visitor. |
| Docs say laptop or floor tablet, never phone | The Auth system tab rules out phones on site; it overrides the older Application workflow tab. |
| All examples use the demo plant's bracket case (BRK-220, NCR-MNS-2026-014, Line 3) | One story across product pages and Learn lessons; matches the seeded demo tenant. |
| UI labels come from the spec until screens are built, each marked `[!TODO] Confirm` | Screens S08–S11 are still stubs; the spec is the best current source. |

## 2026-12-13 — Quality basics pages (Devika drafted, Tara edited)

| Decision | Why |
| --- | --- |
| Four pages: what quality means, specifications and tolerances, nonconformance and the NCR, cost of poor quality | The Quality basics group in STRUCTURE.md, in reading order; each links to the next and the last leads into the 8D method. |
| Every number comes from `database/seeds/demo_brk220/scenario.toml` (limits 160–195 kN at ST20, first force 196.4 kN, 529 of 1,246 above USL, 161 caught in-house, 525 / 448 / 112 by location, 14 returned) | The demo plant is now seeded, so teaching numbers can match what a reader sees in the app. Placeholder counts are no longer needed. |
| NCR statuses in the docs are only the live ones (Draft, Investigating, Contained); later ones stay behind a `[!TODO] Confirm` | Checked against `backend/app/modules/ncr/service.py`: Contained is set when the suspect range is confirmed, not when the tasks are done. |
| Cost examples have no money amounts | The demo data has none, and made-up costs would read like a claim about results. |
| Glossary gains `tolerance`, `nonconformance` and `copq` | First use of each on the new pages has a hover definition. |
| No ASQ or ISO links that block automatic checks are listed, except the two known pages (ISO 9001, ASQ cost of quality) | We can't verify the rest, and a dead "further reading" link costs trust. |

## 2026-12-13 — NCR and 8D content (Omar: product pages; Devika: quality pages; Tara: edit)

| Decision | Why |
| --- | --- |
| Five product pages, each in its sidebar group: NCRs (The NCR list, Raise an NCR, Read an NCR) and Trace and containment (Find the suspect range, Block suspect parts) | Swatantra: focus on NCRs and 8Ds, and follow the sidebar tree. These are the live screens, and they had no pages. |
| Every UI label, role and number checked against the code and the demo plant (`ncr/raise`, `workspace.tsx`, `queue.ts`, `core/permissions.py`, `answer_key.json`) | Product pages document only what exists. Roles: every role but auditor raises NCRs; QE and admin import; QE, quality head and plant head block stock. |
| Product pages use our own screenshots of the demo plant; `Figure` credit props made optional | Web images are for the real world; product pages show the product. |
| Quick start rewritten to the live flow (raise, range, block) | The old one described 8D drafting screens that don't exist yet. |
| 8D method and 5-Why use the seeded causes: T-42 regrind left R1.6 mm (drawing R2.0 ± 0.2), first-off checked sizes only; escape = one operator on press and crack check with an expired certificate | Replaces the placeholder "set up differently", so every page tells the demo plant's real story. |
| New page: Write an 8D report your customer accepts (Problem solving, order 5) | The research shows six common rejection reasons (operator error, broken why-chain, no escape cause, unproved cause, no proof of effectiveness, lesson kept to one line). |
| Customer deadlines given as "common, your customer's manual decides" (24 h / ~5 / ~10 working days) | Sources disagree on exact numbers, and OEMs set their own. |
| The "before you submit" list is a plain list, not checkboxes | Swatantra: no checks or tick-offs in the docs. |
| Nonconformance page gains dispositions (scrap, rework, repair, use as is, return to supplier) and the MRB | A core NCR concept that was missing. |
| Search results region made keyboard-focusable | More pages made the results scroll; axe requires the region to be reachable. |

## 2026-12-22 — Defect Pareto pages (Tara and Devika)

| Decision | Why |
| --- | --- |
| New group **Quality tools** under Ruveqalabs docs, after Trace and containment | Defect Pareto is not an NCR or a trace page, and Process capability, Supplier quality and Drift warnings need the same home. |
| The product page is a short guide; the teaching is a separate page under Quality control tools | One page, one type: the engineer who only wants to use it reads for 2 minutes. |
| The lesson reuses the Pareto chart image already in the docs | It is the right picture, and its licence is already recorded. |
| Every number is from the demo plant, weeks 46 to 49 | It matches the screenshots, and burrs are rising there, so the page can teach "biggest" against "rising". |
