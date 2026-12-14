# Arctic map for the Andrée balloon short (src/shorts/andree-balloon/). Reuses the GEBCO tile reader and
# colour ramp of tools/zealandia_maps.py (same venv: pmtiles, requests, pillow, numpy; Natural Earth
# 10m land + minor islands geojson in /tmp/dl/ne/).
#   python tools/andree_maps.py <henry-short dir>
# Writes public/img/andree-balloon/arctic.jpg (Web Mercator, GEBCO 2026 seafloor, Natural Earth land drawn
# in pale grey) and prints every place's pixel position on it, copied into the short's code.
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zealandia_maps import stitch, tile_xy, ramp, SEA  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.join(ROOT, "public/img/andree-balloon/")
os.makedirs(OUT, exist_ok=True)

Z, LO0, LO1, LA0, LA1 = 7, 2.0, 48.0, 84.6, 77.0
PLACES = {
    "danes": (10.85, 79.70),  # Danskøya (Danes Island), NW Svalbard: launch site, 11 Jul 1897
    "landing": (29.87, 82.933),  # where Örnen came down, 14 Jul 1897: 82°56'N 29°52'E (Andrée Diaries p. 96, 125)
    "kvitoya": (32.5, 80.12),  # Kvitøya (White Island), reached 5 Oct 1897
}
# Strindberg's and Andrée's position fixes (The Andrée Diaries, 1931; page numbers in SOURCES).
FLIGHT = [(16.0, 82.0)]  # becalmed, 12-13 Jul (p. 88)
MARCH = [
    (29.67, 82.635),  # 21 Jul, camp at the landing site (p. 65)
    (29.2, 82.367),  # ~1 Aug: drifted west faster than they marched east (p. 142)
    (28.5, 82.45),  # ~3 Aug (p. 146); course changed 4 Aug to the Seven Islands
    (29.08, 81.942),  # mid-Aug (p. 157)
    (30.0, 81.9),  # mid-Aug, Andrée's diary (p. 374)
    (31.0, 81.833),  # "long. to-day 31° E and probably latitude 81° 50" (p. 377)
]


def landmask(shape, x0, y0, n, S=2):
    H, W = shape
    mask = Image.new("L", (W * S, H * S), 0)
    d = ImageDraw.Draw(mask)

    def P(lo, la):
        X, Y = tile_xy(lo, min(la, 85), n)
        return ((X - x0) * 256 * S, (Y - y0) * 256 * S)

    for fn in ["ne_10m_land", "ne_10m_minor_islands"]:
        for f in json.load(open(f"/tmp/dl/ne/{fn}.json"))["features"]:
            g = f["geometry"]
            polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for poly in polys:
                lons = [p[0] for p in poly[0]]
                lats = [p[1] for p in poly[0]]
                if max(lats) < LA1 - 3 or max(lons) < LO0 - 20 or min(lons) > LO1 + 20:
                    continue
                d.polygon([P(*p) for p in poly[0]], fill=255)
                for h in poly[1:]:
                    d.polygon([P(*p) for p in h], fill=0)
    return np.asarray(mask.resize((W, H), Image.LANCZOS)).astype(np.float64) / 255


def colour(E, m, zf=0.03):
    e2 = E.astype(np.float64).copy()
    e2[(e2 <= -9999) | (e2 >= 0)] = -50
    dy, dx = np.gradient(e2)
    sx, sy = dx * zf, dy * zf
    az, alt = math.radians(315), math.radians(40)
    slope = np.arctan(np.hypot(sx, sy))
    asp = np.arctan2(-sx, sy)
    hs = np.clip(np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - asp), 0, 1)
    sea = np.clip(ramp(e2, SEA) * (0.5 + 0.55 * hs)[..., None], 0, 255)
    land = np.array([226, 232, 236.0])  # pale grey: snow and glacier-covered islands
    rgb = sea * (1 - m[..., None]) + land * m[..., None]
    return rgb.astype(np.uint8)


if __name__ == "__main__":
    E, x0, y0, n = stitch(Z, LO0, LO1, LA0, LA1)
    m = landmask(E.shape, x0, y0, n)
    im = Image.fromarray(colour(E, m))
    xa, ya = tile_xy(LO0, LA0, n)
    xb, yb = tile_xy(LO1, LA1, n)
    box = [round((xa - x0) * 256), round((ya - y0) * 256), round((xb - x0) * 256), round((yb - y0) * 256)]
    im = im.crop(box)
    im.save(OUT + "arctic.jpg", quality=88)
    pos = {}
    for k, (lo, la) in PLACES.items():
        X, Y = tile_xy(lo, la, n)
        pos[k] = [round((X - x0) * 256 - box[0], 1), round((Y - y0) * 256 - box[1], 1)]
    for name, pts in (("flight", FLIGHT), ("march", MARCH)):
        q = []
        for lo, la in pts:
            X, Y = tile_xy(lo, la, n)
            q.append([round((X - x0) * 256 - box[0], 1), round((Y - y0) * 256 - box[1], 1)])
        pos[name] = q
    for la in (81.35, 80.75):  # 12 and 15 Sept latitudes (p. ~401); longitude not given
        pos[f"lat_{la}"] = round((tile_xy(30, la, n)[1] - y0) * 256 - box[1], 1)
    # pixels per km north-south at the landing latitude, for distance bars
    Ya = tile_xy(29.87, 82.43, n)[1]
    Yb = tile_xy(29.87, 83.43, n)[1]
    pos["px_per_km_ns_82_9"] = round((Ya - Yb) * 256 / 111.2, 4)
    print("arctic.jpg", im.size, json.dumps(pos))
