#!/bin/sh
# Renders every shot's frames into $1/<shot>/, one shot after another (one already uses every core); a stopped run carries on.   sh render.sh /tmp/frames [every]
cd "$(dirname "$0")/.." || exit 1
python3 edit/build.py --list "${2:-1}" | xargs -P 1 -L 1 sh -c '${BLENDER_PY:-/tmp/bv/bin/python} scenes.py --shot "$1" --out "$0/$1" --clip 0 "$2" --pct ${PCT:-57} --samples ${SAMPLES:-4} --every "$3" 2>&1 | grep -E "FRAME|Error" ; echo "DONE $1"' "$1" 
