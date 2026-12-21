#!/usr/bin/env bash
# Builds the 30 s Quality agent film: a Kokoro voiceover, the score and effects from audio.py and the
# rendered scenes.html, then copies it to frontend/public/landing/agent.mp4 with a poster.
#   VOICE=af_heart SPEED=0.92  Kokoro voice (needs ../intro-video/.venv, or PY=/path/to/python)
#   SKIP_RENDER=1              reuse out/frames.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out vo
DUR=30
VOICE="${VOICE:-af_heart}"; SPEED="${SPEED:-0.92}"
# The venv lives in the main checkout's intro-video folder (it is not committed).
MAIN="$(cd "$(git rev-parse --git-common-dir)/.." && pwd)"
PY="${PY:-$(for p in ../intro-video/.venv/bin/python "$MAIN/marketing/intro-video/.venv/bin/python"; do [[ -x $p ]] && { echo "$p"; break; }; done)}"
[[ -n "$PY" ]] || { echo "no Kokoro venv found: set PY=/path/to/python"; exit 1; }

# start (s) | line — keep in step with SCENES in scenes.html
LINES=(
"0.6|Fourteen cracked brackets... and a customer, waiting."
"4.4|Meet your Quality agent."
"8.1|So you ask it... why did the parts crack?"
"11.4|It reads your MES records, and answers with a source on every sentence."
"17.2|Every suspect part, found in seconds."
"21.4|And it never blames a person. Only the evidence."
"25.3|Every answer... traced to the line."
)

echo "== voiceover (kokoro: $VOICE)"
starts=(); for entry in "${LINES[@]}"; do starts+=("${entry%%|*}"); done; starts+=($DUR)
inputs=(); filters=""; i=0
for entry in "${LINES[@]}"; do
  i=$((i+1)); start="${entry%%|*}"; text="${entry#*|}"
  wav="vo/line-$i.wav"; tag="$VOICE:$SPEED:$text"
  if [[ ! -f "$wav" ]] || [[ "$(cat "vo/.tts-$i" 2>/dev/null)" != "$tag" ]]; then
    "$PY" ../intro-video/tts_kokoro.py "$VOICE" "$SPEED" "$text" "vo/raw-$i.wav"
    ffmpeg -y -loglevel error -i "vo/raw-$i.wav" -af "silenceremove=start_periods=1:start_threshold=-50dB,areverse,silenceremove=start_periods=1:start_threshold=-50dB,areverse" -ar 44100 -ac 1 "$wav"
    rm "vo/raw-$i.wav"; printf "%s" "$tag" > "vo/.tts-$i"
  fi
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$wav")
  over=$(python3 -c "print('  <-- runs into the next line' if $start+$dur > ${starts[$i]}-0.15 else '')")
  printf "  line %d at %5.1fs  %4.1fs  %s%s\n" "$i" "$start" "$dur" "$text" "$over"
  inputs+=(-i "$wav"); ms=$(python3 -c "print(int($start*1000))")
  filters+="[$((i-1)):a]adelay=${ms}|${ms}[v$i];"
done
mixin=""; for n in $(seq 1 $i); do mixin+="[v$n]"; done
ffmpeg -y -loglevel error "${inputs[@]}" -filter_complex "${filters}${mixin}amix=inputs=$i:normalize=0,apad=whole_dur=$DUR,atrim=0:$DUR,highpass=f=75,equalizer=f=180:t=q:w=1:g=2.5,equalizer=f=3200:t=q:w=1.2:g=2,equalizer=f=7500:t=q:w=1:g=-2,acompressor=threshold=0.12:ratio=2.5:attack=10:release=150:makeup=1.4,aecho=0.8:0.5:28|52:0.07|0.04,loudnorm=I=-16:TP=-1.5[vo]" -map "[vo]" -ar 44100 out/voice.wav

echo "== score and effects"
python3 audio.py out/music.wav out/sfx.wav

if [[ -z "${SKIP_RENDER:-}" ]]; then
  echo "== frames"
  node render.mjs out/frames.mp4 30 $DUR
fi

echo "== mix"
# music and effects duck under the voice
ffmpeg -y -loglevel error -i out/frames.mp4 -i out/voice.wav -i out/music.wav -i out/sfx.wav -filter_complex "\
[1:a]aformat=channel_layouts=stereo,asplit=2[vo][key];[2:a]volume=-8dB[m];[3:a]volume=-5dB[fx];\
[m][fx]amix=inputs=2:normalize=0[bed];[bed][key]sidechaincompress=threshold=0.05:ratio=3.5:attack=25:release=350[duck];\
[vo][duck]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart out/quality-agent.mp4

echo "== site files"
cp out/quality-agent.mp4 ../../frontend/public/landing/agent.mp4
ffmpeg -y -loglevel error -ss 6.6 -i out/frames.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 ../../frontend/public/landing/agent-poster.jpg
ls -la ../../frontend/public/landing/agent.mp4 ../../frontend/public/landing/agent-poster.jpg
