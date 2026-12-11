# Seafloor maps and photo crop for the Sandy Island carousel (src/carousel/sandy-island.tsx).
# Reuses the GEBCO + Natural Earth map code of tools/zealandia_maps.py (same venv: pmtiles, requests,
# pillow, numpy; Natural Earth geojson in /tmp/dl/ne/; NASA original in /tmp/dl/nasa/).
#   python tools/sandy_island_maps.py <repo henry-short dir>
# Writes public/img/sandy-island/*.jpg and prints each label's pixel position on the 1080x1350 slide
# (copied by hand into the carousel). All positions are projected from longitude/latitude (Web Mercator).
import json, math, os, sys
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from zealandia_maps import stitch, landmask, colour  # noqa: E402

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
OUT = os.path.join(ROOT, "public/img/sandy-island/")
os.makedirs(OUT, exist_ok=True)
W, H = 1080, 1350

# Sandy Island as drawn in the old data sets: ~25 km long, ~5 km wide, near 19°S 160°E
# (Seton et al., Eos 2013). The research ship passed about 5 km south of it.
SANDY = (159.93, -19.15)
SHIP = (159.93, -19.31)


def build(name, z, lo0, lo1, la0, la1, zf):
    E, x0, y0, n = stitch(z, lo0, lo1, la0, la1)
    m = landmask(E.shape, x0, y0, n)
    meta = {"z": z, "x0": x0, "y0": y0, "n": n}
    return E, m, Image.fromarray(colour(E, m, zf)), meta


def proj(meta, lo, la):
    n = meta["n"]
    X = (lo + 180) / 360 * n
    Y = (1 - math.log(math.tan(math.radians(la)) + 1 / math.cos(math.radians(la))) / math.pi) / 2 * n
    return (X - meta["x0"]) * 256, (Y - meta["y0"]) * 256


def crop(im, meta, clo, cla, srcw, pts, out):
    cx, cy = proj(meta, clo, cla)
    srch = srcw * H / W
    box = (cx - srcw / 2, cy - srch / 2, cx + srcw / 2, cy + srch / 2)
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= im.width and box[3] <= im.height, (out, box, im.size)
    c = im.crop(tuple(int(round(b)) for b in box)).resize((W, H), Image.LANCZOS)
    c.save(OUT + out, quality=90)
    s = W / srcw
    L = {k: [round((proj(meta, lo, la)[0] - box[0]) * s), round((proj(meta, lo, la)[1] - box[1]) * s)] for k, (lo, la) in pts.items()}
    # pixels per km at the island's latitude (north-south), for drawing the 25 km x 5 km outline
    y_a = proj(meta, SANDY[0], SANDY[1] + 0.5)[1]
    y_b = proj(meta, SANDY[0], SANDY[1] - 0.5)[1]
    L["px_per_km"] = round((y_b - y_a) * s / 111.0, 3)
    print(out, [round(b) for b in box], json.dumps(L))
    return c


def sepia(img, mask_img):
    """Chart-style version of a map: paper sea, depth as faint ink tone, land as plain tan."""
    g = np.asarray(img.convert("L")).astype(np.float64) / 255
    paper = np.array([236, 222, 190.0])
    ink = np.array([120, 92, 60.0])
    t = 0.62 + 0.38 * g
    rgb = ink[None, None, :] * (1 - t[..., None]) + paper[None, None, :] * t[..., None]
    m = np.asarray(mask_img).astype(np.float64)[..., None] / 255
    rgb = rgb * (1 - m) + np.array([176, 128, 78.0]) * m
    noise = np.random.default_rng(1).normal(0, 4, rgb.shape[:2])[..., None]
    return Image.fromarray(np.clip(rgb + noise, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))


if __name__ == "__main__":
    # Regional map: eastern Australia to New Caledonia.
    E, m, im, meta = build("region", 7, 146, 171, -11, -31, 0.03)
    pts = {"sandy": SANDY, "aus": (149.6, -23.0), "nc": (165.4, -21.2), "noumea": (166.45, -22.27), "brisbane": (153.03, -27.47)}
    crop(im, meta, 158.0, -21.0, 1600, pts, "region.jpg")
    mask = Image.fromarray((m * 255).astype(np.uint8))
    crop(sepia(im, mask), meta, 158.0, -21.0, 1600, pts, "chart.jpg")
    # Close-up of the spot, about 95 km across.
    E, m, im, meta = build("close", 10, 159.2, 160.7, -18.55, -19.95, 0.012)
    print("depth at outline centre (m):", round(float(E[int(proj(meta, *SANDY)[1]), int(proj(meta, *SANDY)[0])])))
    # GEBCO cells here are ~450 m, so the 95 km view is softened slightly to hide the cell grid.
    crop(im.filter(ImageFilter.GaussianBlur(2.5)), meta, 159.93, -19.2, 690, {"sandy": SANDY, "ship": SHIP}, "spot.jpg")
    # NASA MODIS, Aqua, 28 July 2012: the Havre pumice raft (Earth Observatory image 78863).
    src = Image.open("/tmp/dl/nasa/kermadecIsland_amo_2012207_lrg.jpg").convert("RGB")
    w = 1100
    h = w * H / W
    cx, cy = 860, 900
    box = (int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))
    assert box[0] >= 0 and box[1] >= 0 and box[2] <= src.width and box[3] <= src.height, box
    p = src.crop(box).resize((W, H), Image.LANCZOS)
    p = ImageEnhance.Brightness(p).enhance(1.08)
    p.save(OUT + "pumice-raft.jpg", quality=90)
    s = W / w
    print("pumice-raft.jpg", box, "raft at", [round((850 - box[0]) * s), round((880 - box[1]) * s)])


def heightfield(out_json, lo0=159.74, lo1=160.12, la0=-18.97, la1=-19.31, n=161):
    """GEBCO depths on a regular lon/lat grid for the 3D diorama (src/carousel/sandy-island-3d.tsx)."""
    E, x0, y0, nt = stitch(10, lo0, lo1, la0, la1)
    meta = {"n": nt, "x0": x0, "y0": y0}
    los = np.linspace(lo0, lo1, n)
    las = np.linspace(la0, la1, n)
    g = []
    for la in las:
        row = []
        for lo in los:
            x, y = proj(meta, lo, la)
            row.append(int(round(float(E[int(y), int(x)]))))
        g.append(row)
    km_x = (lo1 - lo0) * 111.32 * math.cos(math.radians((la0 + la1) / 2))
    km_z = (la0 - la1) * 110.57
    json.dump({"source": "GEBCO 2026 Grid (public domain), sampled by tools/sandy_island_maps.py", "lon": [lo0, lo1], "lat": [la0, la1],
               "km": [round(km_x, 2), round(km_z, 2)], "island": {"lon": SANDY[0], "lat": SANDY[1], "km": [5, 25]}, "depth_m": g},
              open(out_json, "w"), separators=(",", ":"))
    a = np.array(g)
    print("heightfield", out_json, a.shape, a.min(), a.max(), "km", km_x, km_z)
