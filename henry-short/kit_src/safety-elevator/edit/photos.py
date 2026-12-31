"""Slow pushes in on the two real OTIS photos:  python photos.py FRAMES_FOLDER   Writes photo1/ and photo2/ as numbered 1080x1920 frames."""
import sys
from pathlib import Path

from PIL import Image

KIT = Path(__file__).resolve().parents[3] / "public/kit/otis"
# file, seconds, first and last window (left, top, width) as parts of the picture's width; the windows are 9:16
SHOTS = {"photo1": ("plate.jpg", 2.6, (0.0, 0.0, 1.0), (0.17, 0.02, 0.68)), "photo2": ("display.jpg", 2.6, (0.0, 0.0, 1.0), (0.19, 0.60, 0.58))}

for name, (file, secs, a, b) in SHOTS.items():
    im = Image.open(KIT / file).convert("RGB")
    out = Path(sys.argv[1]) / name
    out.mkdir(parents=True, exist_ok=True)
    n = round(secs * 30)
    for f in range(n):
        u = f / (n - 1)
        u = u * u * (3 - 2 * u)
        x, y, w = (im.width * (p + (q - p) * u) for p, q in zip(a, b))
        im.transform((1080, 1920), Image.EXTENT, (x, y, x + w, y + w * 16 / 9), Image.BICUBIC).save(out / f"{f:04d}.jpg", quality=95)
