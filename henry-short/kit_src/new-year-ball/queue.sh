#!/usr/bin/env bash
# Render clips frame by frame; finished frames are skipped, so run it again after a stop.
#   queue.sh FRAMES_ROOT SAMPLES PCT EVERY clip...
O=$1 S=$2 P=$3 E=$4; shift 4; cd "$(dirname "$0")"; mkdir -p "$O"
for c in "$@"; do n=$(date +%s)
  if [ -f "$O/$c/DONE" ]; then echo "HAVE $c"; continue; fi
  blender -b --factory-startup --python-exit-code 1 --python clips.py -- --scene "$c" --clip --every "$E" --samples "$S" --pct "$P" --out "$O/$c" > "$O/$c.log" 2>&1 \
    && echo "OK $c $(( $(date +%s)-n ))s $(ls "$O/$c" | grep -c png) frames" || { echo "FAILED $c"; grep -E 'Error|\.py", line' "$O/$c.log" | tail -4; }
done
echo "QUEUE END"
