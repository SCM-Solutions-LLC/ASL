#!/bin/bash
# Low-res previews into the scratch folder, nothing in the repo changes.
#   check.sh still SHOT PCT T1 T2 ...     -> $OUT/SHOT-T.jpg each, and $OUT/sheet.jpg side by side
#   check.sh motion SHOT A B [EVERY]      -> every EVERYth frame from A to B s at 25%, tiled into $OUT/motion.jpg
set -u
cd "$(dirname "$0")" || exit 1
OUT=/private/tmp/claude-501/s/085752863756/scratchpad/cs
mode="$1" shot="$2"; shift 2
if [ "$mode" = still ]; then
  pct="$1"; shift
  blender -b --factory-startup -P scenes.py -- --shot "$shot" --out "$OUT/$shot-%s.jpg" --at "$@" --pct "$pct" --samples 10 2>&1 | grep -E "STILL|Error|Traceback" -A3
  args=(); for t in "$@"; do args+=(-i "$OUT/$shot-$t.jpg"); done
  ffmpeg -loglevel error -y "${args[@]}" -filter_complex "hstack=inputs=$#" "$OUT/sheet.jpg" 2>/dev/null || cp "$OUT/$shot-$1.jpg" "$OUT/sheet.jpg"
else
  dir="$OUT/motion-$shot"; mkdir -p "$dir"; find "$dir" -name '*.jpg' -delete
  blender -b --factory-startup -P scenes.py -- --shot "$shot" --out "$dir" --clip "$1" "$2" --pct 25 --samples 6 --every "${3:-6}" 2>&1 | grep -E "Error|Traceback" -A3
  ffmpeg -loglevel error -y -pattern_type glob -i "$dir/*.jpg" -vf "scale=150:-1,tile=8x4" -frames:v 1 "$OUT/motion.jpg"
fi
echo "OK $mode $shot"
