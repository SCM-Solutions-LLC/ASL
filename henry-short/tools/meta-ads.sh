#!/usr/bin/env bash
# Meta ad kit from the shorts as posted. Each ad video is the posted MP4's opening, cut at the end of
# a sentence that stands on its own (GUARDRAILS A4), scaled to 80% over a blurred copy of itself so
# its burned-in captions sit above Reels' bottom overlay, then the brand end card (src/ads).
# Images: the short's own YouTube thumbnail, 9:16 for Stories plus a centre 4:5 crop for Feed (the
# thumbnails keep their words inside that band). Usage: tools/meta-ads.sh  (run from henry-short/)
set -euo pipefail

OUT=out/meta-ads
ICLOUD="$HOME/Library/Mobile Documents/com~apple~CloudDocs/Downloads"
# The posting pipeline that holds the uploaded shorts and their thumbnails (src/thumbnails.tsx).
PIPE="$HOME/ASL/.claude/worktrees/moai-3d/henry-short"
MOAI="$PIPE/out"

# key | posted MP4 (matched to the YouTube upload by thumbnail) | cut (s) | thumbnail: a PNG, or a
# composition id in $PIPE to render | top of the 4:5 feed crop (px of 1920)
ADS=(
  "betelgeuse|$MOAI/betelgeuse/betelgeuse_9x16.mp4|12.8|thumb-betelgeuse|285"
  "moai|$MOAI/moai-reshaped/moai-reshaped_9x16.mp4|29.4|$MOAI/thumb-moai-reshaped.png|200"
  "pyramid|$ICLOUD/cleopatra-pyramid.mp4|13.1|thumb-cleopatra-pyramid|285"
  "red-spot|$HOME/Downloads/great-red-spot 2.mp4|8.4|thumb-great-red-spot|285"
  "deepest-hole|$HOME/Downloads/deepest-hole-long.mp4|21.4|thumb-deepest-hole-long|285"
)

mkdir -p "$OUT/video" "$OUT/image" "$OUT/.work"
W="$OUT/.work"
WABS="$PWD/$W"

npx remotion render src/ads/index.ts endcard "$W/endcard.mp4" --codec h264 --crf 18 --log error
# The card has no sound; give it a silent track so concat keeps the audio stream.
ffmpeg -v error -y -i "$W/endcard.mp4" -f lavfi -i anullsrc=r=48000:cl=stereo -shortest -c:v copy -c:a aac "$W/endcard_a.mp4"

for row in "${ADS[@]}"; do
  IFS='|' read -r key src cut thumb top <<<"$row"
  [ -f "$src" ] || { echo "missing $src" >&2; exit 1; }

  ffmpeg -v error -y -t "$cut" -i "$src" -filter_complex "
    [0:v]fps=30,scale=1080:1920,split[a][b];
    [a]boxblur=40:2,eq=brightness=-0.28[bg];
    [b]scale=864:1536[fg];
    [bg][fg]overlay=108:40,format=yuv420p[v];
    [0:a]aresample=48000,afade=t=out:st=$(echo "$cut - 0.35" | bc):d=0.35[au]" \
    -map "[v]" -map "[au]" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k "$W/$key-cut.mp4"
  ffmpeg -v error -y -i "$W/$key-cut.mp4" -i "$W/endcard_a.mp4" -filter_complex \
    "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" -map "[v]" -map "[a]" \
    -c:v libx264 -crf 18 -preset medium -pix_fmt yuv420p -c:a aac -b:a 192k -movflags +faststart \
    "$OUT/video/huhnestly-$key-9x16.mp4"

  if [[ "$thumb" != *.png ]]; then
    (cd "$PIPE" && npx remotion still src/index.ts "$thumb" "$WABS/$key-thumb.png" --log error)
    thumb="$W/$key-thumb.png"
  fi
  [ -f "$thumb" ] || { echo "missing $thumb" >&2; exit 1; }
  ffmpeg -v error -y -i "$thumb" -vf "scale=1080:1920" "$OUT/image/huhnestly-$key-9x16.png"
  ffmpeg -v error -y -i "$thumb" -vf "scale=1080:1920,crop=1080:1350:0:$top" "$OUT/image/huhnestly-$key-4x5.png"
  echo "done $key"
done
