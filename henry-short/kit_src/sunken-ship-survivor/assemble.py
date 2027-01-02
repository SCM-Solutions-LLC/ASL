"""Joins the chosen takes into the narration, levels them, and measures where each word falls.
.venv-qwen/bin/python kit_src/sunken-ship-survivor/assemble.py <take dir> <kit dir>
Writes public/vo/<slug>.wav, src/generated/<slug>.alignment.json and <kit dir>/timing.json (the film's clock)."""
import hashlib, json, re, sys
from difflib import SequenceMatcher
from pathlib import Path
import librosa, numpy as np, soundfile as sf
from faster_whisper import WhisperModel
SLUG, SR, takes, kit = "sunken-ship-survivor", 24000, Path(sys.argv[1]), Path(sys.argv[2])
SEED = {0: 2, 2: 2, 4: 2}            # line: seed, where the first take was not the best one
GAP = {1: .75, 3: .8, 7: .7, 10: .65, 12: .6, 13: .8, 14: .8, 18: .7, 19: .9, 20: .6, 21: .9}  # seconds of quiet after a line; .5 elsewhere
lines = Path(f"script/{SLUG}.txt").read_text().split("\n---\n")[0].strip().split("\n")
clean = lambda t: re.sub(r"[^a-z0-9]", "", t.lower())
NUM = {"60": "sixty", "79": "seventynine", "12": "twelve", "10": "ten", "100": "hundred", "kenna": "okene", "okenna": "okene", "okine": "okene", "okane": "okene", "okeney": "okene", "okenay": "okene"}
asr = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=3)
audio, t, s0, e0, words, got = [np.zeros(int(.12 * SR), np.float32)], .12, [], [], [], 0
for i, line in enumerate(lines):
    a = np.load(takes / f"{i:02d}-s{SEED.get(i, 1)}.npy")
    env = np.sqrt(np.convolve(a ** 2, np.ones(480) / 480, "same")); loud = np.flatnonzero(env > .008)
    a = a[max(0, loud[0] - 900): loud[-1] + 2400].copy(); n = 240
    a[:n] *= np.linspace(0, 1, n); a[-1200:] *= np.linspace(1, 0, 1200)
    a *= np.clip(.095 / np.sqrt((a[np.abs(a) > .01] ** 2).mean()) * .75 + .25, .7, 1.6) if i not in (14,) else 1
    d = len(a) / SR; ws = [dict(l=i, t=x) for x in line.split()]
    seg, _ = asr.transcribe(librosa.resample(np.pad(a, 4800), orig_sr=SR, target_sr=16000), word_timestamps=True)
    hs = [(NUM.get(clean(p), clean(p)), max(0, w.start - .2), min(d, w.end - .2)) for g in seg for w in g.words for p in w.word.split("-") if clean(p)]
    at = {}
    for m in SequenceMatcher(None, [clean(w["t"]) for w in ws], [h[0] for h in hs], autojunk=False).get_matching_blocks():
        for k in range(m.size): at[m.a + k] = hs[m.b + k][1:]
    got += len(at); k = 0
    while k < len(ws):
        if k in at: ws[k]["s"], ws[k]["e"] = at[k]; k += 1; continue
        j = k
        while j < len(ws) and j not in at: j += 1
        a0 = ws[k - 1]["e"] if k else .03; b0 = at[j][0] if j < len(ws) else d - .1; c = [len(clean(w["t"])) + 1 for w in ws[k:j]]
        for w, z in zip(ws[k:j], c): w["s"] = a0; a0 += (b0 - (ws[k - 1]["e"] if k else .03)) * z / sum(c); w["e"] = a0
        k = j
    for k, w in enumerate(ws):  # a word heard with no length takes the quiet next to it
        if w["e"] - w["s"] < .05: w["s"] = max(ws[k - 1]["e"] if k else 0, w["s"] - .4); w["e"] = max(w["e"], w["s"] + .06)
    for w in ws: w["s"] = round(w["s"] + t, 3); w["e"] = round(w["e"] + t, 3)
    words += ws; s0.append(round(t + .03, 3)); e0.append(round(t + d - .1, 3))
    gap = GAP.get(i, .5) - .1; audio += [a, np.zeros(int(gap * SR), np.float32)]; t = sum(map(len, audio)) / SR
wav = np.concatenate(audio); wav = wav / np.abs(wav).max() * .89; out = Path(f"public/vo/{SLUG}.wav"); sf.write(out, wav, SR, subtype="PCM_16")
doc = dict(generated_by=f"kit_src/{SLUG}/assemble.py (Qwen3-TTS takes, word times measured with faster-whisper base.en)", script=f"script/{SLUG}.txt", audio=str(out), sha256=hashlib.sha256(out.read_bytes()).hexdigest(), words=[dict(text=w["t"], start=w["s"], end=w["e"]) for w in words])
Path(f"src/generated/{SLUG}.alignment.json").write_text(json.dumps(doc, indent=1) + "\n")
end = round(round((e0[-1] + 3.1) * 30) / 30, 4)
for f in (kit / "timing.json", Path(__file__).parent / "timing.json"): f.write_text(json.dumps(dict(s=s0, e=e0, words=words, end=end)))
print(f"{got} of {len(words)} words measured; speech ends {e0[-1]:.2f}, film ends {end:.2f}"); print([w for w in words if w["l"] in (1, 7)])
