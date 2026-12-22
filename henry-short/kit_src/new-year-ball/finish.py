"""Grade the raw renders (soft bloom, vignette, fine grain) and lay out the contact sheet: finish.py RAWDIR"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
K = Path(__file__).parent
raw, out = Path(sys.argv[1]), K / "stills"
out.mkdir(exist_ok=True)
ims = []
for f in sorted(raw.glob("?.jpg")):
    im = Image.open(f).convert("RGB")
    assert im.size == (1080, 1920), (f, im.size)
    a = np.asarray(im, np.float32) / 255
    hi = Image.fromarray((np.clip(a - 0.72, 0, 1) / 0.28 * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(26))
    a = 1 - (1 - a) * (1 - np.asarray(hi, np.float32) / 255 * 0.22)
    y, x = np.mgrid[-1:1:1920j, -1:1:1080j]
    a *= (1 - 0.20 * np.clip((x * x + y * y) / 2, 0, 1) ** 1.3)[..., None]
    a += np.random.default_rng(1).normal(0, 0.008, a.shape[:2])[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))
    im.save(out / f.name, quality=92)
    ims.append(im)
w, h, g = 480, 853, 12
s = Image.new("RGB", (4 * (w + g) + g, 3 * (h + g) + g), (18, 18, 20))
for i, im in enumerate(ims):
    s.paste(im.resize((w, h), Image.LANCZOS), (g + i % 4 * (w + g), g + i // 4 * (h + g)))
s.save(K / "contact_sheet.jpg", quality=90)
print(len(ims), "stills")
