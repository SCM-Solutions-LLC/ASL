"""Grade raw renders (soft bloom, vignette, fine grain).
  finish.py RAWDIR            stills a.jpg..k.jpg -> stills/ and contact_sheet.jpg
  finish.py --one IN OUT [night]
  finish.py --clip FRAMESDIR OUT.mp4 [night] [lift]    30 fps H.264; lift opens the shadows for phones"""
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter
K = Path(__file__).parent
_y, _x = np.mgrid[-1:1:1920j, -1:1:1080j]
VIG = (1 - 0.20 * np.clip((_x * _x + _y * _y) / 2, 0, 1) ** 1.3)[..., None].astype(np.float32)


def _gauss(n, r):
    d = np.arange(n, dtype=np.float32)
    k = np.exp(-0.5 * ((d[:, None] - d[None]) / r) ** 2)
    return k / k.sum(1).max()


def blur(a, r):
    q = 4 if r < 40 else 8  # blur a reduced copy in float (8-bit steps show as boxes in dark sky), then enlarge
    s = np.clip(a, 0, 1).reshape(1920 // q, q, 1080 // q, q, 3).mean((1, 3))
    gy, gx = GAUSS.setdefault((r, q), (_gauss(1920 // q, r / q), _gauss(1080 // q, r / q)))
    s = np.einsum("yj,jkc,xk->yxc", gy, s, gx, optimize=True)
    return np.stack([np.asarray(Image.fromarray(s[..., c].astype(np.float32)).resize((1080, 1920), Image.BICUBIC)) for c in range(3)], -1)


GAUSS = {}


def grade(im, night=False, seed=1, gamma=1.0):
    a = np.asarray(im.convert("RGB"), np.float32) / 255
    assert a.shape == (1920, 1080, 3), a.shape
    a = a ** gamma
    b = blur((a - 0.72) / 0.28, 26) * 0.22
    if night:  # the bare bulbs flare: a tight halo and a wide warm one, from near-white pixels only
        hot = (a.min(2, keepdims=True) > 0.92) * np.ones(3, np.float32)
        b = 1 - (1 - b) * (1 - np.clip(blur(hot, 14) * (1.5, 1.0, 0.5), 0, 0.9)) * (1 - np.clip(blur(hot, 64) * 9.0 * np.array((1.0, 0.58, 0.24)), 0, 0.6))
    a = (1 - (1 - a) * (1 - b)) * VIG
    a = a + np.random.default_rng(seed).normal(0, 0.007, a.shape[:2])[..., None]
    return (np.clip(a, 0, 1) * 255).astype("uint8")


def clip(src, dst, night, gamma):
    fs = sorted(Path(src).glob("[0-9][0-9][0-9][0-9].png"))
    n = int((Path(src) / "DONE").read_text())
    assert len(fs) == n, f"{len(fs)} of {n} frames"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "30M", "-bufsize", "30M", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-movflags", "+faststart", "-an", str(dst)], stdin=subprocess.PIPE)
    for i, f in enumerate(fs):
        p.stdin.write(grade(Image.open(f), night, i, gamma).tobytes())
    p.stdin.close()
    assert p.wait() == 0
    print(dst, n, "frames", round(Path(dst).stat().st_size / 1e6, 1), "MB")


def stills(raw):
    out, ims = K / "stills", []
    out.mkdir(exist_ok=True)
    for f in sorted(raw.glob("?.jpg")):
        im = Image.fromarray(grade(Image.open(f)))
        im.save(out / f.name, quality=92)
        ims.append(im)
    w, h, g = 480, 853, 12
    s = Image.new("RGB", (4 * (w + g) + g, 3 * (h + g) + g), (18, 18, 20))
    for i, im in enumerate(ims):
        s.paste(im.resize((w, h), Image.LANCZOS), (g + i % 4 * (w + g), g + i // 4 * (h + g)))
    s.save(K / "contact_sheet.jpg", quality=90)
    print(len(ims), "stills")


if __name__ == "__main__":
    v = sys.argv[1:]
    night = "night" in v
    if v[0] == "--clip":
        clip(v[1], v[2], night, 0.84 if "lift" in v else 1.0)
    elif v[0] == "--one":
        Image.fromarray(grade(Image.open(v[1]), night)).save(v[2], quality=92)
    else:
        stills(Path(v[0]))
