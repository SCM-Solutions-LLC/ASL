#!/bin/bash
# Renders the shots from the last one back, while another machine starts at the front. Usage: render_backwards.sh PYTHON OUT_FOLDER [STOP_SHOT]
# PCT and SAMPLES in the environment set the size and quality. Finished shots become OUT_FOLDER/<shot>.tar. A stopped run carries on. Stops before STOP_SHOT, or when OUT_FOLDER/STOP exists.
set -u
cd "$(dirname "$0")" || exit 1
mkdir -p "$2"
"$1" -c "
import sys; sys.path.insert(0, 'edit')
from build import shots
for n, _, k, skip in reversed(shots()): print(n, (k + skip) / 30)" | while read -r n b; do
  [ "$n" = "${3:-}" ] && break
  [ -f "$2/STOP" ] && break
  [ -f "$2/$n.tar" ] && continue
  echo "SHOT $n $(date +%T)"
  "$1" scenes.py --shot "$n" --out "$2/$n" --clip 0 "$b" --pct "${PCT:-57}" --samples "${SAMPLES:-8}" </dev/null 2>&1 | grep -E "Error|Traceback"
  tar cf "$2/$n.part" -C "$2" "$n" && mv "$2/$n.part" "$2/$n.tar"
done
echo ALLDONE
