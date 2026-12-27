#!/bin/bash
# Renders 30% stills of one shot into stills/SHOT-Ts.jpg, commits scenes + kit + those stills, pushes, and queues the shot.
#   publish.sh SHOT T1 T2 ...
set -u
cd "$(dirname "$0")" || exit 1
shot="$1"; shift
Q=/private/tmp/claude-501/s/085752863756/scratchpad/cq/queue.txt
mkdir -p stills; find stills -name "$shot-*.jpg" -delete
for t in "$@"; do
  blender -b --factory-startup -P scenes.py -- --shot "$shot" --out "stills/$shot-${t//./_}s.jpg" --at "$t" --pct 30 --samples 12 2>&1 | grep -E "Error|Traceback" -A3
done
git add -A stills scenes.py kit.py puppet.py head.py motion.py && git commit -q -m "Carrión clay: stills for $shot

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- stills scenes.py kit.py puppet.py head.py motion.py
for i in 1 2 3 4; do git pull -q --rebase --autostash origin draft/carrion-self-experiment && git push -q origin HEAD:draft/carrion-self-experiment && break; sleep $((i * 15)); done
grep -qx "$shot" "$Q" || echo "$shot" >> "$Q"
echo "PUBLISHED $shot $(git log -1 --format=%h)"
