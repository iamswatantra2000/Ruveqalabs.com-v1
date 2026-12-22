# MES team meeting · 22 Dec 2026 · gaps in the MES industry, and where AI helps

Asked by Swatantra: "organise a meeting with the MES team, discuss the gaps in the MES industry,
so we can bring AI to the table in MES."

Seats: Rohan (chair), Sanjay, Priya, Tanvi, Ingrid, Kavya. Invited: Nikhil (AI Architect) for AI
fit and cost, Elena (Trust) for the guardrails. Members spoke as voices in the session; no
subagents were run.
Employer boundary: public sources and our own fake plants only. Nothing from any employer, client
or MES vendor's licensed material.

## Frame (Rohan)
The question is not "where can we put an LLM". It is "**which gaps do MES users live with every day
that our data already reaches, and where would AI do better than plain code?**"
A good answer can be tested on our fake plants with an answer key. Numbers always come from code.
Every AI sentence is cited, and a person accepts it before it counts (ADR-017).

## What the industry says (research, timeboxed, sources below)
Most of these sources are vendor or analyst write-ups, so the numbers are directional.

| # | Gap | Evidence |
|---|---|---|
| 1 | **MES runs at one site but doesn't scale.** | 93% of manufacturers have MES somewhere; 28% enterprise-wide; 23% fully integrated with ERP, PLM, quality and OT (Rockwell 2026, n = 1,560) |
| 2 | **Data isn't usable as it comes.** | Only 26% of quality teams say their data is usable at once; about 1 in 4 still use paper or spreadsheets (Minitab 2025). Data quality and context are named the top block to AI (HiveMQ, Tulip) |
| 3 | **People act as "human middleware".** | Engineers gather evidence by hand across systems and lean on senior colleagues' memory (BioPhorum 2025; a Journal of Manufacturing Systems review of RCA) |
| 4 | **MES projects are slow and need custom work.** | 18 to 36 months to the first site's go-live; integrators needed even for small changes; poor master data (Tulip, Panorama, LNS) |
| 5 | **Skills gap.** | Workforce and skills have been a top-3 obstacle for five years (Rockwell) |
| 6 | **AI gets stuck in pilots.** | Chatbots trained on manuals disappoint; scaling needs MES and QMS data, audit trails and governance (IBM). Gartner 2026: AI pays off only with interoperability, observability and governance |

## What we already cover
- **Gap 3, for one complaint:** 8D, find cause and the cited D4 draft (29/29 on the simulated cases, D-019).
- **Gap 2, partly:** column matching (step 5) and defect-word cleaning ("cracked" → CRK-01) with fixed rules.
- **Gap 6, as a principle:** cited answers, evals in CI, audit trail.

## Round table

**Ingrid (Senior QE):**
- *Read:* QEs don't lose their time writing the 8D. They lose it putting the story together. Drift, Cpk, rejects, alarms and tool changes sit on six screens, and the QE joins them in their head.
- *Proposal:* an **investigation brief**. Station history done in code first, then AI writes "what changed before the defect started", each line cited.
- *Risk:* AI tells a nice story out of coincidences. The chance check (D-018) has to come before any sentence.

**Sanjay (integration):**
- *Read:* Gap 4 is why plants buy nothing. Every plant's export is different. Our fixed rules hit their limit on the 11 broken files (`demo_brk220/broken/`), and a real plant will be messier.
- *Proposal:* a **setup assistant**. AI suggests the column mapping, units, date format and defect-code mapping from the headers and a few sample rows; the plant admin confirms each one.
- *Risk:* a wrong mapping that nobody notices. The import health report must show every AI suggestion as "suggested" until a person confirms it.

**Kavya (Junior QE):**
- *Read:* when I get a crack complaint, I don't know that the same thing happened on Line 1 two months ago. The person who knew has moved on (gaps 1 and 5).
- *Proposal:* **similar past cases**. When an NCR opens, show the 3 closest closed 8Ds with their cause and what fixed it.
- *Risk:* it shows a case that only looks similar. It has to say why it matched (same defect, same station type, same tool change).

**Priya (data and genealogy):**
- *Read:* everything above needs a timeline per station that already joins all 7 tables. Today each tool reads its own slice.
- *Proposal:* build Station history as the shared read through `mesdata`'s service, with no new tables. The AI features then sit on top of it.
- *Risk:* speed. Capability detail already takes 0.7 to 1 s, and a timeline across 7 tables could be slower. Time it on MNS before any screen work.

**Tanvi (fake plants):**
- *Read:* every idea can be tested without a real plant.
  - Investigation brief: the planted events are the answer key.
  - Setup assistant: the 11 broken files plus 5 new export layouts.
  - Similar cases: the 30 eval cases become a library of closed 8Ds.
- *Proposal:* do the second plant (HSG-40 with measurements and defect codes) first, so nothing is tuned to BRK-220 alone.
- *Risk:* a library of fake cases is cleaner than real 8Ds. Add messy, half-written cases on purpose.

**Rohan (chair):**
- *Read:* the brief and the setup assistant meet gaps 3 and 4, the two that cost plants the most.
- *Proposal:* similar cases comes third, because it needs many closed 8Ds and those only pile up once plants use the app.
- *Risk:* **PFMEA and closing the loop (D7)** is the real prize. It turns a solved problem into prevention and leads to Rlabs Studio. But it needs a new upload type, so it stays fourth.

**Nikhil (AI Architect), where AI does better than code:**

| Idea | AI or code | Model and cost (est.) |
|---|---|---|
| Station history | **Code.** Joins and ordering. | none |
| Which alarms come before defects | **Code.** It's statistics (the chance check), not language. Fold it into find cause. | none |
| Investigation brief | AI writes the words; code picks the events | Sonnet tier, about $0.02 per brief (same shape as D4) |
| Setup assistant | AI matches names and meanings, which rules can't do | a small model is enough; once per plant per layout, cents |
| Similar past cases | embeddings plus pgvector (already in ADR-003); AI explains the match | embeddings are cheap; one short explain call |
| PFMEA gap finder | AI matches failure-mode text to defect codes | needs its own ADR and eval |

**Elena (guardrails):**
- Setup assistant: send headers and a few **masked** sample values, never whole files.
- Similar cases: only the tenant's own cases. Never show one company's case to another, not even anonymised, unless a contract says so.
- No idea names or ranks an operator or inspector.
- All of this runs on fake data until her gate passes (D-020 note).

## Recommendation (Rohan), with the disagreements left visible

| Rank | Gap | What we build | AI part | Proof on fake data |
|---|---|---|---|---|
| 1 | Human middleware (3) | **Station history**, then the **investigation brief** on top | AI writes the cited "what changed" story; code picks the events | Planted events in BRK-220 and HSG-40 as the answer key |
| 2 | Slow setup (4), unusable data (2) | **Setup assistant** for imports | AI suggests mappings; a person confirms each one | Mapping accuracy on the 11 broken files plus 5 new layouts |
| 3 | Lost knowledge (1, 5) | **Similar past cases** | Embeddings plus a cited "why it matched" | 30 eval cases plus messy ones; top-3 hit rate |
| 4 | Fix never becomes prevention | **PFMEA gap finder / D7 suggestions** | AI matches failure modes to real defects | Own plan and ADR |

**Before any of it:** finish Defect Pareto (the screens wait for Swatantra) and the second plant (Tanvi).

**Not now:**
- **Live MES connectors:** no pilot yet, and the employer boundary applies.
- **Predictive maintenance and OEE:** that's production, not quality, and the big vendors crowd it.
- **A chatbot over manuals:** IBM's example of what fails.
- **Operator screens:** that's Rlabs Studio, "later" (D-008).

**Disagreements:**
- **Sanjay** wants the setup assistant first: no plant gets past onboarding without it, and it's the sales answer to "18 to 36 months".
- **Kavya** wants similar cases earlier: it's what a junior QE needs most.
- **Ingrid and Priya** hold rank 1: it's where the QE's time goes, and it is also the "link them" step in D-020.

**Swatantra decides:** the order of ranks 1 and 2. Nothing is built until then.

## Sources
- [Rockwell 2026 survey: 93% have MES, 23% fully integrated (Automation.com)](https://www.automation.com/article/report-93-percent-manufacturers-mes-but-only-23-percent-fully-integrated)
- [Manufacturing Dive: most manufacturers struggle to scale MES](https://manufacturingdive.com/news/majority-manufacturers-struggle-scale-mes-rockwell-automation/825278)
- [BioProcess Online: closing the MES value gap (BioPhorum maturity, "human middleware")](https://www.bioprocessonline.com/doc/closing-the-mes-value-gap-why-technology-isn-t-the-problem-0001)
- [ARC: closing the MES reality gap](https://www.arcweb.com/industry-best-practices/closing-mes-reality-gap-requires-more-grounded-strategy)
- [Gartner 2026 Market Guide for MES, abstract](https://www.gartner.com/en/documents/7617465)
- [Siemens summary of the Gartner 2026 guide (vendor)](https://blogs.sw.siemens.com/opcenter/2026-gartner-market-guide-for-manufacturing-execution-systems-how-ai-is-shaping-mes-and-where-opcenter-adds-customer-value/)
- [Minitab State of Quality 2025](https://info.minitab.com/en-gb/the-state-of-quality-manufacturing-report)
- [Siloed data slows root-cause investigations (JMS review, summarised)](https://constructionreviewonline.com/knowhow/root-cause-analysis-for-manufacturing-defects-why-siloed-data-slows-investigations/)
- [HiveMQ: most manufacturing data isn't AI-ready (vendor)](https://hivemq.com/blog/most-manufacturing-data-isnt-ai-ready-fix-data-foundation-not-model)
- [Tulip: why MES adoption fails at scale (vendor)](https://tulip.co/blog/why-mes-adoption-fails-at-scale/)
- [Panorama Consulting: top reasons for MES failure](https://www.panorama-consulting.com/top-reasons-for-mes-failure-and-why-executives-miss-them-early/)
- [IBM: scaling beyond generative AI pilots in manufacturing](https://ibm.com/think/insights/5-steps-scale-beyond-generative-ai-pilots-manufacturing)

## Follow-up question from Swatantra: an AI layer instead of Process Builder and Desktop Client?
> "Can we do something with AI in tools like Process Builder and Desktop Client? Remove these
> platforms and create an AI platform, so a user connects to Apriso and does tasks in simple English?"

**Boundary first (Rohan):** the team has never used Process Builder or Desktop Client, and must not
use anything Swatantra knows of them from work. Everything below is from public pages. Any Apriso
connection needs its licensed interfaces and a client's licence, which is D-008's start condition
(contract and Apriso licence terms checked first).

**What exists in public:** Dassault is adding natural-language "virtual companions" to DELMIA. A
third party (Andea, AprisoIQ) already sells plain-English questions over Apriso data. A 2025 paper
("Chat with MES", Journal of Manufacturing Systems) runs an MES through an LLM agent and calls
transactions the hard part. So **chat over one vendor's MES is already crowded**, and the vendor
itself is building it.

**Three levels, very different risk:**

| Level | Example | Verdict |
|---|---|---|
| Ask (read) | "How many lots are on hold on line 3?" | Safe; we already do it on files (Traceability Q&A, Quality agent) |
| Do (one transaction) | "Put lot L-123 on hold", "assign the sort task to B shift" | Possible: AI fills a fixed action, shows a card, **a person taps confirm**, the MES still validates. Never release, scrap or disposition parts by AI alone |
| Build (what Process Builder does) | "Add a torque check at ST20 that stops parts under 24 Nm" | That is Rlabs Studio (D-008): AI drafts, replays on past data, an engineer reviews, the architect or head approves. Never a replacement that changes production on its own |

**Voices:**
- **Rohan:** don't tie it to Apriso. Use ISA-95 / B2MML actions with one adapter per MES. Our edge is the quality loop across any MES, not chat over one vendor.
- **Sanjay:** an agent calls a short list of typed actions through the MES's own services, never free writes. Floor operators work by tablet, scanner and one tap, often with gloves, and phones aren't allowed. Typing English is not faster for them.
- **Ingrid:** supervisors and QEs gain most, because they hop between screens. Operators need one tap, not a chat. AI never decides what happens to a suspect part.
- **Kavya:** English helps most with rare tasks people forget, like splitting a lot or reprinting a label.
- **Elena:** writes are the biggest risk. Text in a remark field could trick the agent into acting (prompt injection). The agent acts only with the user's own rights, records every action, and keeps IATF change control. Nothing writes to a client's MES before her gate.
- **Nikhil:** the LLM chooses from typed tools; code checks every parameter; dry run, then confirm. No action happens on its own. Test it on an action set with an answer key.
- **Priya and Tanvi:** we can build our own **fake MES** (ISA-95 objects, our data) to prove "Do" without touching Apriso.

**Recommendation (Rohan):**
1. Don't remove Process Builder or Desktop Client, and don't build "Apriso chat" now.
2. Do: Ask is built → **Do with confirm** for a few quality actions *inside Ruveqalabs* (hold a lot, raise an NCR from an answer, assign a containment task) → Build = Rlabs Studio, later, under D-008's approval rule.
3. Connecting to Apriso or any client MES only when all three hold: the contract and licence check is done, a client who owns the licence asks, and Elena's gate has passed.

**Disagreement:** Sanjay would prototype "Do" against the fake MES now; Rohan and Elena say after the quality tools (D-020).

Sources: [DELMIA virtual companions (3DS blog)](https://blog.3ds.com/brands/delmia/virtual-companions-turn-industrial-ai-into-trusted-industrial-action/) · [What's new in DELMIA R2027x](https://www.3ds.com/products/delmia/3dexperience-delmia/latest-release) · [AprisoIQ (Andea)](https://www.andea.com/delmia-software/aprisoiq-ai-chatbot-for-ai-enhanced-mes-in-manufacturing) · [Chat with MES, JMS 2025](https://www.comp.hkbu.edu.hk/~henrydai/pubs/Chat_with_MES-JMS2025.pdf) · [MESA: from chatbots to action (Automation World)](https://www.automationworld.com/analytics/article/55358665/mesa-international-moving-ai-from-chatbots-to-action-in-manufacturing) · [Five controls before AI agents act](https://manufacturing-today.com/tech-brief/ai-agent-security-manufacturing-controls/)
