# What Process Builder and Desktop Client are, and what that changes in Studio

22 Dec 2026 · Maya, Rohan, Sanjay. Public pages only: vendor and partner pages, review sites, job adverts, one paper.
Nothing from Swatantra's work. A third-party site hosting vendor implementation guides turned up in search and was **not opened**: those guides may be licensed.

## Process Builder: the engineer's tool

| Question | What public sources say |
|---|---|
| What is it? | The part of DELMIA Apriso where processes are modelled and built: a visual logic designer plus a WYSIWYG screen editor [1][2] |
| Why do plants use it? | To fit the MES to their own process and change it without waiting for a new product release; to share one process across plants [1][2] |
| Who uses it? | "Highly qualified and well-trained specialists" [2]. Job adverts ask for Process Builder plus SQL, C#, JavaScript, testing and deployment, often 4 to 10+ years' experience [3] |
| How? | Drag blocks into steps; wire one block's output to another's input. Wiring across steps creates a session variable automatically. Add SQL queries, C#/JavaScript formulas and HTML screens. Reuse ready-made components and controls (checklist, gauge, work instruction, defect) [2] |
| Then? | Versions are managed and rolled out to plants with a separate tool, Global Process Manager [1][3] |

**The gap:** the vendor says "without coding" [1]; the partner article and the job adverts describe SQL, C#, JavaScript and HTML work [2][3].

## Desktop Client: the operator's tool

**Public information is thin.** A 2020 user-group overview lists a desktop client and a mobile client, by supported operating system. We saw it only as a search summary [4]. No public page we found shows its screens or a working day in it.
What public pages do say about the operator's side: processes dispatch tasks to the right operator, place and time [1]; screens carry work instructions, checklists, gauges, defect entry and attachments [2].

## What users complain about

- Steep learning curve, a lot of training, heavy configuration for standard cases (review sites, few reviews, seen as search summaries) [5]
- UI called dated next to newer MES products [5]
- We found **no** public evidence that it is slow, and no click counts. "People waste time" is Swatantra's view; Demo MES's classic path log has to measure it.
- A 2024 paper says the mental load of MES screens on operators is under-researched [6]

## What changes in Studio

| Finding | Design change |
|---|---|
| Hidden wiring: variables appear on their own when steps are linked | **Variables become visible.** Explain gets a "Where does this value come from?" view: click a variable and every step that sets or reads it lights up |
| One step mixes blocks, SQL, code and screen | **One step, one card, four tabs in plain words:** What it does · Data · Rules · Screen. Code is shown, explained and never hidden |
| Only trained specialists can change it | **Two levels:** a process engineer asks in English and sees the difference; the specialist opens the detail |
| Building, testing and rollout are separate jobs | **One change, one page:** draft → checks → replay → approval → hand-over, as a single timeline |
| Ready-made blocks already exist | Studio suggests **the plant's own existing blocks first**, and never a new one when one fits |
| Operator screens are lists of tools and forms | Floor helper shows **one task at a time**: what to do, why, one button (48 px) |
| Nobody has published the wasted time | S0 measures it: steps, clicks and minutes for 10 routine tasks, before we claim any saving |

## Still unknown: ask real users
1. Which five tasks do operators repeat most in a shift?
2. How long does a small change take, from request to live?
3. What do engineers open first when a station misbehaves?

Answers must come from people free to share them, not from an employer's or client's confidential material.

## Correction to the product brief
The brief left out the "inside" of Apriso because we couldn't tell what was public. Some of it is: block wiring, automatic session variables, the SQL and formula editors are in a partner's public article [2]. The runtime internals in the earlier spec are still unconfirmed and stay out.

## Sources
1. https://www.3ds.com/products/delmia/apriso/center-excellence (vendor, read)
2. https://www.andea.com/resources/blog/process-builder-in-delmia-apriso-how-its-key-features-increase-your-control-of-manufacturing-processes-at-decreased-cost/ (partner, read)
3. Job adverts on Dice, CareerBuilder and Greenhouse (search summary only)
4. https://techniasoftware.plmif.org/wp-content/uploads/sites/3/2020/10/AES-Introduction-to-DELMIA-Apriso-Infrastructure-Hardware-and-Virtualization.pdf and the overview beside it (search summary only)
5. https://softwareconnect.com/reviews/delmia-apriso/ , https://www.trustradius.com/reviews/delmia-apriso-2023-12-15-08-45-49 , https://www.rfp.wiki/vendors/delmia-apriso (search summary only)
6. https://www.mdpi.com/2075-1702/12/3/195 (opening sections read)
