# Ruveqalabs 60 s intro: prompt for Google Gemini (Veo)

Veo makes short clips (about 8 s each), so the film is 8 shots of 7.5 s. Each generation is
independent: paste the **Style block** and then **one shot** into Gemini every time, so all 8
clips share the same look, voice and music. Join them in order in any editor (CapCut, iMovie,
Premiere), trimming each to 7.5 s.

Tips:
- Veo spells on-screen text unreliably. Keep text out of the generations where you can, and
  add headlines and the logo in the editor afterwards (titles are listed under each shot).
- If a voice line runs long, regenerate; ask for "slightly faster delivery".
- For the logo shot, upload the logo image (design-system/signal/assets/Logos/ruveqalabs-horizontal-dark.svg
  exported to PNG) and ask Gemini to animate from it, or add the logo in the editor.
- Generate shot 1 first, keep the best take, and reuse its wording for consistency.

---

## Style block (paste before every shot)

```
Create an 8-second, 16:9, 1080p product commercial shot for "Ruveqalabs", an AI quality analyst for
automotive and engineering manufacturers.

Visual style: premium SaaS motion-graphics film, like a high-end Apple or Linear launch video. Deep
near-black navy background with soft drifting cobalt-blue and violet gradient glows. Floating dark
glass UI cards with thin glowing borders, rounded corners, crisp modern sans-serif type. Cobalt blue
is the accent; violet is used only for AI elements. Smooth, confident camera: slow push-ins,
cards landing from 3D perspective and settling flat, rack-focus blur, depth of field. Clean and
minimal, no clutter, no people's faces, no real company logos, no watermarks.

Audio: a warm, confident, natural American female voiceover, clear and friendly, studio quality,
speaking exactly the line given, no other speech. Under it, an energetic modern electronic track
(about 140 bpm, punchy drums, pulsing bass, catchy synth lead) that sits lower while she speaks.
Add crisp UI sound effects synced to the motion: soft whooshes on movement, gentle thuds when cards
land, clicks, pops and chimes. No lyrics.
```

---

## Shots (paste one after the style block)

### Shot 1 · 0:00–0:07.5 · The complaint
```
Shot: Cold open on darkness with a ticking-clock sound. A dark glass alert card slides in from
the left and lands in the centre with a soft thud; it has a red "Customer complaint" badge and shows
a metal brake bracket part icon. Beside it a circular countdown ring glows red and sweeps around as
the clock ticks. The music is tense and building, hi-hats ticking like a clock.
Voiceover: "A defective part reaches your customer. And the clock starts ticking."
```
Title to add: **A defect reaches your customer.**

### Shot 2 · 0:07.5–0:15 · The pain
```
Shot: Dozens of dark spreadsheet and PDF document tiles rain down and pile up across the screen,
camera slowly pushing in as the pile grows and goes out of focus. A small glowing day counter flips
Day 1, Day 2, Day 3, Day 4, Day 5. The drums build with a snare roll and a rising sweep, ending in a
half-second of silence.
Voiceover: "Your team digs through MES exports, spreadsheets and old 8D reports. For days."
```
Title to add: **Days lost in spreadsheets.**

### Shot 3 · 0:15–0:22.5 · The reveal
```
Shot: The music drops with a big bass hit. A small glowing cobalt-to-violet orb at the centre
pulses once and bursts into light, and a sleek wordmark draws itself on a glowing line underneath
(leave space for the logo). Light particles settle. Full energetic beat now playing.
Voiceover: "Meet Ruveqa labs. The AI quality analyst for manufacturers."
```
Title to add: logo + **The AI quality analyst for manufacturers**

### Shot 4 · 0:22.5–0:30 · Connect
```
Shot: A dark app window titled "Import MES data" lands from perspective. A cursor drags a green
Excel file card into a dashed drop zone, which glows blue; a progress bar fills to 100% and a green
"Read-only" badge pops in with a chime. Small source chips slide in on the right: "Any MES",
"ERP", "Past 8Ds", "SPC and test rigs".
Voiceover: "Upload your MES exports, or connect read-only. No IT project on day one."
```
Title to add: **Starts with your Excel.**

### Shot 5 · 0:30–0:37.5 · Trace
```
Shot: Inside a dark app window, a glowing genealogy tree grows from one root node into three
branches and then into dozens of small red and amber dots (suspect parts), each popping in with a
tiny sound. Camera pushes in slowly. A side panel shows a large number counting up rapidly and
landing on 1,246.
Voiceover: "Genealogy traces every suspect part, lot, machine and operator. In seconds."
```
Title to add: **Every suspect part. In seconds.**

### Shot 6 · 0:37.5–0:45 · The AI draft
```
Shot: A cursor clicks a violet gradient "Draft 8D" button. A document titled "8D report" fills in
line by line as if typed, with soft keyboard sounds; a small violet "AI draft" badge shimmers, and
after each line a small blue citation chip pops in beside it, showing every sentence has a source.
Voiceover: "AI finds what changed and drafts your 8D, with a source on every sentence."
```
Title to add: **A cited 8D draft.**

### Shot 7 · 0:45–0:52.5 · People decide
```
Shot: A review card with three checkboxes; a cursor ticks each one with a click and a pop. A
handwritten signature draws itself with a pen-on-paper sound, the cursor clicks a blue "Approve"
button, and a green "Signed by engineer" badge appears with a bright success chime.
Voiceover: "Your engineer reviews and signs. Nothing leaves without a person."
```
Title to add: **People decide.**

### Shot 8 · 0:52.5–1:00 · Trust and close
```
Shot: Glowing glass cards with check-mark icons glide past as a carousel, then the camera pulls
back; everything clears to the dark gradient and a centred space for the logo and a blue
"Ask for a demo" button appears. The music lands three big final hits and a held chord, then fades.
Voiceover: "Audit-ready, and hosted in India or on your own servers. Ruveqa labs. Solve every defect once."
```
Titles to add: **IATF 16949 ready · Read-only to your MES · India region or on-prem**, then logo,
**Solve every defect once.**, **ruveqalabs.com**, **Ask for a demo**

---

## Full voiceover script (about 95 words)

1. A defective part reaches your customer. And the clock starts ticking.
2. Your team digs through MES exports, spreadsheets and old 8D reports. For days.
3. Meet Ruveqalabs. The AI quality analyst for manufacturers.
4. Upload your MES exports, or connect read-only. No IT project on day one.
5. Genealogy traces every suspect part, lot, machine and operator. In seconds.
6. AI finds what changed and drafts your 8D, with a source on every sentence.
7. Your engineer reviews and signs. Nothing leaves without a person.
8. Audit-ready, and hosted in India or on your own servers. Ruveqalabs. Solve every defect once.

"Ruveqa labs" is written with a space in the prompts so the voice says the name in two parts;
change it to the spelling that gives the pronunciation you want.
