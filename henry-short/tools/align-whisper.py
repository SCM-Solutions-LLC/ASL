"""Replace the estimated word timings of a Qwen/Kokoro read with measured ones.

tools/tts.py measures where each sentence starts and ends, then spreads the words across it by
length, which can be up to a second out inside a long sentence. This listens to the same WAV with
faster-whisper and moves each word to where it is heard; words whisper writes differently
("the Thirteenth" / "XIII") are spread between their neighbours. The script's own words are kept.

  .venv-qwen/bin/python -I tools/align-whisper.py <slug>     # needs: uv pip install -p .venv-qwen/bin/python faster-whisper
"""
import json
import re
import sys
from difflib import SequenceMatcher
from pathlib import Path

import librosa
from faster_whisper import WhisperModel


def clean(t):
    return re.sub(r"[^a-z0-9]", "", t.lower())


slug = sys.argv[1]
out = Path(f"src/generated/{slug}.alignment.json")
doc = json.loads(out.read_text())
words = doc["words"]
audio, _ = librosa.load(f"public/vo/{slug}.wav", sr=16000)
segs, _ = WhisperModel("base.en", device="cpu", compute_type="int8").transcribe(audio, word_timestamps=True)
heard = [(clean(w.word), float(w.start), float(w.end)) for s in segs for w in s.words]

got = {}
for m in SequenceMatcher(None, [clean(w["text"]) for w in words], [h[0] for h in heard], autojunk=False).get_matching_blocks():
    for k in range(m.size):
        got[m.a + k] = heard[m.b + k][1:]
i = 0
while i < len(words):
    if i in got:
        words[i]["start"], words[i]["end"] = (round(x, 3) for x in got[i])
        i += 1
        continue
    j = i
    while j < len(words) and j not in got:
        j += 1
    a = words[i - 1]["end"] if i else 0.0
    b = got[j][0] if j < len(words) else words[-1]["end"]
    size = [len(clean(w["text"])) + 1 for w in words[i:j]]
    t = a
    for w, s in zip(words[i:j], size):
        w["start"] = round(t, 3)
        t += (b - a) * s / sum(size)
        w["end"] = round(t, 3)
    i = j
if "align-whisper" not in doc["generated_by"]:
    doc["generated_by"] += " + tools/align-whisper.py"
out.write_text(json.dumps(doc, indent=1) + "\n")
print(f"{len(got)} of {len(words)} words measured")
