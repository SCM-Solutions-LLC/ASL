"""Draws the two yellow tags of the accelerator-head short next to build.py: the name plate and the size of the beam."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "public/fonts"
for name, text, size in (("name", "ANATOLI BUGORSKI", 74), ("size", "2 × 3 mm", 88)):
    f = ImageFont.truetype(str(next(FONTS.rglob("Inter*lack*.[to]tf"), None) or next(FONTS.rglob("Inter*.[to]tf"))), size)
    a, b, c, d = f.getbbox(text)
    im = Image.new("RGBA", (c - a + 76, d - b + 56), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14, fill="#F9D23C")
    dr.text((38 - a, 28 - b), text, font=f, fill="#121212")
    im.save(HERE / f"tag-{name}.png")
