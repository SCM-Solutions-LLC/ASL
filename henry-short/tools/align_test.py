# .venv/bin/python -I tools/align_test.py — map_onto_script without Whisper or audio.
import sys
sys.path.insert(0, "tools")
from align import map_onto_script

text = "Saturn's rings shouldn't look this clean. They're ninety-five percent ice."
heard = [("saturn's", 0.0, 0.4), ("rings", 0.4, 0.7), ("shouldn't", 0.7, 1.0), ("look", 1.0, 1.2),
         ("this", 1.2, 1.4), ("clean", 1.4, 1.9), ("they're", 2.2, 2.5), ("95", 2.5, 3.1),
         ("percent", 3.1, 3.5), ("ice", 3.5, 3.9)]
w = map_onto_script(heard, text, min_match=0.8)
assert [x["text"] for x in w] == text.split(), w
assert w[5] == {"text": "clean.", "start": 1.4, "end": 1.9}
assert 2.5 <= w[7]["start"] < w[7]["end"] <= 3.1, w[7]  # "ninety-five" spread over the gap Whisper wrote as 95
try:
    map_onto_script(heard[:3], text)
    raise AssertionError("a read missing most words must be refused")
except SystemExit:
    pass
print("align_test: ok")
