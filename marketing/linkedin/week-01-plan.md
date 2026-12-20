# Series week 1 plan: 11–15 Jan 2027

> **Follow `posting-plan.md`.** It is the one plan with the final order and dates (18 Dec 2026). This file is kept for background.

Status: **moved to 11–15 Jan** by the approved starter plan (`starter-plan.md`, 18 Dec 2026). The kickoff carousel became the Fri 8 Jan series reveal; Monday 11 Jan is Factory 101: 5-Why done right. Dates below are the original ones, shifted by one week. Neha planned it; Jonas has the words, Ishaan the visuals.
Every post goes out on Swatantra's profile at **08:30 CET**. The company page reshares Mon and Thu.
**Week 1 goal:** launch the 5 series, make people expect a post every weekday, and learn
which crowd reacts (quality, automation or AI).

## The week at a glance

| Day | Series | Topic | Format | Visual |
|---|---|---|---|---|
| Mon 4 Jan | Kickoff | "One useful thing about factories. Every weekday." | Carousel, 8 slides | Cover, why, one slide per series, rules |
| Tue 5 Jan | Machine to Cloud #1 | The 5 layers of a factory (ISA-95), following one bolt up | Text + diagram | Pyramid with the 5 layers and how fast each one ticks |
| Wed 6 Jan | AI, Honestly #1 | Where AI really works in factories, and where it's still a slide | Text + card | Two columns: "Works today" and "Still a slide" |
| Thu 7 Jan | Root Cause Thursday #1 | Cracks at the bend: which shift is to blame? | Text + image | **Done** (v2): bracket, one dot per crack, timeline |
| Fri 8 Jan | Builder's Log #1 | Why I'm building in public, plus one real lesson | Text + quote card | One big quote line, name, "Week 1" |

Mix: 4 teaching posts, 1 personal. 1 carousel, 4 images. No product pitch anywhere.

## Mon 4 Jan · Kickoff carousel

- **Goal:** tell people what to expect each day and make them follow.
- **Hook 1:** Starting today, I'll post one useful thing about factories. Every weekday.
- **Hook 2:** Quality people, automation people and AI people work in the same factory. They rarely speak the same language.
- **Post shape (about 120 words):** why (3 crowds, one factory, different languages) → the 5 days, one line each → "Plain English. Made-up data. No sales pitch." → question: "Which day are you most curious about?"
- **Carousel (8 slides):**
  1. Cover: "One useful thing about factories. Every weekday."
  2. Why: three crowds, one factory, different languages.
  3. Mon, Factory 101.
  4. Tue, Machine to Cloud.
  5. Wed, AI, Honestly.
  6. Thu, Root Cause Thursday.
  7. Fri, Builder's Log.
  8. The rules, plus the question.

  Slides 3–7 each show a Mon–Fri strip with that day lit up, and say what's coming first.
- **First comment:** "Tomorrow: the 5 layers of data in every factory, followed one bolt at a time."
- **Hashtags:** #Manufacturing #IndustrialAutomation #AIinManufacturing #QualityEngineering
- **Company page:** reshare with "A new weekday series on how factories really work."
- **Note:** Ishaan already has a first draft (`assets/2027-01-04-kickoff/`).

## Tue 5 Jan · Machine to Cloud #1: the 5 layers of a factory

- **Goal:** a clear map that automation and AI people save and share.
- **Hook 1:** Every factory runs on 5 layers of data. Each one ticks at a different speed.
- **Hook 2:** A torque sensor knows about a bolt in milliseconds. The ERP may only know about it days later.
- **Post shape (about 180 words):** follow **one bolt** up the layers:
  - Level 0: the sensor measures the torque.
  - Level 1: the PLC says OK or not OK in milliseconds.
  - Level 2: SCADA shows it on the line screen.
  - Level 3: MES links it to the serial number, the order and the shift.
  - Level 4: ERP only sees "1 part made".

  Then the point: when someone asks "why did this part fail?", the context usually lives at Level 3. Then an honest note: many plants are flattening the pyramid now (IIoT, unified namespace), but it's still the best map to start with. Question: "Which layer do you work in?"
- **Diagram:** a 5-level pyramid, each band with level, name, example and a time tag (ms, s, min, shift, weeks). The bolt's path is drawn up the side. The source line reads "Simplified from ISA-95 / IEC 62264".
- **First comment:** a link to the public ISA-95 overview (Neha checks the link).
- **Hashtags:** #IndustrialAutomation #MES #ISA95 #IIoT #Industry40
- **Check:** Rohan (MES architect) checks the layer descriptions.

## Wed 6 Jan · AI, Honestly #1: what works today

- **Goal:** bring in the AI crowd with an honest, slightly contrarian take.
- **Hook 1:** AI in factories is either magic or useless, depending on who you ask. Both are wrong.
- **Hook 2:** Here's my honest map of AI on the shop floor in 2027.
- **Post shape (about 170 words):**
  - **Works today, when the data is there:** visual inspection of surface defects; predictive maintenance on rotating machines (vibration); searching manuals, work instructions and old 8D reports.
  - **Still mostly a slide:** lights-out factories run by AI; root cause found automatically from messy data with no context; one model for every line without retraining.
  - **The pattern:** AI works where the problem is narrow, the data is labelled, and a person checks the output.
  - Question: "What would you add to either list?"
- **Card:** two columns. "Works today" uses the accent colour; "Still a slide" uses muted text with dashed borders. The pattern line runs along the bottom.
- **Rules:** it's an opinion with no numbers, so nothing needs a source. Aditi (Vision AI) checks it.
- **Hashtags:** #AIinManufacturing #SmartManufacturing #MachineLearning #Industry40

## Thu 7 Jan · Root Cause Thursday #1 (done)

As drafted in `posts/2027-01-07-root-cause-thursday-01.md`, with the v2 image (bracket, dots,
timeline). The company page reshares it. The answer goes in a comment on Friday.

## Fri 8 Jan · Builder's Log #1: why in public

- **Goal:** the personal bond. People follow people.
- **Hook 1:** I'm building software for factory quality. This year I'll show you the messy middle.
- **Hook 2:** Most founders post their wins. I'll post my lessons, every Friday.
- **Post shape (about 160 words):**
  - What Builder's Log is: no launches, just real lessons, bugs and wrong ideas.
  - Why: writing makes me think more clearly, you'll catch my mistakes, and factory software should be built in the open with the people who use it.
  - **This week's lesson:** a factory's time is local. A shift that starts at 22:00 in India is 17:30 in Germany. If the software doesn't know whose clock a time came from, night shift lands in the wrong day. So every plant now carries its own time zone.
  - Question: "What would you want a builder to share?"
- **Quote card:** "A factory's time is local." plus "Builder's Log · Week 1" and Swatantra's name and role.
- **Needs from you:** confirm the lesson is the one you want, or give me a different real one by Thu 7 Jan.
- **Also on Friday:** post and pin the Root Cause Thursday answer as a comment on Thursday's post.
- **Hashtags:** #BuildingInPublic #ManufacturingTech #Founder
- **Calendar change:** 22 Jan was going to be the time-zone lesson. It becomes "Why I test with fake plant data first".

## The framework: one template per series

Every visual: 1080 × 1350, Signal dark, tokens only, one wash (glow plus dots) per visual,
Funnel Display headlines, at least 20 px text for phones. A series bar sits top-left (series ·
number, plus a chip), and the footer has a note on the left and the logo on the right. Shared
styles are in `framework/social.css`. Render with `framework/render.sh` (PNG, or PDF for carousels).

| Series | Image template | Post shape | Words | Ending |
|---|---|---|---|---|
| Factory 101 (Mon) | Carousel, 6–8 slides: hook → the idea → steps (1 per slide) → common mistake → takeaway | Hook, why it matters, 3 points, "save this" | 120–160 | A question about their plant |
| Machine to Cloud (Tue) | One diagram: layers or flow, 4–6 boxes, one example traced through it, source line | Hook, follow one example through, the point, an honest caveat | 160–200 | "Which layer / part do you work in?" |
| AI, Honestly (Wed) | Two-column card (works / doesn't), or a myth-vs-reality card; poll every 2nd week | Hook, 2 lists of 3, the pattern | 150–180 | "What would you add?" |
| Root Cause Thursday (Thu) | Puzzle card: part drawing + evidence chart + timeline + A–D options, "Fictional plant" chip | Trap hook, rules of the game, clues as arrows, 2 questions | 160–200 | Answer comment on Friday, pinned |
| Builder's Log (Fri) | Quote card: one line in large type, week number, name | Hook, the story, the lesson, what changed | 140–180 | "What would you…?" |

Each post file follows the template in `README.md`. Neha's 10-point checklist runs before you see anything.

## What I need from you

1. Approve the week as it is, or tell me what to change.
2. Confirm Friday's lesson (or give me another real one).
3. Confirm your title for the quote card (for example "Founder, Ruveqalabs").
