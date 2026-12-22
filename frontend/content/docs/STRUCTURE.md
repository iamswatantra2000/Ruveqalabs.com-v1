# Docs structure v2 (approved by Swatantra, 2026-12-12)

Prepared 2026-12-12 by Tara (Head of Docs), with Devika and Omar.
Swatantra's brief: the Docs tab should have three sections and simple pages, with no quizzes
or checks, and images from the web.

```
Docs
├── Ruveqalabs docs          how to use the product (application docs)
├── Quality intelligence     quality control fundamentals, then quality intelligence
└── MES intelligence         the MES knowledge a Ruveqalabs user needs
```

**Done means:** every page sits in exactly one of the three sections. Each section has its own
landing page and left nav. No page contains a quiz, a tick-off, a playground, progress or the
Academy. Every concept page has at least one real image (photo, chart or diagram) whose source
and licence are recorded.

## What changes

| Today | v2 |
| --- | --- |
| 13 nav sections in 4 groups, most of them empty | 3 sections, each with 3 to 8 groups |
| "Learn quality and MES" is one numbered track of 10 lessons | Split by topic: quality pages → Quality intelligence, MES pages → MES intelligence |
| Academy, progress, "Lesson 4 of 10", mark complete | Removed |
| `<Quiz>`, `<Steps>` tick-offs, `<Playground>`, `<TryIt>` | Removed. Steps become a plain numbered list; playgrounds become a static chart |
| Clickable `<Diagram>` | Kept as a figure, with the part text printed below it |
| No photos | Images from the web on concept pages (rules below) |
| Kept as they are | `<Term>` glossary hover, callouts, search, Ask the docs, "Was this page helpful?" |

## 1. Ruveqalabs docs (the product)

Readers: quality engineers, supervisors, admins and IT. Pages are how-tos, reference and
short explanations. We document only screens that exist. Each planned module gets one
overview page under Roadmap.

| Group | Pages | Status |
| --- | --- | --- |
| **Get started** | What is Ruveqalabs · Quick start with the demo plant · How Ruveqalabs works (data in, AI drafts, you decide) | 2 exist, 1 new |
| **NCRs** | The NCR list ✓ · Raise an NCR ✓ · Read an NCR ✓ | live; written 2026-12-13 |
| **8D investigations** | Start an 8D · Describe the problem (D2) · Contain suspect parts (D3) · Find the root cause (D4) · Actions and close (D5–D8) · Export the 8D report | D3 is live (Slice 2); the rest wait for their screens |
| **Trace and containment** | Find the suspect range ✓ · Block suspect parts ✓ · Trace a part backward · Trace a lot forward · Release parts | range and block live (written 2026-12-13); tracing and release wait for their screens |
| **Quality tools** | Find your biggest defects (Defect Pareto) ✓ · Process capability · Supplier quality · Drift warnings | added 2026-12-22; one page per built tool |
| **Data and imports** | Import MES data · What data Ruveqalabs needs · Fix import errors | live (Slice 1), by Omar |
| **Administration** | Sign in · Users and roles · Plant setup · SSO | sign-in live; the rest are planned |
| **Security and trust** | Your data and tenancy · Read-only to your MES · How the AI uses your data · Audit trail | Omar, with Elena checking |
| **Roadmap** | One page per planned module (SPC drift early warning, …) | 1 exists |
| **Reference** | Glossary · What's new · Help and FAQ | glossary exists |

## 2. Quality intelligence

Readers: quality engineers new to the role, managers and evaluators. Pages are explanations
that use the BRK-220 bracket case as the running example. They are easy to read in any order,
and each ends with "How Ruveqalabs uses this".

| Group | Pages |
| --- | --- |
| **Quality basics** | What quality means on a production line ✓ · Specifications and tolerances ✓ · Nonconformance and the NCR ✓ · Cost of poor quality ✓ |
| **Quality control tools** | The 7 basic quality tools · Pareto charts ✓ · Check sheets and histograms · Inspection and sampling (AQL) · Measurement system analysis (gauge R&R) |
| **Statistics for quality** | Variation and its causes · SPC and control charts · Control chart rules · Process capability (Cp and Cpk) |
| **Problem solving** | The 8D method, D0 to D8 ✓ · Describe a problem with 5W2H and is / is not ✓ · 5-Why and the fishbone diagram ✓ · Linked to is not caused by ✓ · Write an 8D report your customer accepts ✓ · PDCA, DMAIC and 8D compared |
| **Prevention** | FMEA · Control plans · Poka-yoke (mistake-proofing) · CAPA |
| **Standards** | ISO 9001 and IATF 16949 in plain English · The automotive core tools (APQP, PPAP, FMEA, MSA, SPC) |
| **Quality intelligence** | What quality intelligence is · From reactive to predictive quality · Quality KPIs (PPM, first-pass yield, escapes) · What AI can and can't do in quality work |

✓ = already written; it moves here with its quiz and playground removed.

## 3. MES intelligence

Readers: quality engineers who use MES data, plant IT and evaluators. Vendor-neutral and
standards-based. No vendor screenshots or names (employer boundary).

| Group | Pages |
| --- | --- |
| **MES fundamentals** | What an MES is, and where it sits ✓ · The ISA-95 levels · MES, ERP, SCADA and QMS compared · What an MES records |
| **Production data** | Orders, routings and operations · Process parameters · Machine and tool events · Inspection results · OEE explained |
| **Traceability** | Genealogy and traceability ✓ · Serialised and lot-based production (Devika's next page) · Start and stop points (the suspect range) · Backward and forward tracing |
| **Getting data out of an MES** | Common export formats (CSV, database views, APIs) · ISA-95 / B2MML in brief · OPC UA in brief · Data quality problems and how to spot them |
| **MES data in Ruveqalabs** | The record types Ruveqalabs reads · Map your MES export · Why Ruveqalabs never writes back |

## Images from the web: rules

1. **Licence first.** We use only public-domain or openly licensed images (Wikimedia Commons
   CC BY / CC BY-SA / CC0, US government sources such as NIST). We never use images from
   vendors, blogs or stock sites, and never anything from Volkswagen, Scania, their suppliers
   or MES vendors.
2. **Download, don't hotlink.** Store images in `frontend/public/docs-images/<section>/<slug>-<n>.<ext>`.
   That avoids broken links and tracking, and works offline in plants.
3. **Credit every image.** The caption gives the source, author and licence, with a link.
   `frontend/content/docs/image-credits.md` lists every image.
4. **Alt text** says what the image shows, not what it is.
5. **Diagrams of our own** (8D, fishbone, ISA-95, genealogy) stay as our Signal-styled SVGs.
   Web images are for real-world things: parts, lines, gauges, control charts, inspection.

## URLs

`/docs/product/...`, `/docs/quality/...`, `/docs/mes/...`. Old URLs (`/docs/learn/8d-method`,
and others) redirect to their new homes.

## Who does what (WIP = 1)

| Order | Task | Owner | Done when |
| --- | --- | --- | --- |
| 1 | Approve this structure | Swatantra | "Approved" or changes |
| 2 | Three-section nav and landing pages; remove Academy, progress, quiz and playground UI; redirects | Maya → Ravi (Developers) | `/docs` shows 3 cards; the old URLs redirect; `make web-check` passes |
| 3 | Move the 9 existing pages and strip their quizzes, tick-offs and playgrounds | Tara | All pages render in their new sections; no `<Quiz` or `<Playground` is left |
| 4 | Add web images to the existing concept pages, plus the credits file | Devika | Each concept page has an image or more, all credited |
| 5 | Write the new pages, group by group (Quality basics first) | Devika (quality and MES), Omar (product, data, admin), Tara (edits and signs off) | Published page by page |

MES facts are checked by Rohan, product facts by Kiran, and security pages by Elena.
