#!/usr/bin/env bash
# One moment of each clip: stills.sh OUTDIR SAMPLES PCT clip@seconds ...
O=$1 S=$2 P=$3; shift 3; cd "$(dirname "$0")"; mkdir -p "$O"
for x in "$@"; do c=${x%@*} t=${x#*@}; n=$(date +%s)
  blender -b --factory-startup --python-exit-code 1 --python clips.py -- --scene "$c" --at "$t" --samples "$S" --pct "$P" --out "$O/${c}_$t.jpg" > "$O/${c}_$t.log" 2>&1 && echo "OK $x $(( $(date +%s)-n ))s" || { echo "FAILED $x"; grep -E 'Error|clips.py|scenes.py|kit.py|people.py|ship.py' "$O/${c}_$t.log" | grep -v "^Read" | tail -4; }
done
