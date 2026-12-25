#!/usr/bin/env bash
# Render stills: render.sh OUTDIR SAMPLES PCT scene...   (assets: fetch_assets.py, then `scenes.py -- --scene bake` once)
set -uo pipefail
O=$1 S=$2 P=$3; shift 3; cd "$(dirname "$0")"; mkdir -p "$O"
for s in "$@"; do
  t=$(date +%s)
  blender -b --factory-startup --python-exit-code 1 --python scenes.py -- --scene "$s" --samples "$S" --pct "$P" --out "$O/$s.jpg" > "$O/$s.log" 2>&1 && echo "STILL $s $(( $(date +%s) - t ))s" || { echo "FAILED $s"; grep -E 'Error|scenes.py|kit.py|people.py|ship.py' "$O/$s.log" | tail -6; }
done
