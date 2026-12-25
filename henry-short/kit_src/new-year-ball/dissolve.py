"""Cross-fade two rendered frame folders into one: dissolve.py ON OFF OUT [start end] (seconds, 30 fps)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

A, B, O = map(Path, sys.argv[1:4])
t0, t1 = map(float, sys.argv[4:6] or (2.4, 3.0))
O.mkdir(parents=True, exist_ok=True)
for p in sorted({q.name: q for d in (A, B) for q in d.glob("????.png")}.values(), key=lambda q: q.name):
    u = min(1.0, max(0.0, (int(p.stem) / 30 - t0) / (t1 - t0)))
    u = u * u * (3 - 2 * u)
    f = [np.asarray(Image.open(d / p.name).convert("RGB"), float) for d, w in ((A, 1 - u), (B, u)) if w > 0]
    Image.fromarray(np.uint8(np.round(f[0] if len(f) == 1 else f[0] * (1 - u) + f[1] * u))).save(O / p.name)
n = len(list(O.glob("????.png")))
(O / "DONE").write_text(str(n))
print(n, "frames")
