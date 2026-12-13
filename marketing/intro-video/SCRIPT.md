# Ruveqalabs: 60-second intro video

Style: animated SaaS explainer like the six references (Zelios, Solair, Innovid launch
films): flat motion graphics, product UI as animated cards, one kinetic headline per beat,
a warm voiceover over an upbeat track that ducks under the voice.

Look: Signal dark (Cobalt accent, Iris only for what the AI does), Funnel Display headlines,
Inter body, the real BRK-220 example from the landing page.

Audio: neural voiceover (Kokoro `af_heart`, warm US female, runs locally) on top. Under it, an
original high-energy track (`compose_music.py`: A minor, 142 bpm; ticking-clock intro, build with
snare roll and riser, a beat of silence, then the drop on the 13.5 s logo reveal with wobble bass,
distorted supersaw hook and stabs; crash and glitch stutter into every scene change; breakdown at
49 s; three hits at 55 s) plus sound effects synced to the motion (`sfx.py`: whooshes and impacts
on cuts, card landings, cursor clicks, pops, typing, the pen, chimes). Both duck under the voice.
Mix lands at about -15.5 LUFS. The landing page copy is `frontend/public/landing/teaser.mp4`
(re-encoded, CRF 21) with `teaser-poster.jpg` taken at 0:31.5.

| # | Time | Voiceover | On screen |
|---|------|-----------|-----------|
| 1 | 0:00–0:06.5 | A defective part reaches your customer. And the clock starts ticking. | Red "Customer complaint" card for BRK-220 slides in; a clock ring and a running timer. Headline: **A defect reaches your customer.** |
| 2 | 0:06.5–0:13.5 | Your team digs through MES exports, spreadsheets and old 8Ds. For days. | Spreadsheet, CSV and old 8D tiles rain down and pile up; a day counter flips Day 1 → Day 6. Headline: **Days lost in spreadsheets.** |
| 3 | 0:13.5–0:18.5 | Meet Ruveqalabs. The AI quality analyst for manufacturers. | The animated Ruveqalabs logo draws itself; gradient tagline. |
| 4 | 0:18.5–0:25.5 | Upload your MES exports, or connect read-only. No IT project on day one. | Source chips (MES exports, Any MES read-only, ERP, past 8Ds) fly into the Ruveqalabs hub; "Read-only" badge. Headline: **Starts with your Excel.** |
| 5 | 0:25.5–0:33 | Genealogy traces every suspect part, lot, machine and operator. In seconds. | Genealogy tree grows from die T-42; counter runs to 1,246 suspect parts. Headline: **Every suspect part. In seconds.** |
| 6 | 0:33–0:42 | AI compares good and bad, finds what changed, and drafts your 8D. With a source on every sentence. | 8D document D1–D8 types itself as an Iris "AI draft"; citation chips pop in beside each line. Headline: **A cited 8D draft.** |
| 7 | 0:42–0:49 | Your engineer reviews, edits and signs. Nothing leaves without a person. | Signature draws; status flips to "Signed by engineer". Headline: **People decide.** |
| 8 | 0:49–0:55 | Built for the audit. Read-only, and hosted in India or on your own servers. | Four trust tiles: IATF 16949 ready · Read-only to your MES · India region or on-prem · Never used to train AI. |
| 9 | 0:55–1:00 | Ruveqalabs. Solve every defect once. | Logo, "Solve every defect once.", ruveqalabs.com and "Ask for a demo". |

Word count: about 105 words, roughly 2 words a second, which leaves room for the music.

## Rendering

```bash
cd marketing/intro-video
MUSIC=/path/to/your-track.mp3 ./build.sh
```

`build.sh` makes the voiceover with Kokoro from `.venv` (falls back to macOS `say`; `VOICE=`
and `SPEED=` change it; a recorded `vo/line-N.wav` without a `vo/.tts-N` marker is kept as is),
renders 1,800 frames from `scenes.html` in Chrome, and mixes everything into
`out/ruveqalabs-intro.mp4` (1920×1080, 30 fps). Without `MUSIC` it composes the original beat.
`SKIP_RENDER=1` reuses the frames when only the audio changed. It warns if a line runs into
the next one.

First-time setup of the voice engine:

```bash
python3 -m venv --system-site-packages .venv && .venv/bin/pip install "kokoro>=0.9" soundfile
```
