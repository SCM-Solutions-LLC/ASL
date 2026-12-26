"""Finishes the covers of the accelerator-head short: makes the beam glow and adds the yellow headline.

python edit/covers.py VERTICAL_STILL WIDE_STILL OUT_DIR
Stills: scenes.py --shot cover --at 0 --pct 100 --samples 24 --out FILE [--size 1280 720]
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

FONTS = Path(__file__).resolve().parents[3] / "public/fonts"
FONT = str(next(FONTS.rglob("Inter*lack*.[to]tf"), None) or next(FONTS.rglob("Inter*.[to]tf")))
tall, wide, out = sys.argv[1], sys.argv[2], Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)


def cover(src, beam, half, lines, size, top, name):
    im = Image.open(src).convert("RGB")
    w, h = im.size
    x0, x1, y = beam[0] * w, beam[1] * w, beam[2] * h
    for blur, colour, grow in ((half * 5, (255, 110, 30), 2.6), (half * 1.6, (255, 170, 80), 1.5), (half * 0.35, (255, 245, 215), 0.8)):
        glow = Image.new("RGB", im.size)
        g = half * grow
        ImageDraw.Draw(glow).polygon([(x0, y), (x0 + 3 * half, y - g), (x1, y - g), (x1, y + g), (x0 + 3 * half, y + g)], fill=colour)
        im = ImageChops.screen(im, glow.filter(ImageFilter.GaussianBlur(blur)))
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


cover(tall, (0.675, 0.88, 0.497), 13, ("HE PUT HIS HEAD", "IN A PARTICLE", "ACCELERATOR"), 104, 220, "accelerator-head-cover-1080x1920.jpg")
cover(wide, (0.645, 0.752, 0.533), 13, ("HE PUT HIS HEAD IN A", "PARTICLE ACCELERATOR"), 70, 24, "accelerator-head-youtube-1280x720.jpg")
