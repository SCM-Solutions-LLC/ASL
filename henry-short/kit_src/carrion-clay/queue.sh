#!/bin/bash
# Renders the shots listed in QUEUE (one id per line, appended while it runs), one at a time, at full size; after each one it
# encodes clips/<id>.mp4, commits only that file and pushes it. Resumable: frames already on disk are kept, finished ids are
# listed in DONE. Waits up to 6 hours for more ids, then stops. Usage: queue.sh QUEUE DONE FRAMES_DIR
set -u
cd "$(dirname "$0")" || exit 1
Q="$1" D="$2" F="$3"
mkdir -p clips "$F"
touch "$D"
idle=0
while [ $idle -lt 360 ]; do
  id=$(grep -vxF -f "$D" "$Q" | head -1)
  if [ -z "$id" ]; then idle=$((idle + 1)); sleep 60; continue; fi
  idle=0
  # render from the last commit, not the working copy: scenes.py is edited while this runs
  snap="$F/.snap"; rm -rf "$snap"; mkdir -p "$snap"
  git archive HEAD . | tar -x -C "$snap" || { echo "SNAPSHOT FAILED $id"; echo "$id" >> "$D"; continue; }
  len=$(python3 -c "import re,sys;print(re.search(r'\"$id\": ([0-9.]+)', open('$snap/scenes.py').read()).group(1))")
  echo "SHOT $id ${len}s $(date +%T)"
  t0=$(date +%s)
  (cd "$snap" && blender -b --factory-startup -P scenes.py -- --shot "$id" --out "$F/$id" --clip 0 "$len" --pct 100 --samples 24 </dev/null 2>&1 | grep -E "Error|Traceback" | head -5)
  want=$(python3 -c "print(round($len * 30))")
  have=$(ls "$F/$id" | wc -l | tr -d ' ')
  if [ "$have" -ne "$want" ]; then echo "FAILED $id: $have/$want frames, skipped (re-add the id to retry)"; echo "$id" >> "$D"; continue; fi
  ffmpeg -loglevel error -y -framerate 30 -i "$F/$id/%04d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 20 -an -movflags +faststart "clips/$id.mp4" || exit 1
  git add "clips/$id.mp4" && git commit -q -m "Carrión clay: clip $id ($have frames, $(( $(date +%s) - t0 )) s)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- "clips/$id.mp4"
  ok=""
  for i in 1 2 3 4; do git pull -q --rebase --autostash origin draft/carrion-self-experiment && git push -q origin HEAD:draft/carrion-self-experiment && { ok=1; break; }; sleep $((i * 20)); done
  echo "DONE $id $(( $(date +%s) - t0 ))s ${ok:+pushed $(git log -1 --format=%h)}${ok:-PUSH FAILED}"
  echo "$id" >> "$D"
done
echo QUEUE-IDLE-STOP
