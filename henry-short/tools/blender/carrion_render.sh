#!/usr/bin/env bash
# Carrión Blender style test: per scene a still (64 samples) and a 4 s clip (120 frames, 24 samples) -> H.264.
# Run detached:  caffeinate -i nohup tools/blender/carrion_render.sh OUTDIR > OUTDIR/render.log 2>&1 &
set -euo pipefail
cd "$(dirname "$0")"
OUT=$(cd "${1:?outdir}" && pwd)
names=(x ward-1885 inoculation notebook)
for s in ${SCENES:-1 2 3}; do
  n=${names[$s]}
  t0=$(date +%s)
  blender -b --factory-startup --python carrion_world.py -- --scene "$s" --samples 64 --out "$OUT/$s-$n.jpg" --frames "$OUT/frames-$s" | grep -E "WROTE|FRAME|Error"
  ffmpeg -loglevel error -y -framerate 30 -i "$OUT/frames-$s/f_%04d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 18 -preset slow -movflags +faststart "$OUT/$s-$n.mp4"
  echo "SCENE $s done in $(( $(date +%s) - t0 )) s"
done
