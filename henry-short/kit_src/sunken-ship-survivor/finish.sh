#!/bin/sh
# The card sits over the diver's chest, so his face stays clear.
# Puts the drawn frames, the follow card and the sound together.   sh finish.sh <frames dir> <card dir> <mix.wav> <out.mp4>     (run in henry-short/)
set -e; T=$(python3 -c "import json;d=json.load(open('kit_src/sunken-ship-survivor/timing.json'));print(round(d['e'][-1]+.45,2), d['end'])"); C=${T% *}; E=${T#* }
ffmpeg -y -v error -framerate 30 -i "$1/%05d.jpg" -framerate 30 -i "$2/element-%02d.png" -i "$3" -filter_complex "[1:v]tpad=stop_mode=clone:stop_duration=5,setpts=PTS+$C/TB[c];[0:v][c]overlay=y=760:enable='gte(t,$C)':eof_action=pass,format=yuv420p[v]" \
  -map "[v]" -map 2:a -r 30 -t "$E" -c:v libx264 -crf 18 -preset medium -profile:v high -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$4"
