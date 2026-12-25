"""Fetch the CC0 Poly Haven files the New Year ball scenes read (git ignores tools/blender/assets). Run once:
  python3 fetch_assets.py        MakeHuman files come from tools/blender/fetch_assets.sh."""
import concurrent.futures as cf
import json
import urllib.request as u
from pathlib import Path

A = Path(__file__).resolve().parents[2] / "tools" / "blender" / "assets"
TEX = "damp_beach_sand_02 coast_sand_rocks_02 wood_floor_deck dark_paneled_wood wood_table_worn red_brick white_sandstone_blocks_02 asphalt_02 roof_slates_02 weathered_planks snow_02 rock_face_03 cobblestone_embedded_asphalt grass_ground rough_linen".split()
HDR = "kloofendal_48d_partly_cloudy_puresky qwantani_dawn_puresky qwantani_night_puresky kloofendal_misty_morning_puresky wasteland_clouds_puresky".split()
MOD = "seadogs_compass".split()


def get(url):
    return u.urlopen(u.Request(url, headers={"User-Agent": "asset-fetch/1.0"}), timeout=90).read()


def save(url, f):
    if not f.exists() or not f.stat().st_size:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(get(url))


def jobs(i):
    files = json.loads(get(f"https://api.polyhaven.com/files/{i}"))
    if i in TEX:
        for key, short in (("Diffuse", "diff"), ("nor_gl", "nor_gl"), ("Rough", "rough")):
            if key in files:
                yield files[key]["2k"]["jpg"]["url"], A / i / f"{i}_{short}_2k.jpg"
    elif i in HDR:
        yield files["hdri"]["4k"]["hdr"]["url"], A / "hdri" / f"{i}_4k.hdr"
    else:
        g = files["gltf"]["2k"]["gltf"]
        yield g["url"], A / "models" / i / f"{i}.gltf"
        for name, x in g["include"].items():
            yield x["url"], A / "models" / i / name


with cf.ThreadPoolExecutor(10) as ex:
    todo = [j for js in ex.map(lambda i: list(jobs(i)), TEX + HDR + MOD) for j in js]
    list(ex.map(lambda j: save(*j), todo))
print(len(todo), "files in", A)
