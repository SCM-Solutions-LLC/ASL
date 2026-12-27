"""Adds the yellow headline to the clay cover stills: python kit/covers.py OUT_DIR"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "public/fonts"
FONT = str(next(FONTS.rglob("Inter*lack*.[to]tf"), None) or next(FONTS.rglob("Inter*.[to]tf")))
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)


def cover(src, lines, size, top, name):
    im = ImageEnhance.Brightness(Image.open(HERE / src).convert("RGB")).enhance(1.12)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(FONT, size)
    asc = -f.getbbox("H")[1]
    cap = f.getbbox("H")[3] + asc
    pad = round(size * 0.28)
    for text in lines:
        tw = d.textlength(text, font=f)
        x = (im.width - tw) / 2
        d.rounded_rectangle((x - pad * 1.3, top, x + tw + pad * 1.3, top + cap + 2 * pad), 14, fill="#F9D23C")
        d.text((x, top + pad + asc), text, font=f, fill="#121212")
        top += cap + 2 * pad + round(size * 0.12)
    im.save(out / name, quality=92)


cover("cover-tall.png", ("HE BEGGED TO", "BE INFECTED"), 120, 165, "carrion-cover-1080x1920.jpg")
cover("cover-wide.png", ("HE BEGGED TO BE INFECTED",), 74, 24, "carrion-youtube-1280x720.jpg")
