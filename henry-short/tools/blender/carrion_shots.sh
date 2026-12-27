#!/usr/bin/env bash
# Carrión short, Step 2 shots: each a 1080x1920 30 fps clip (Cycles 24 spp + denoise) -> H.264 CRF 20, no audio.
# Run detached:  caffeinate -i nohup tools/blender/carrion_shots.sh OUTDIR 01-plea 03-railway ... > shots.log 2>&1 &
# Frames go to $FRAMES_DIR/<shot>/ (default OUTDIR/.frames) and resume where they stopped.
set -euo pipefail
OUT=$(cd "${1:?outdir}" && pwd); shift  # resolve before the cd below
FR=${FRAMES_DIR:-$OUT/.frames}
cd "$(dirname "$0")"
for s in "$@"; do
  t0=$(date +%s)
  blender -b --factory-startup --python carrion_world.py -- --scene "$s" --samples 24 --pct "${PCT:-100}" \
    --out "$FR/$s-still.jpg" --frames "$FR/$s" > "$FR-$s.log" 2>&1
  ffmpeg -loglevel error -y -framerate 30 -i "$FR/$s/f_%04d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 20 -preset slow -an -movflags +faststart "$OUT/$s.mp4"
  echo "SHOT $s done in $(( $(date +%s) - t0 )) s"
done
