# Series: AI in the Factory (Wednesdays) + How we're doing it (Fridays)

Status: **approved by Swatantra** (18 Dec 2026). Neha planned it; Jonas has the words, Ishaan the visuals.

## The idea

Our main topic is **AI + manufacturing quality + production**. So the Wednesday series becomes
a step-by-step journey: **how to bring AI into a factory**, one simple step each week.

- **Wednesday (AI in the Factory):** what any factory should do at that step. Simple, practical, and with no product.
- **Friday (Builder's Log):** **how we're working on the same step** while building Ruveqalabs. True lessons only, no pitch.

So every week tells one story: the step (Wed) → how we do it (Fri). After 8 weeks, readers have the full roadmap, and they've watched us follow it.

## The roadmap (8 steps + intro + recap)

| # | Wed | Step | The simple idea | Example (quality / production) | Image | Readers do |
|---|---|---|---|---|---|---|
| 0 | 13 Jan | **Magic or hype?** | AI is neither. Some things work today; some don't yet. | Spotting scratches works; running a factory alone doesn't | Works / Not yet (**done**) | Comment a letter |
| 1 | 20 Jan | **Start with one problem** | Not "AI everywhere". Pick one problem that hurts. | Cracks at one press, scrap on one line | One big target with a small "one problem" circle | Reply with one word: your problem |
| 2 | 27 Jan | **Find the data you already have** | Most factories already have more data than they think. | Inspection sheets, machine logs, shift reports, complaints | 4 data "boxes" on a shelf | Poll: where does your quality data live? |
| 3 | 3 Feb | **Make the data match** | Same part, same name, same clock. Then AI can connect the dots. | Serial numbers, time zones, "crack" vs "CRK-01" | 3 puzzle pieces clicking together | Pick the messiest: A, B or C |
| 4 | 10 Feb | **A helper, not an autopilot** | AI suggests. A person decides. | AI says "check the tool change"; the quality engineer confirms | Two hands: AI points, person signs | Would you let AI decide alone? Yes or no |
| 5 | 17 Feb | **Always show the proof** | Every AI answer must say why, and show the data. | "Cracks started 5 minutes after the tool change: see rows 1–40" | An answer card with a "proof" tag | Pick what builds trust: A, B or C |
| 6 | 24 Feb | **Measure one number** | Before and after. One number everyone understands. | Days to find a root cause; scrap per shift | Before / after bars (labelled example) | Which number would you track? A, B or C |
| 7 | 3 Mar | **Bring people with you** | Operators and quality engineers shape it. Nobody is replaced. | The night-shift checker tells you what the data missed | People around one screen | Reply with one word: who must be in the room? |
| 8 | 10 Mar | **Grow line by line, keep it safe** | One line works? Then the next. Data stays inside the factory's walls. | Line 3 first, then Line 2 | A path of 3 lines lighting up | Poll: what worries you most? |
| ★ | 17 Mar | **Recap: AI in the factory in 8 steps** | The whole roadmap on one carousel, made to save. | none | 10-slide carousel | Which step is hardest? Comment 1–8 |

## How we're doing it (Fridays, true lessons only)

| Fri | Pairs with | Builder's Log topic | Fact check |
|---|---|---|---|
| 15 Jan | Step 0 | A factory's time is local (**done**) | commit f5f26f4 |
| 22 Jan | Step 1 | The one problem we picked: finding why a part went wrong, from plant data | Kiran checks the wording |
| 29 Jan | Step 2 | Why we started with a made-up factory (BRK-220), not real data | `database/seeds/demo_brk220` |
| 5 Feb | Step 3 | The messiest part: matching serial numbers and clocks | import + time-zone work in git log |
| 12 Feb | Step 4 | Our rule: AI drafts, the quality engineer decides | Kiran checks it matches what is built |
| 19 Feb | Step 5 | Every AI suggestion points to the rows it came from | Kiran checks |
| 26 Feb | Step 6 | Month 2: our own real numbers (LinkedIn and building) | metrics.md |
| 5 Mar | Step 7 | What quality engineers taught us (Kavya and Ingrid's walkthroughs, retold simply) | MES team notes |
| 12 Mar | Step 8 | Why our data stays separate per factory | Elena checks |

Fridays never describe features, prices or customers. They tell one true thing we learned at that step.

## Rules for this series

- Same look every week: label **"AI in the Factory · Step N of 8"**, the chip shows the reader's action, and a step bar (1–8) shows where we are.
- Every post ends with the sign-off **"AI in the Factory · Step N of 8 · every Wednesday"** and a teaser for next week's step.
- Examples come from quality and production only, and use made-up factories. Any number is labelled "example" or has a source.
- No product pitch. The roadmap works for any factory, with any software.

## Hashtags

Wed: #AIinManufacturing #QualityEngineering #SmartManufacturing #DigitalTransformation
Fri: #BuildingInPublic #AIinManufacturing #ManufacturingTech #Founder
