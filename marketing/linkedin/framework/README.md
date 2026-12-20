# Post and image framework (Social Media team)

## Rule 1: keep it simple (Swatantra, 18 Dec 2026)

Every post and every image must be easy for **anyone** to understand: a new operator, a
student, a manager, someone reading English as a second language, on a phone.

| Check | Rule |
|---|---|
| Words | Everyday words. If a 12-year-old wouldn't know the word, swap it or explain it in brackets: "PLC (the small computer that runs a machine)". |
| Sentences | 12 words or fewer. One thought per line. |
| One idea | One idea per post, one idea per slide or image. |
| Length | Warm-up posts: 50–100 words. Series posts: 80–150 words. |
| Image text | 15 words or fewer per image or slide, and at least 26 px. |
| No lists of jargon | Never stack terms ("OEE, takt, SPC…"). Pick one and explain it. |
| Test | Read it out loud. If it sounds like a manual, rewrite it. |

Jonas writes to these rules, and Neha checks them first, before the playbook checklist.

## Rule 2: one look

Every visual: 1080 × 1350, Signal dark, tokens only (`social.css`), one glow and dots wash, a
series label top-left, and a footer with a note on the left and the logo on the right.
Render with `render.sh <slide.html> [number of slides]`. It makes a PNG, or for carousels a PDF plus a preview.

## Templates by series

| Series | Image | Post shape |
|---|---|---|
| Warm-up (light) | One big picture or question, 1–2 lines of text | Hook, 2–4 short lines, one easy question |
| Quality 101 (Mon) | Carousel, 5–7 slides, one step per slide | What it is, a daily-life example, how a factory uses it, a question |
| Production Floor (Tue) | One simple drawing, at most 5 boxes, everyday labels | One production idea, one small example line |
| AI in the Factory (Wed) | One picture per step, plus the 0–8 step bar | The step, why it matters, one quality or production example |
| Root Cause Thursday (Thu) | Part drawing, one simple chart, A–D options | The story in 4 clues, 1–2 questions, answer on Friday |
| Builder's Log (Fri) | One quote line, large | How we're doing this week's AI step, in 4–6 lines |

## Rule 3: every post asks for one easy action (Swatantra, 18 Dec 2026)

Every post and image invites the reader to **do** something that takes seconds:

| Action | Example |
|---|---|
| Tap | A LinkedIn poll, 3–4 short options |
| Pick | "Pick 1–7 in the comments", "This or that?" |
| Guess | "What is it?", "Spot the problem", "Which shift?" Answer later in the comments |
| One word | "Reply with one word: what do you make?" |

- The image carries the same action (a numbered pick, a question slide, a "spot it" moment).
- Answers go in a comment later the same day (17:00) or the next day, and get pinned.
- Swatantra replies to every comment in the first hour, ideally with a question back.
- Never "comment YES", "like if you agree" or "tag 3 friends" (that's engagement bait).

## Rule 4: one system on every post

- Image top left: series name and number. The chip next to it: what the reader does.
- Last line of the post: the sign-off (series · number · day).
- First comment: "Tomorrow: …" (on Fridays, "Monday: …").

## Hashtags

3–5 per post, at the end. Hashtags help a little; replying in the first hour helps more.

| Post | Hashtags |
|---|---|
| Warm-up week | #Manufacturing #QualityEngineering #Production #AIinManufacturing |
| Quality 101 (Mon) | #QualityEngineering #QualityManagement #ProblemSolving #Manufacturing |
| Production Floor (Tue) | #Production #Manufacturing #LeanManufacturing #OperationalExcellence |
| AI in the Factory (Wed) | #AIinManufacturing #QualityEngineering #SmartManufacturing #DigitalTransformation |
| Root Cause Thursday (Thu) | #RootCauseAnalysis #QualityEngineering #ProblemSolving #Manufacturing |
| Builder's Log (Fri) | #BuildingInPublic #AIinManufacturing #ManufacturingTech #Founder |

Never more than 5. No generic tags (#motivation, #viral). Never tag people who aren't in the post.
