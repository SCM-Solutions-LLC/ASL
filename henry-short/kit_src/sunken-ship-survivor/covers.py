"""Draws the two covers from stills of the grab.   python covers.py <tall still 1080x1920> <wide still, 16:9> <out dir>"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
FONT = str(Path(__file__).resolve().parents[2] / "public/fonts/Inter-Black.otf"); out = Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
def cover(im, lines, size, top, name):
    w, d, f = im.width, ImageDraw.Draw(im), ImageFont.truetype(FONT, size); y0, y1 = f.getbbox("H")[1], f.getbbox("H")[3]; pad = round(size * .28)
    for text in lines:
        tw = d.textlength(text, font=f); x = (w - tw) / 2
        d.rounded_rectangle((x - pad * 1.3, top, x + tw + pad * 1.3, top + y1 - y0 + 2 * pad), 14, fill="#F9D23C"); d.text((x, top + pad - y0), text, font=f, fill="#121212"); top += y1 - y0 + 2 * pad + round(size * .12)
    im.save(out / name, quality=92)
tall, wide = Image.open(sys.argv[1]).convert("RGB"), Image.open(sys.argv[2]).convert("RGB"); W, H = wide.size
wide = wide.crop((round(.385 * W), round(.23 * H), round(.885 * W), round(.73 * H))).resize((1280, 720), Image.LANCZOS)
tall = tall.crop((64, 230, 928, 1766)).resize((1080, 1920), Image.LANCZOS)
cover(tall, ("THE HAND", "GRABBED BACK"), 106, 250, "sunken-ship-survivor-v2-cover-1080x1920.jpg"); cover(wide, ("THE HAND GRABBED BACK",), 82, 40, "sunken-ship-survivor-v2-youtube-1280x720.jpg")
