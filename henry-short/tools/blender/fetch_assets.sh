#!/usr/bin/env bash
# What the Blender scenes read and git does not hold (tools/blender/assets/ is ignored); run this once.
# Texture scans: Poly Haven, CC0 (polyhaven.com/license), 2K JPG, about 59 MB in all.
# Each set is credited in public/SOURCES.json under public/3d/cleopatra-world.mp4 (D1).
set -euo pipefail
cd "$(dirname "$0")"
for id in aerial_beach_01 dense_sand sandy_gravel_02 sandstone_blocks_05 rock_face_03 rough_linen; do
  mkdir -p "assets/$id"
  for map in diff nor_gl rough disp; do
    f="assets/$id/${id}_${map}_2k.jpg"
    [ -s "$f" ] || curl -fsSL -A "asset-fetch/1.0" -o "$f" "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/$id/${id}_${map}_2k.jpg"
  done
done
# The MakeHuman system assets (skins, eyes), CC0, 267 MB: tools/blender/make_people.py reads them.
mkdir -p assets/makehuman
zip=assets/makehuman/makehuman_system_assets_cc0.zip
[ -s "$zip" ] || curl -fsSL -A "asset-fetch/1.0" -o "$zip" "https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip"
[ -d assets/makehuman/data/skins ] || unzip -q -o "$zip" -d assets/makehuman/data
# Maya survey scene (tools/blender/maya_survey.py): Poly Haven, CC0. Broadleaf tree and shrub models
# (1K .blend with their textures), a forest-floor scan (2K) and a misty-morning sky (4K HDR), about 330 MB.
# Credited in public/SOURCES.json under public/3d/maya-flight.mp4 (D1).
for id in island_tree_01 island_tree_02 island_tree_03 tree_small_02 shrub_02; do
  [ -s "assets/models/$id/${id}_1k.blend" ] && continue
  mkdir -p "assets/models/$id"
  curl -fsSL -A "asset-fetch/1.0" "https://api.polyhaven.com/files/$id" | python3 -c '
import json, sys
b = json.load(sys.stdin)["blend"]["1k"]["blend"]
print(b["url"], sys.argv[1] + "_1k.blend")
for path, f in b["include"].items():
    print(f["url"], path)' "$id" | while read -r url rel; do
    mkdir -p "assets/models/$id/$(dirname "$rel")"
    curl -fsSL -A "asset-fetch/1.0" -o "assets/models/$id/$rel" "$url"
  done
done
mkdir -p assets/forest_leaves_02
for map in diffuse nor_gl rough; do
  f="assets/forest_leaves_02/forest_leaves_02_${map}_2k.jpg"
  [ -s "$f" ] || curl -fsSL -A "asset-fetch/1.0" -o "$f" "https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/forest_leaves_02/forest_leaves_02_${map}_2k.jpg"
done
f=assets/kloofendal_misty_morning_puresky_4k.hdr
[ -s "$f" ] || curl -fsSL -A "asset-fetch/1.0" -o "$f" "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/kloofendal_misty_morning_puresky_4k.hdr"
# Maya city surfaces (lime plaster, worn red paint, cracked plaza plaster, thatch, wooden posts): Poly Haven, CC0,
# 2K JPG. Credited in public/SOURCES.json under the Maya reconstruction clips (D1).
for id in white_stucco red_plaster_weathered worn_cracked_plaster thatch_roof_angled bark_brown_01 grass_ground dry_ground_01; do
  mkdir -p "assets/$id"
  curl -fsSL -A "asset-fetch/1.0" "https://api.polyhaven.com/files/$id" | python3 -c '
import json, sys
d = json.load(sys.stdin)
for k, name in (("Diffuse", "diff"), ("Rough", "rough"), ("nor_gl", "nor_gl"), ("Displacement", "disp")):
    if k in d:
        print(d[k]["2k"]["jpg"]["url"], sys.argv[1] + "_" + name + "_2k.jpg")' "$id" | while read -r url f; do
    [ -s "assets/$id/$f" ] || curl -fsSL -A "asset-fetch/1.0" -o "assets/$id/$f" "$url"
  done
done
# Golden-hour sky with soft clouds for the reconstruction (Poly Haven, CC0, 4K HDR).
f=assets/evening_road_01_puresky_4k.hdr
[ -s "$f" ] || curl -fsSL -A "asset-fetch/1.0" -o "$f" "https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/4k/evening_road_01_puresky_4k.hdr"
du -sh assets
