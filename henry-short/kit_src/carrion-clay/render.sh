#!/bin/bash
# Renders the 10 s clay 01-plea clip, encodes it and pushes it. Usage: render.sh FRAMES_DIR  (a stopped run carries on)
set -u
cd "$(dirname "$0")" || exit 1
F="$1"
blender -b --factory-startup -P plea.py -- --out "$F" --clip 0 10 --pct 100 --samples 24 </dev/null 2>&1 | grep -E "^FRAME|Error|Traceback"
[ "$(ls "$F"/*.jpg | wc -l)" -eq 300 ] || { echo "FRAMES MISSING"; exit 1; }
ffmpeg -loglevel error -y -framerate 30 -i "$F/%04d.jpg" -c:v libx264 -pix_fmt yuv420p -crf 20 -an -movflags +faststart 01-plea-clay.mp4 || exit 1
git add 01-plea-clay.mp4 && git commit -q -m "Carrión clay test: 01-plea clip (1080x1920, 10 s)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" -- 01-plea-clay.mp4
for i in 1 2 3 4; do git pull -q --rebase origin draft/carrion-self-experiment && git push -q origin HEAD:draft/carrion-self-experiment && { echo "PUSHED $(git log -1 --format=%h)"; exit 0; }; sleep $((i * 15)); done
echo "PUSH FAILED"
