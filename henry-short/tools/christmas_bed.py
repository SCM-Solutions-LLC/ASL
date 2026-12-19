"""Writes a light festive music bed for the Christmas shorts, synthesised here (a WAV file).

The tune is "Jingle Bells" (James Lord Pierpont, 1857; public domain). The arrangement and every
sound are made by this script from numpy (music box melody, soft pad, plucked bass, sleigh bells,
a small room reverb), so there is no recording to license. tools/music.sh levels it to -26 LUFS
and encodes public/music/christmas.mp3, like the other beds.

  .venv/bin/python -I tools/christmas_bed.py /tmp/christmas.wav
"""
import sys
import wave

import numpy as np

SR, BPM = 44100, 96
BEAT = 60 / BPM
rng = np.random.default_rng(1857)

# The refrain in G major: (note, beats). MIDI numbers: G5=79, A5=81, B5=83, C6=84, D6=86.
G, A, B, C, D = 79, 81, 83, 84, 86
L1 = [(B, 1), (B, 1), (B, 2), (B, 1), (B, 1), (B, 2), (B, 1), (D, 1), (G, 1.5), (A, 0.5), (B, 4)]
L2 = [(C, 1), (C, 1), (C, 1.5), (C, 0.5), (C, 1), (B, 1), (B, 1), (B, 0.5), (B, 0.5), (B, 1), (A, 1), (A, 1), (B, 1),
      (A, 2), (D, 2)]
L4 = L2[:9] + [(D, 1), (D, 1), (C, 1), (A, 1), (G, 4)]
MELODY = L1 + L2 + L1 + L4
# one chord per bar (root, third, fifth as MIDI, low octave)
Gc, Cc, D7, Am = (43, 47, 50), (48, 52, 55), (50, 54, 57), (45, 48, 52)
BARS = [Gc, Gc, Gc, Gc, Cc, Gc, Am, D7, Gc, Gc, Gc, Gc, Cc, Gc, D7, Gc]
PASSES = 3  # 3 x 16 bars x 4 beats at 96 bpm = 120 s, longer than any short: the bed never loops


def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1.0, t / attack) * np.exp(-t / decay)


def musicbox(m, dur):
    n = int((dur + 1.6) * SR)
    t = np.arange(n) / SR
    f = hz(m)
    tone = np.sin(2 * np.pi * f * t) + 0.35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.4) \
        + 0.12 * np.sin(2 * np.pi * 4.07 * f * t) * np.exp(-t / 0.15)
    return tone * env(n, 0.003, 0.9)


def pad(chord, dur):
    n = int((dur + 0.6) * SR)
    t = np.arange(n) / SR
    s = np.zeros(n)
    for m in chord:
        for det in (-0.12, 0.12):
            f = hz(m + 12) * (1 + det / 100)
            s += np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * 2 * f * t)
    shape = np.minimum(1.0, t / 0.35) * np.minimum(1.0, np.maximum(0.0, (dur + 0.6 - t) / 0.6))
    return s * shape / 8


def pluck(m, dur=0.6):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m - 12)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t)) * env(n, 0.004, 0.25)


def bells():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    s = rng.normal(0, 1, n) * np.exp(-t / 0.05)
    s = np.diff(s, prepend=0.0)  # tilt towards the highs
    for f in rng.uniform(5200, 9800, 6):
        s += 0.4 * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.3)) * np.exp(-t / 0.08)
    return s * 0.12


def add(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR)
    j = min(len(buf), i + len(x))
    buf[i:j, 0] += x[: j - i] * gain * (1 - pan) / 2
    buf[i:j, 1] += x[: j - i] * gain * (1 + pan) / 2


def main(out):
    bar_len = 4 * BEAT
    total = PASSES * len(BARS) * bar_len
    buf = np.zeros((int((total + 3) * SR), 2))
    for p in range(PASSES):
        t0 = p * len(BARS) * bar_len
        t = t0
        for m, beats in MELODY:
            add(buf, musicbox(m, beats * BEAT), t, 0.32 if p != 1 else 0.26, pan=-0.15)
            if p == 1:  # second pass: the tune doubled an octave down, softer; the pad carries more
                add(buf, musicbox(m - 12, beats * BEAT), t, 0.12, pan=0.2)
            t += beats * BEAT
        for b, chord in enumerate(BARS):
            tb = t0 + b * bar_len
            add(buf, pad(chord, bar_len), tb, 0.22 if p == 1 else 0.14, pan=0.1)
            for k in (0, 2):
                add(buf, pluck(chord[0] if k == 0 else chord[2]), tb + k * BEAT, 0.3, pan=0.05)
            for k in (1, 3):
                add(buf, bells(), tb + k * BEAT, 1.0 if p else 0.6, pan=0.35)
            add(buf, bells(), tb + 3.5 * BEAT, 0.5, pan=0.35)
    # a small warm room: convolve with a short decaying noise tail
    n = int(0.9 * SR)
    ir = rng.normal(0, 1, (n, 2)) * np.exp(-np.arange(n) / SR / 0.25)[:, None]
    ir /= np.sqrt((ir ** 2).sum(axis=0))
    size = 1 << (len(buf) + n).bit_length()  # FFT convolution: direct would take hours
    wet = np.stack([np.fft.irfft(np.fft.rfft(buf[:, c], size) * np.fft.rfft(ir[:, c], size), size)[: len(buf)]
                    for c in range(2)], axis=1)
    mix = buf + 0.28 * wet
    fade = int(2.5 * SR)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    mix /= np.abs(mix).max() * 1.12
    pcm = (mix * 32767).astype("<i2")
    with wave.open(out, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


if __name__ == "__main__":
    # self-check: every pass of the tune fills its 16 bars exactly
    assert sum(b for _, b in MELODY) == 4 * len(BARS), sum(b for _, b in MELODY)
    main(sys.argv[1])
