#!/usr/bin/env bash
# Builds out/ruveqalabs-intro.mp4: voiceover + music + rendered scenes.
#   MUSIC=/path/track.mp3  your own track (else the original beat from compose_music.py)
#   MUSIC_START=0          seconds into the track to start from (pick the hook)
#   TTS=kokoro|say         voice engine; kokoro (neural, local) is used when .venv has it
#   VOICE=af_heart         Kokoro voice (or a macOS voice name with TTS=say); SPEED=1.0
#   A recorded vo/line-N.wav without a vo/.tts-N marker is always kept as is.
#   SKIP_RENDER=1          reuse out/frames.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out vo
if [[ -z "${TTS:-}" ]]; then [[ -x .venv/bin/python ]] && .venv/bin/python -c "import kokoro" 2>/dev/null && TTS=kokoro || TTS=say; fi
if [[ "$TTS" == kokoro ]]; then VOICE="${VOICE:-af_heart}"; else VOICE="${VOICE:-Daniel}"; fi
SPEED="${SPEED:-1.0}"
RATE="${RATE:-172}"
MUSIC_START="${MUSIC_START:-0}"

# start (s) | line — keep in step with SCRIPT.md and SCENES in scenes.html
LINES=(
"0.5|A defective part reaches your customer. And the clock starts ticking."
"6.9|Your team digs through MES exports, spreadsheets, and old 8Ds. For days."
"13.8|Meet Ruveqalabs. The AI quality analyst for manufacturers."
"18.9|Upload your MES exports, or connect read-only. No IT project on day one."
"25.9|Genealogy traces every suspect part, lot, machine and operator. In seconds."
"33.4|AI compares good and bad, finds what changed, and drafts your 8D. With a source on every sentence."
"42.4|Your engineer reviews, edits and signs. Nothing leaves without a person."
"49.4|Built for the audit. Read-only, and hosted in India or on your own servers."
"55.4|Ruveqa labs. Solve every defect once."
)

echo "== voiceover ($TTS: $VOICE)"
starts=(); for entry in "${LINES[@]}"; do starts+=("${entry%%|*}"); done; starts+=(60)
inputs=(); filters=""; i=0
for entry in "${LINES[@]}"; do
  i=$((i+1)); start="${entry%%|*}"; text="${entry#*|}"
  wav="vo/line-$i.wav"
  tag="$TTS:$VOICE:$SPEED:$RATE:$text"
  if [[ ! -f "$wav" ]] || { [[ -f "vo/.tts-$i" ]] && [[ "$(cat "vo/.tts-$i")" != "$tag" ]]; }; then
    if [[ "$TTS" == kokoro ]]; then
      .venv/bin/python tts_kokoro.py "$VOICE" "$SPEED" "$text" "vo/raw-$i.wav"
    else
      say -v "$VOICE" -r "$RATE" -o "vo/raw-$i.aiff" "$text"; ffmpeg -y -loglevel error -i "vo/raw-$i.aiff" "vo/raw-$i.wav"; rm "vo/raw-$i.aiff"
    fi
    ffmpeg -y -loglevel error -i "vo/raw-$i.wav" -af "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse" -ar 44100 -ac 1 "$wav"
    rm "vo/raw-$i.wav"; printf "%s" "$tag" > "vo/.tts-$i"
  fi
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wav")
  over=$(python3 -c "print('  <-- runs into the next line' if $start+$dur > ${starts[$i]}-0.15 else '')")
  printf "  line %d at %5.1fs  %4.1fs  %s%s\n" "$i" "$start" "$dur" "$text" "$over"
  inputs+=(-i "$wav")
  ms=$(python3 -c "print(int($start*1000))")
  filters+="[$((i-1)):a]adelay=${ms}|${ms}[v$i];"
done
mixin=""; for n in $(seq 1 $i); do mixin+="[v$n]"; done
ffmpeg -y -loglevel error "${inputs[@]}" -filter_complex "${filters}${mixin}amix=inputs=$i:normalize=0,apad=whole_dur=60,atrim=0:60,highpass=f=80,equalizer=f=250:t=q:w=1:g=-2,equalizer=f=3500:t=q:w=1.2:g=3,acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=1.5,aecho=0.8:0.6:35|60:0.08|0.05,loudnorm=I=-16:TP=-1.5[vo]" -map "[vo]" -ar 44100 out/voice.wav

echo "== music"
if [[ -n "${MUSIC:-}" ]]; then
  ffmpeg -y -loglevel error -ss "$MUSIC_START" -i "$MUSIC" -t 60 -ar 44100 -ac 2 out/music.wav
else
  echo "  no MUSIC given: composing the original track"
  python3 compose_music.py out/music.wav
fi
echo "== sound effects (synced to scenes.html)"
python3 sfx.py out/sfx.wav

if [[ -z "${SKIP_RENDER:-}" ]]; then
  echo "== frames"
  node render.mjs out/frames.mp4 30 60
fi

echo "== mix"
# music and effects duck under the voice; effects sit just under the music
ffmpeg -y -loglevel error -i out/frames.mp4 -i out/voice.wav -i out/music.wav -i out/sfx.wav -filter_complex "\
[1:a]aformat=channel_layouts=stereo,asplit=2[vo][key];\
[2:a]volume=-9dB[m];[3:a]volume=${SFX_DB:--4}dB[fx];\
[m][fx]amix=inputs=2:normalize=0,afade=t=out:st=58.2:d=1.8[bed];\
[bed][key]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=300[duck];\
[vo][duck]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]" \
  -map 0:v -map "[a]" -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart out/ruveqalabs-intro.mp4
echo "== wrote $(pwd)/out/ruveqalabs-intro.mp4"
