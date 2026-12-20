#!/bin/sh
# Render a LinkedIn visual: framework/render.sh <path/to/slide.html> [slides]
#   one slide  -> slide.png (1080 x 1350)
#   carousel   -> slide.pdf (one page per slide, upload as a LinkedIn document) + cover.png + preview.png (all slides stacked)
#   banner     -> framework/render.sh <banner.html> banner  (1584 x 396)
# Headless Chrome can leave the bottom of the window unpainted, so we shoot a taller window and crop it.
set -e
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
HTML="$(cd "$(dirname "$1")" && pwd)/$(basename "$1")"; DIR="$(dirname "$HTML")"; N="${2:-1}"
OPTS="--headless=new --disable-gpu --hide-scrollbars --allow-file-access-from-files --force-device-scale-factor=1 --virtual-time-budget=3000"
shot() { # width height out
  "$CHROME" $OPTS --window-size="$1,$(($2 + 300))" --screenshot="$3" "file://$HTML" 2>/dev/null
  ffmpeg -v error -y -i "$3" -vf "crop=$1:$2:0:0" -frames:v 1 -update 1 "$3.crop.png" && mv "$3.crop.png" "$3"
}
if [ "$N" = banner ]; then shot 1584 396 "$DIR/banner.png"
elif [ "$N" -le 1 ]; then shot 1080 1350 "$DIR/slide.png"
else
  shot 1080 1350 "$DIR/cover.png"
  shot 1080 $((1350 * N)) "$DIR/preview.png"
  "$CHROME" $OPTS --no-pdf-header-footer --print-to-pdf="$DIR/slide.pdf" "file://$HTML" 2>/dev/null
fi
ls "$DIR"
