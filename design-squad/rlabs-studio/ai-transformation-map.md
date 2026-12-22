# From two old tools to one AI app: where AI can take over the work

22 Dec 2026 · Rohan, Sanjay, Ingrid, Kavya (MES) · Kiran, Vikram, Nikhil, Elena (Architects) · Maya (Design).
**Status: proposal for Swatantra.** Builds on `research-existing-tools.md`; the product is in `docs/products/rlabs-studio.md`.

**Rules kept:** we build over the plant's MES and replace nothing. Public sources only.
**Left out on purpose:** (a) vendor implementation guides on a third-party site, which may be licensed; we didn't open them, and nothing from their search excerpts is used. (b) A 2026 research paper on AI for manufacturing simulation, once its authors turned out to work at Scania (employer boundary).

## 1. How the work runs today

### The engineer (Process Builder)

| # | Step | What is public | Where time goes (our reading) |
|---|---|---|---|
| 1 | Someone asks for a change | At Cummins, a change board met **every two weeks** to review process change requests [1] | waiting |
| 2 | Find what it touches | Logic sits in steps, wiring, queries, formulas and screens [2] | reading other people's logic |
| 3 | Build it | Drag and wire blocks, write SQL, C# or JavaScript, lay out the HTML screen [2] | specialist work |
| 4 | Test it | Developers write and run unit, integration and system tests [3] | by hand, on a test system |
| 5 | Roll it out | Package and deploy with Global Process Manager, plant by plant [3][4] | coordination |
| 6 | Support it | "Troubleshoot production issues" is part of the job [3] | finding the cause |

**A big moment coming for every plant on this product:** the 2025 release replaces "Standard Operations" with new "Operations" and "Data Flow Controls". A partner says this needs **manual migration and re-validation of existing processes** [5]. Every plant that upgrades has to prove its old logic still does the same thing.

### The operator (the client screens)

We still found no public walkthrough of Desktop Client. What public sources show of the operator's work:
- Print and apply labels, get told where to put goods, weigh, follow recipes, watch for drift, start a corrective action (L'Oréal) [6]
- Follow instructions, fill checklists, record defects, open attachments [2]
- L'Oréal reports **good** results (right first time from 93.5% to 94.4%, and "easy to use for our operators") [6]. A well-built Apriso works. The pain is in building and changing it, and in the odd tasks around it.

One survey (UK operators, any system, paid for by a software vendor) [7]:
- 21 minutes a shift lost to manual data entry
- 79% use workarounds outside the official system
- only 18% are asked before new technology arrives

## 2. What AI should do with each job

**AI does** = drafts it. **Code does** = exact, tested, no AI. **Person does** = decides.

| Job today | In the AI app | Who does it | Value | Risk |
|---|---|---|---|---|
| Read old logic | "Explain this station" with every line cited | AI words on code facts | High | Low |
| Find what a change touches | Impact list: steps, stations, products, open orders | Code | High | Low |
| **Prove an upgrade or copy behaves the same** | **Compare before and after:** same inputs through both, differences listed | Code; AI explains the differences | **High, and time-bound** | Low |
| Build the change | Type it in English, get a visual difference | AI drafts, code checks | High | Medium |
| Write tests | Test cases drafted from the logic and past data | AI drafts, code runs | High | Low |
| Same edit on many stations | One request, all copies, exceptions shown | Code applies, AI finds the copies | High | Medium |
| Design an operator screen | Drafted from the step: one task, one button | AI drafts, designer rules in code | Medium | Low |
| Approve and roll out | One page: difference, checks, replay, sign-off | **Person** | High | none added |
| "Why did it stop? What now?" | Short answer from the logic, SOP and history | AI, cited | High | Low |
| Routine task over many screens | Say it, check the list, confirm once | AI prepares, **person commits** | High | Medium |
| Type in readings by hand | Speak or scan; the value is shown back before saving | AI hears, person confirms | Medium | Medium |
| Release, scrap or disposition a part | **Never AI** | Person | none | High |
| Run the station, write to a machine | **Never Studio** | The plant's MES | none | High |

## 3. Who else is doing it (checked today)

| Product | Does | Leaves open |
|---|---|---|
| **Andea MES IQ** (for Apriso and others) [8] | Chat in the MES: answers, holds, scrap, splits, voice, bug tickets, compares process plan versions | Nothing said about drafting or testing changes to the MES's own logic. Tools are built per customer |
| **Tulip AI Composer** [9] | Turns a PDF instruction into a Tulip app | Its docs say it mainly handles **linear** documents, with limited logic and triggers. The app runs in Tulip, not in the plant's MES |
| **Dassault LEO** [10] | Helps engineers with process plans, robots, NC and schedules | We found nothing public about it inside Apriso's Process Builder |

**So:** "chat with your MES" is taken. **Understanding, changing and proving the logic of an MES you already have** looks open. That is where Studio should lead.

## 4. The app: one box, two rooms

One start screen asks **"What do you want to do?"** The person's role decides the room.

**Build room (engineers, desktop).** Example: "Raise ST40 torque to 43 to 47 Nm and hold after two fails."
1. **Understand:** Studio opens ST40, explains it and lists what the change touches.
2. **Draft:** the change appears on the process picture, old next to new.
3. **Prove:** seven checks, then replay: "12 parts would have been held in the last 4 weeks."
4. **Approve:** the architect or head signs.
5. **Hand over:** a change package for the plant's own tool. *(On Demo MES: imported directly.)*

**Work room (operators, tablet).** One card at a time, 48 px buttons.
- **Now:** the task, the instruction, one button.
- **Stopped:** why, and the next step.
- **Do it for me:** speak or type; check the list; confirm once.

## 5. How the AI drafts (Nikhil)

An IBM study of 2,784 runs on a low-code workflow tool found [11]:
- Generating a workflow in one go gave a valid result **31.5 to 82.8%** of the time. Building it **piece by piece** gave **74.1 to 97.8%**.
- Cost was $0.008 to $0.20 per workflow, and small models did well with the piece-by-piece method.
- Valid is **not** the same as right: a workflow can load and still do the wrong thing.

So Studio (a) drafts variables, then steps, then branches, never everything at once; (b) runs the seven checks on validity; (c) uses replay and a person for meaning. These numbers are IBM's, on IT workflows. Ours must come from Demo MES.

## 6. Order to build (proposal)

| Order | What | Why here |
|---|---|---|
| 1 | **Explain + Compare** | Read only, lowest risk, and upgrades give plants a reason to need it now |
| 2 | **Prove** (checks, tests, replay) | Makes any later AI draft safe |
| 3 | **Change** in English | The big promise, on top of a proven base |
| 4 | Work room: Stopped, then Do it for me | Clear operator value; needs live MES access |

This keeps S0 to S3 of the product document and adds **Compare** to S1.

**Disagreements, left visible:**
- **Sanjay:** the upgrade is one vendor's event. Build Compare vendor-neutral, or we become an Apriso add-on.
- **Kavya:** operators wait until step 4 again; she wants Stopped earlier.
- **Vikram:** a real comparison needs both versions as exports. Whether the new version can be exported in a usable form is unknown.
- **Elena:** contract and licence check before any code (D-008).

## 7. What we still don't know
- What Desktop Client looks like in a working day (no public source).
- Real hours per change, and per upgrade re-check.
- Whether plants can export their process logic, in what form, and whether their licence lets a third party read it. **This decides if part 1 can work at a real client.**

## Sources
1. Dassault white paper, "A Roadmap for Global Manufacturing Excellence" (2016), Cummins section: https://silo.tips/download/a-roadmap-for-global-manufacturing-excellence-white-paper
2. https://www.andea.com/resources/blog/process-builder-in-delmia-apriso-how-its-key-features-increase-your-control-of-manufacturing-processes-at-decreased-cost/
3. Senior Apriso Developer advert, ALTEN: https://job-boards.greenhouse.io/altentechnologyusa/jobs/5175687007
4. https://www.3ds.com/products/delmia/apriso/center-excellence
5. https://www.andea.com/resources/blog/why-upgrading-to-delmia-apriso-2025-is-a-strategic-move-for-your-business/ (partner that sells upgrades)
6. L'Oréal case study (vendor): https://www.3ds.com/fileadmin/PRODUCTS-SERVICES/DELMIA/PDF/Case-studies/APRISO/DELMIA-APRISO-Loreal-Case-Study.pdf
7. OFS survey, Sept 2026 (commissioned by a vendor): https://www.ofsystems.com/in-the-news/ofs-leaders-trust-operations-data-but-half-of-staff-dont
8. https://www.andea.com/delmia-software/aprisoiq-ai-chatbot-for-ai-enhanced-mes-in-manufacturing
9. https://support.tulip.co/docs/tulip-ai-composer (page dated Sept 2025)
10. https://blog.3ds.com/brands/delmia/virtual-companions-get-to-work-in-operations-engineering/ (search summary only)
11. Wrenn et al., IBM: https://arxiv.org/pdf/2608.03311
