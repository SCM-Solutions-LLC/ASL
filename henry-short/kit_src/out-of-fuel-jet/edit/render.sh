#!/bin/sh
# Renders every shot's frames into $1/<shot>/, JOBS shots at a time (4 is quickest on a 4-core processor, 1 on a graphics chip); a stopped run carries on.   sh render.sh /tmp/frames [every]
cd "$(dirname "$0")/.." || exit 1
python3 edit/build.py --list "${2:-1}" | xargs -P "${JOBS:-1}" -L 1 sh -c '${BLENDER_PY:-/tmp/bv/bin/python} scenes.py --shot "$1" --out "$0/$1" --clip 0 "$2" --pct ${PCT:-50} --samples ${SAMPLES:-3} --every "$3" 2>&1 | grep --line-buffered -E "FRAME|Error" ; echo "DONE $1"' "$1" 
