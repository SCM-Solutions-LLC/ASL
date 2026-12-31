"""Draws the yellow tags of the out-of-fuel-jet short next to build.py: the name plate, the date, three places and the weights of a litre of fuel."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
FONTS = HERE.parents[2] / "public/fonts"
TAGS = (("date", "JULY 23, 1983", 66), ("mars", "MARS, SEPTEMBER 1999", 62), ("dec1998", "DECEMBER 1998", 66), ("plan", "THE PLAN: 140 MILES", 56), ("real", "WHAT HAPPENED: 35 MILES", 56), ("name", "CAPTAIN ROBERT PEARSON", 62), ("winnipeg", "WINNIPEG", 60), ("gimli", "GIMLI", 60), ("litre", "1 LITRE OF JET FUEL", 68), ("pounds", "1.77 POUNDS", 54), ("kilograms", "0.8 KILOGRAMS", 54))
for name, text, size in TAGS:
    f = ImageFont.truetype(str(next(FONTS.rglob("Inter*lack*.[to]tf"), None) or next(FONTS.rglob("Inter*.[to]tf"))), size)
    a, b, c, d = f.getbbox(text)
    im = Image.new("RGBA", (c - a + 76, d - b + 56), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    dr.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14, fill="#F9D23C")
    dr.text((38 - a, 28 - b), text, font=f, fill="#121212")
    im.save(HERE / f"tag-{name}.png")
