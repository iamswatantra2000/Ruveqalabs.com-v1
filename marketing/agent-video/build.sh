#!/usr/bin/env bash
# Builds the 24 s Quality agent film: Kokoro voiceover + a quiet pad + rendered scenes.html,
# then copies it to frontend/public/landing/agent.mp4 with a poster.
#   VOICE=af_heart SPEED=1.0   Kokoro voice (needs ../intro-video/.venv, or PY=/path/to/python)
#   SKIP_RENDER=1              reuse out/frames.mp4
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p out vo
DUR=24
VOICE="${VOICE:-af_heart}"; SPEED="${SPEED:-1.0}"
# The venv lives in the main checkout's intro-video folder (it is not committed).
MAIN="$(cd "$(git rev-parse --git-common-dir)/.." && pwd)"
PY="${PY:-$(for p in ../intro-video/.venv/bin/python "$MAIN/marketing/intro-video/.venv/bin/python"; do [[ -x $p ]] && { echo "$p"; break; }; done)}"
[[ -n "$PY" ]] || { echo "no Kokoro venv found: set PY=/path/to/python"; exit 1; }

# start (s) | line — keep in step with SCENES in scenes.html
LINES=(
"0.6|Meet your Quality agent. Ask about any part, lot or die, in plain words."
"6.3|Why did the brackets crack? It answers from your MES records, with a source on every sentence."
"14.6|And it never blames a person. It points to what the records show."
"20.2|Every answer, traced to the line."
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
ffmpeg -y -loglevel error "${inputs[@]}" -filter_complex "${filters}${mixin}amix=inputs=$i:normalize=0,apad=whole_dur=$DUR,atrim=0:$DUR,highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=0.12:ratio=3:attack=8:release=120:makeup=1.5,loudnorm=I=-16:TP=-1.5[vo]" -map "[vo]" -ar 44100 out/voice.wav

echo "== pad (a soft A-minor chord that breathes)"
ffmpeg -y -loglevel error -f lavfi -i "aevalsrc='0.10*sin(2*PI*110*t)+0.07*sin(2*PI*220*t)+0.05*sin(2*PI*261.63*t)+0.05*sin(2*PI*329.63*t)+0.03*sin(2*PI*440*t)*(0.5+0.5*sin(2*PI*0.2*t))':s=44100:d=$DUR" \
  -af "lowpass=f=1400,tremolo=f=0.25:d=0.3,afade=t=in:d=2,afade=t=out:st=$((DUR-3)):d=3,aformat=channel_layouts=stereo" out/pad.wav

if [[ -z "${SKIP_RENDER:-}" ]]; then
  echo "== frames"
  node render.mjs out/frames.mp4 30 $DUR
fi

echo "== mix"
ffmpeg -y -loglevel error -i out/frames.mp4 -i out/voice.wav -i out/pad.wav -filter_complex "\
[1:a]aformat=channel_layouts=stereo,asplit=2[vo][key];[2:a]volume=-14dB[m];\
[m][key]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=300[duck];\
[vo][duck]amix=inputs=2:normalize=0,alimiter=limit=0.9[a]" \
  -map 0:v -map "[a]" -c:v libx264 -crf 24 -preset slow -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart out/quality-agent.mp4

echo "== site files"
cp out/quality-agent.mp4 ../../frontend/public/landing/agent.mp4
ffmpeg -y -loglevel error -ss 3.6 -i out/frames.mp4 -frames:v 1 -vf scale=1280:-2 -q:v 4 ../../frontend/public/landing/agent-poster.jpg
ls -la ../../frontend/public/landing/agent.mp4 ../../frontend/public/landing/agent-poster.jpg
