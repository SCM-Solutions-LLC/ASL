#!/bin/sh
# Bundles the film page and draws every frame with four browsers; a stopped run carries on.   sh render.sh <work dir> <frames dir> [width]
set -e; cd "$(dirname "$0")"; mkdir -p "$1"; cp model/body.* timing.json web/index.html "$1/"
../../node_modules/.bin/esbuild web/film.js --bundle --format=esm --outfile="$1/film.js" --log-level=warning
N=$(python3 -c "import json;print(round(json.load(open('timing.json'))['end']*30))")
for r in 0 1 2 3; do node web/render.cjs "$1" "$2" 0 "$N" 1 "${3:-1080}" 1.5 4 $r > "$1/log$r" 2>&1 & done; wait; tail -qn1 "$1"/log?
