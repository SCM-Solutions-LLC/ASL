"""Makes the quiet sound effects from numpy, places them on the film's clock and mixes them with the narration and music.
python3 kit_src/sunken-ship-survivor/sound.py <out.wav>      (run in henry-short/)"""
import json, subprocess, sys, tempfile
from pathlib import Path
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfilt
SR = 48000; K = Path(__file__).parent; TM = json.loads((K / "timing.json").read_text()); END = TM["end"]; N = int(END * SR)
S = lambda i, o=0: TM["s"][i] + o
def w(i, word, n=0):
    return [x for x in TM["words"] if x["l"] == i and x["t"].lower().strip(",.!?'").startswith(word)][n]["s"]
rng = np.random.default_rng(7)
def band(n, lo, hi, order=2):
    x = sosfilt(butter(order, [lo, hi], "band", fs=SR, output="sos"), rng.standard_normal(n + 4000))[4000:]; return x / x.std() * .1
def fade(x, a, b):
    n = len(x); e = np.ones(n); a, b = min(n, int(a * SR)), min(n, int(b * SR)); e[:a] = np.linspace(0, 1, a) ** 2
    if b: e[-b:] *= np.linspace(1, 0, b) ** 2
    return x * e
def wander(n, rate, lo, hi):   # a slow random level
    k = max(4, int(n / SR * rate) + 3); return np.interp(np.arange(n) / SR * rate, np.arange(k), rng.uniform(lo, hi, k))
L = lambda d: int(d * SR)
def deep(d): n = L(d); return fade(band(n, 35, 120) * wander(n, .7, .5, 1) + .25 * band(n, 150, 420) * wander(n, .9, .2, 1), .6, .6)
def storm(d): n = L(d); return fade(band(n, 300, 4500, 1) * wander(n, 1.2, .35, 1) + .9 * band(n, 40, 200) * wander(n, .8, .4, 1), .15, .5)
def rush(d, a=.1, b=.8): n = L(d); return fade(band(n, 250, 2600, 1) * wander(n, 6, .6, 1) + .7 * band(n, 60, 250), a, b)
def gurgle(d): n = L(d); return fade(band(n, 220, 850) * wander(n, 16, .05, 1) ** 1.5, .15, .5)
def boom(d=1.6, f=46): n = L(d); t = np.arange(n) / SR; return fade((np.sin(2 * np.pi * (f * t + 14 * (1 - np.exp(-t * 9)) / 9)) * .35 + band(n, 40, 160) * 1.6) * np.exp(-t * 3.2), .006, .2)
def thump(d=.35): n = L(d); t = np.arange(n) / SR; return fade((band(n, 70, 500) * 2 + np.sin(2 * np.pi * 85 * t) * .2) * np.exp(-t * 16), .003, .05)
def fizz(d): n = L(d); return fade(band(n, 3000, 9000) * wander(n, 24, .2, 1), .12, .6)
def groan(d): n = L(d); t = np.arange(n) / SR; return fade((np.sin(2 * np.pi * np.cumsum(58 + 9 * np.sin(t * 1.7) + 4 * np.sin(t * 4.1)) / SR) * .12 + band(n, 90, 260) * .8) * wander(n, 2.5, .3, 1), .5, .7)
def breath(d): n = L(d); return fade(band(n, 500, 2200), d * .45, d * .5)
st, cap, snk, bath = S(4, -.1), w(4, "when"), S(5, -.1), S(6, -.1); fx = [
    (0, deep(st + .3), .50), (.5, gurgle(1.6), .22), (w(1, "grabs") - .04, thump(), .55), (w(1, "grabs"), gurgle(1.1), .40), (S(2, .3), gurgle(1.4), .14),
    (st, storm(snk - st + .2), .30), (cap + .4, boom(2.4, 38), .55), (cap + .5, rush(2.6, .5, 1), .30), (snk, deep(bath - snk + .2), .75), (snk + .2, groan(3.2), .45), (w(5, "seabed") - .05, boom(2.0, 34), .60),
    (bath, rush(w(6, "but") - bath + .6, .05, 1.4), .30), (bath, deep(S(12) - bath), .35), (S(8, .6), breath(1.1), .12), (S(9, .2), breath(1.3), .12),
    (S(11, 1.2), thump(), .16), (S(11, 2.1), thump(), .14), (w(11, "then") + 1.3, thump(.12), .10),
    (S(12), deep(S(14) - S(12)), .60), (w(12, "he", 1), gurgle(2.2), .26), (S(13, .4), gurgle(1.4), .16), (S(14, -.12), rush(.9, .02, .7), .30), (S(14), deep(S(17) - S(14)), .35),
    (S(16, .4), deep(4), .40), (w(17, "like"), fizz(1.9), .16), (S(18, -.1), deep(w(18, "then") - S(18) + .3), .55), (S(18), groan(2.4), .28),
    (S(19, -.1), storm(S(21) - S(19)), .07), (S(21, -.1), deep(END - S(21)), .40), (S(21, .4), gurgle(1.8), .16)]
mix = np.zeros(N + SR * 6)
for t, x, v in fx: i = int(t * SR); mix[i:i + len(x)] += x * v
mix = mix[:N]
tmp = Path(tempfile.mkdtemp()); sf.write(tmp / "fx.wav", np.stack([mix, mix], 1), SR)
f = (f"[0:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{END},asplit[vo][key];[1:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{END},volume=0.85,afade=t=in:d=1,afade=t=out:st={END - 1.6}:d=1.6[bed];"
     f"[bed][key]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[low];[2:a]volume=0.8,afade=t=out:st={END - 1}:d=1[fx];[vo][low][fx]amix=inputs=3:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", "public/vo/sunken-ship-survivor.wav", "-i", "public/music/discovery.mp3", "-i", str(tmp / "fx.wav"), "-filter_complex", f, "-map", "[a]", "-c:a", "pcm_s16le", sys.argv[1]], check=True)
print("mixed", round(END, 2), "s")
