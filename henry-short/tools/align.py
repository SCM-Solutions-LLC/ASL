"""Turn a script and a VO render into the word timings the edit keys its beats to.

Timings are absolute against one specific render of the VO, so they are generated and never
hand-edited: regenerate the VO and these must be regenerated too, or every beat drifts. The
output records the VO's SHA-256 so `npm run lint` can refuse an edit built on stale timings.

Run (from the project root):
  npm run align -- saturn-rings --recording ~/Downloads/take.m4a      # the owner's own read, timed locally
  python3 -I tools/align.py anne-of-cleves --align                    # align via the ElevenLabs API
  python3 -I tools/align.py anne-of-cleves --from-words response.json # convert a saved response instead

--recording converts a phone recording into public/vo/<slug>.wav (mono, loudness-normalised) and
times it with Whisper run locally through transformers (openai/whisper-small.en, MIT licence,
downloaded from huggingface.co on first use). Whisper's words are mapped onto the script's own
words, so the captions show the script exactly; a read that strays from the script is refused.

A short's files are found by its slug: script/<slug>.txt, public/vo/<slug>.wav, and the timings
are written to src/generated/<slug>.alignment.json.
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

def paths(slug):
    return Path(f"script/{slug}.txt"), Path(f"public/vo/{slug}.wav"), Path(f"src/generated/{slug}.alignment.json")

# GA endpoint. The commercial licence on paid plans carves out Beta Services, so the VO itself
# must come from a GA model too — see docs/vo-licensing.md.
API = "https://api.elevenlabs.io/v1/forced-alignment"


def clean(token):
    return re.sub(r"[^a-z0-9']", "", token.lower())


def tokens(text):
    return [t for t in (clean(w) for w in text.split()) if t]


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def convert_recording(src, wav):
    """Phone audio (m4a, mov, wav...) to the mono WAV the edit plays, at a broadcast-ish loudness."""
    import subprocess

    wav.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(src), "-vn", "-ac", "1", "-ar", "48000",
                    "-af", "highpass=f=70,loudnorm=I=-16:TP=-1.5:LRA=11", str(wav)], check=True)


def map_onto_script(heard, text, min_match=0.85):
    """Give each script word a time from the words Whisper heard.

    heard: [(cleaned word, start, end)]. Words that match get Whisper's times; the rest (numbers
    Whisper wrote as digits, say) are spread evenly between their matched neighbours. Fewer than
    `min_match` of the script's words heard means a different read, so it refuses.
    """
    import difflib

    script_words = text.split()
    want = [clean(w) for w in script_words]
    got = [h[0] for h in heard]
    times = [None] * len(want)
    sm = difflib.SequenceMatcher(a=want, b=got, autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[a + k] = (heard[b + k][1], heard[b + k][2])
    matched = sum(t is not None for t in times) / max(1, len(want))
    if matched < min_match:
        sys.exit(f"Only {matched:.0%} of the script's words were heard in the recording; re-record it, or fix the script to what was said.")
    # Fill gaps by spreading them between the matched neighbours.
    i = 0
    while i < len(times):
        if times[i] is not None:
            i += 1
            continue
        j = i
        while j < len(times) and times[j] is None:
            j += 1
        lo = times[i - 1][1] if i > 0 else 0.0
        hi = times[j][0] if j < len(times) else (heard[-1][2] if heard else lo)
        step = max(0.0, hi - lo) / (j - i)
        for k in range(i, j):
            times[k] = (lo + step * (k - i), lo + step * (k - i + 1))
        i = j
    return [{"text": w, "start": round(t[0], 3), "end": round(t[1], 3)} for w, t in zip(script_words, times) if clean(w)]


def align_locally(audio, text):
    from transformers import pipeline

    asr = pipeline("automatic-speech-recognition", model="openai/whisper-small.en", chunk_length_s=30)
    out = asr(str(audio), return_timestamps="word")
    heard = [(clean(c["text"]), float(c["timestamp"][0]), float(c["timestamp"][1] or c["timestamp"][0]))
             for c in out["chunks"] if clean(c["text"])]
    return map_onto_script(heard, text)


def align_via_api(audio, text):
    """Forced-alignment: the script is given, so the API only has to place it in time."""
    import requests

    key = os.environ.get("ELEVENLABS_API_KEY")
    if not key:
        sys.exit("ELEVENLABS_API_KEY is not set. Export it, or pass --from-words with a saved response.")
    with audio.open("rb") as f:
        r = requests.post(API, headers={"xi-api-key": key}, files={"file": (audio.name, f)}, data={"text": text}, timeout=300)
    if not r.ok:
        sys.exit(f"{API} returned {r.status_code}: {r.text[:400]}")
    return r.json()


def words_from(payload):
    """Accept either a forced-alignment or a speech-to-text response; keep only spoken words."""
    words = payload["words"] if isinstance(payload, dict) else payload
    return [
        {"text": w["text"], "start": round(float(w["start"]), 3), "end": round(float(w["end"]), 3)}
        for w in words
        if w.get("type", "word") == "word" and clean(w["text"])
    ]


def check_against_script(words, text, script):
    """A VO read from a different script would silently move every beat; fail loudly instead."""
    got, want = [clean(w["text"]) for w in words], tokens(text)
    if got == want:
        return
    first = next((i for i, (a, b) in enumerate(zip(got, want)) if a != b), min(len(got), len(want)))
    sys.exit(
        f"The timings do not match {script}: {len(got)} words aligned, {len(want)} in the script, "
        f"first difference at word {first + 1} ({got[first:first + 4]} vs {want[first:first + 4]}). "
        "Update the script to what was actually spoken, or re-align the right audio."
    )


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("slug", help="the short's slug, e.g. anne-of-cleves")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--align", action="store_true", help="align the VO through the ElevenLabs API")
    src.add_argument("--from-words", type=Path, metavar="FILE", help="use a saved alignment/STT response")
    src.add_argument("--recording", type=Path, metavar="FILE", help="the owner's own read: convert it and time it locally")
    args = p.parse_args()

    script, audio, out = paths(args.slug)
    # Only the spoken part: the SOURCES block below "---" is for review, not for the voice.
    text = script.read_text().split("\n---\n")[0]
    if args.recording:
        convert_recording(args.recording.expanduser(), audio)
        words = align_locally(audio, text)
    else:
        payload = align_via_api(audio, text) if args.align else json.loads(args.from_words.read_text())
        words = words_from(payload)
    check_against_script(words, text, script)

    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {
                "generated_by": "tools/align.py",
                "script": str(script),
                "audio": str(audio),
                "sha256": sha256(audio),
                "words": words,
            },
            indent=1,
        )
        + "\n"
    )
    print(f"{out}: {len(words)} words, {words[-1]['end']:.2f}s, {audio} sha256 {sha256(audio)[:12]}")


if __name__ == "__main__":
    main()
