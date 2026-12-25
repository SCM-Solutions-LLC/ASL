"""YouTube subtitles from the measured word times:  python srt.py > OUT.srt   At most 42 letters a line, broken at sentences and commas."""
import json
from pathlib import Path

W = json.loads((Path(__file__).resolve().parents[3] / "src/generated/safety-elevator.alignment.json").read_text())["words"]


def stamp(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


cues, cur = [], []
for w in W:
    if cur and len(" ".join(x["text"] for x in cur + [w])) > 42:
        cues.append(cur)
        cur = []
    cur.append(w)
    if w["text"][-1] in ".?!" or (w["text"][-1] == "," and len(" ".join(x["text"] for x in cur)) > 16):
        cues.append(cur)
        cur = []
for i, c in enumerate(cues):
    end = c[-1]["end"] + 0.25
    if i + 1 < len(cues):
        end = min(end, cues[i + 1][0]["start"])
    print(f"{i + 1}\n{stamp(c[0]['start'])} --> {stamp(end)}\n{' '.join(x['text'] for x in c)}\n")
