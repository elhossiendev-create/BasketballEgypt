#!/usr/bin/env bash
# Silent vertical 1080x1920 demo video of the site, built from full-page captures with a smooth vertical pan.
# usage: bash scripts/central/make_demo_video.sh [out.mp4] [seconds-per-page]
set -u
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
OUT=${1:-/downloads/egybasketball-demo.mp4}
D=${2:-6}
WORK=/tmp/demo_build
rm -rf "$WORK"; mkdir -p "$WORK"
PAGES="index.html p/c-premier-men.html p/m-4400.html p/player-abd-el-fadil-ebrahim.html"
PORT=8935
cd "$ROOT" && (python3 -m http.server $PORT >/dev/null 2>&1 & echo $! > "$WORK/srv.pid")
sleep 2
i=0
for p in $PAGES; do
  i=$((i+1))
  google-chrome --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
    --window-size=1080,14000 --virtual-time-budget=5000 \
    --screenshot="$WORK/raw$i.png" "http://127.0.0.1:$PORT/$p" >/dev/null 2>&1
done
kill "$(cat $WORK/srv.pid)" 2>/dev/null
python3 - "$WORK" "$i" <<'PY'
import sys
from PIL import Image
work, n = sys.argv[1], int(sys.argv[2])
for k in range(1, n + 1):
    im = Image.open('%s/raw%d.png' % (work, k)).convert('RGB')
    w, h = im.size
    px = im.load()
    bottom = [px[x, h - 5] for x in range(0, w, 20)]
    end = h
    run = 0
    for y in range(h - 10, 100, -10):
        row = [px[x, y] for x in range(0, w, 20)]
        run = run + 1 if row == bottom else 0
        if run > 3:            # 4 consecutive identical blank rows
            end = y
    end = max(1920, min(h, end + 30))
    im.crop((0, 0, w, end)).save('%s/page%d.png' % (work, k))
    print('page%d %dx%d' % (k, w, end))
PY
: > "$WORK/list.txt"
i=0
for f in $WORK/page*.png; do
  i=$((i+1))
  h=$(python3 -c "from PIL import Image;print(Image.open('$f').size[1])")
  spd=$(python3 -c "print(round(max(0,$h-1920)/$D,2))")
  ffmpeg -y -hide_banner -loglevel error -loop 1 -t "$D" -i "$f" \
    -vf "scale=1080:-2,crop=1080:1920:0:'min(max(0,t*$spd),max(0,ih-1920))',setsar=1,fps=30" \
    -an -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$WORK/clip$i.mp4" || exit 1
  echo "file '$WORK/clip$i.mp4'" >> "$WORK/list.txt"
done
ffmpeg -y -hide_banner -loglevel error -f concat -safe 0 -i "$WORK/list.txt" \
  -an -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -movflags +faststart "$OUT"
ffprobe -v error -show_entries format=duration,size -show_entries stream=width,height,codec_name -of default=nw=1 "$OUT"
