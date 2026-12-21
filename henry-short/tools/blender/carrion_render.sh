#!/usr/bin/env bash
# Carrión Blender shots: per scene a 30 fps clip (Cycles 24 spp + denoise) -> H.264, and a mid-clip still.
# Run detached:  caffeinate -i nohup tools/blender/carrion_render.sh OUTDIR > render.log 2>&1 &
#   SCENES="1 2 3" picks scenes; PREFIX names the files (default v2-).
set -euo pipefail
OUT=$(cd "${1:?outdir}" && pwd)  # resolve before the cd below
cd "$(dirname "$0")"
FR=${FRAMES_DIR:-$OUT/.frames}
names=(x ward-1885 inoculation notebook)
frames=(0 150 240 180)
for s in ${SCENES:-1 2 3}; do
  n=${names[$s]}; mid=$(( ${frames[$s]} / 2 ))
  t0=$(date +%s)
  blender -b --factory-startup --python carrion_world.py -- --scene "$s" --samples 24 --still-frame "$mid" \
    --out "$OUT/${PREFIX-v2-}$s-$n.jpg" --frames "$FR/$s" > "$FR-$s.log" 2>&1
  ffmpeg -loglevel error -y -framerate 30 -i "$FR/$s/f_%04d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -an -movflags +faststart "$OUT/${PREFIX-v2-}$s-$n.mp4"
  echo "SCENE $s done in $(( $(date +%s) - t0 )) s"
done
