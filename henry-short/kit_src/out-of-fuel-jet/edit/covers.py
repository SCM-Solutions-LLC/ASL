"""Finishes the covers of the out-of-fuel-jet short: adds the yellow headline.

python edit/covers.py VERTICAL_STILL WIDE_STILL OUT_DIR
Stills: scenes.py --shot cover --at 0 --pct 100 --samples 24 --out FILE [--size 1280 720]
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONTS = Path(__file__).resolve().parents[3] / "public/fonts"
FONT = str(next(FONTS.rglob("Inter*lack*.[to]tf"), None) or next(FONTS.rglob("Inter*.[to]tf")))
tall, wide, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)


def cover(src, lines, size, top, name):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    asc = -f.getbbox("H")[1]
    cap = f.getbbox("H")[3] + asc
    pad = round(size * 0.28)
    for text in lines:
        tw = d.textlength(text, font=f)
        x = (w - tw) / 2
        d.rounded_rectangle((x - pad * 1.3, top, x + tw + pad * 1.3, top + cap + 2 * pad), 14, fill="#F9D23C")
        d.text((x, top + pad + asc), text, font=f, fill="#121212")
        top += cap + 2 * pad + round(size * 0.12)
    im.save(out / name, quality=92)


cover(tall, ("THEY CHECKED", "THE FUEL TWICE"), 112, 250, "out-of-fuel-jet-cover-1080x1920.jpg")
cover(wide, ("THEY CHECKED THE FUEL TWICE",), 70, 34, "out-of-fuel-jet-youtube-1280x720.jpg")
