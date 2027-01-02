"""Subtitles from the measured word times, about 46 letters a line.   python3 srt.py <out.srt>"""
import json, sys
from pathlib import Path
W = json.loads((Path(__file__).parent / "timing.json").read_text())["words"]; rows, cur, mark = [], [], 0
for a, b in zip(W, W[1:] + [None]):     # a sentence at a time, cut into even pieces
    cur.append(a)
    if b and b["l"] == a["l"] and a["t"][-1] not in ".?!": continue
    size = len(" ".join(x["t"] for x in cur)); n = -(-size // 46); row, done = [], 0
    for x in cur:
        row.append(x); done += len(x["t"]) + 1
        if done >= size * (len(rows) - mark + 1) / n - (3 if x["t"][-1] == "," else 0): rows.append(row); row = []
    if row: rows.append(row)
    cur, mark = [], len(rows)
ts = lambda s: f"{int(s // 3600):02d}:{int(s // 60 % 60):02d}:{int(s % 60):02d},{int(s * 1000 % 1000):03d}"
out = [(r[0]["s"], min(r[-1]["e"] + .35, rows[i + 1][0]["s"] - .02 if i + 1 < len(rows) else 1e9), " ".join(x["t"] for x in r)) for i, r in enumerate(rows)]
Path(sys.argv[1]).write_text("\n".join(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{t}\n" for i, (a, b, t) in enumerate(out)))
