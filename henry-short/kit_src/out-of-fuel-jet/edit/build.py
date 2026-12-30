"""Cuts the clay shots to the narration and mixes the sound.
  .venv-qwen/bin/python kit_src/out-of-fuel-jet/edit/build.py --frames /tmp/pv --card /tmp/card --out /tmp/preview.mp4 [--size 540x960]
Each shot is a folder of numbered frames (scenes.py --clip 0 END). Times are seconds in public/vo/out-of-fuel-jet.wav."""
import argparse
import subprocess
import sys
from multiprocessing import Pool
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FPS = 30
# shot, start; each runs until the next one starts
CUTS = [("jet", 0), ("cabin", 4.15), ("sticks", 6.6), ("paper", 10.1), ("teaser", 12.5), ("cruise", 17.6), ("warn", 21.6), ("engines", 24.5), ("glide", 26.95), ("route", 29.2), ("turn", 31.4), ("divert", 33.0), ("final", 34.7),
        ("touch", 37.3), ("nose", 39.45), ("stop", 43.1), ("safe", 44.75), ("empty", 47.1), ("gauges", 50.65), ("litres", 54.16), ("scales", 56.36), ("balance", 58.83), ("half", 61.46), ("launch", 64.63), ("weather", 69.75),
        ("arrive", 71.85), ("behind", 76.35), ("signal", 78.45), ("silence", 81.6), ("approach", 84.75), ("low", 91.1), ("ahead", 93.3), ("thrust", 95.5), ("control", 99.3), ("programs", 103.18), ("weak", 107.85), ("both", 111.55), ("share", 115.5)]
CARD, END = 118.95, 121.65
# tag, from, to, centre x and y on a 1080 x 1920 picture (drawn by tags.py)
TAGS = [("date", 17.95, 21.4, 540, 330), ("winnipeg", 29.45, 31.35, 290, 1105), ("name", 31.65, 32.95, 540, 330), ("winnipeg", 33.05, 34.65, 290, 1105), ("gimli", 33.55, 34.65, 270, 500),
        ("litre", 56.46, 58.78, 540, 400), ("pounds", 57.06, 58.78, 285, 1360), ("kilograms", 57.36, 58.78, 795, 1360), ("dec1998", 67.1, 69.7, 540, 330), ("mars", 72.4, 76.3, 540, 230), ("plan", 86.55, 91.05, 540, 640), ("real", 89.95, 91.05, 540, 960)]
# sound, time, volume, playback rate
FX = [("rumble", 0.0, 0.10, 0.8), ("flick", 7.6, 0.10, 0.8), ("tap", 11.7, 0.08, 1.4), ("whoosh", 12.5, 0.12, 0.45), ("whoosh", 17.65, 0.10, 0.7), ("flick", 23.05, 0.20, 0.9), ("flick", 23.52, 0.16, 0.9), ("flick", 23.95, 0.16, 0.9), ("whoosh", 24.95, 0.20, 0.5), ("whoosh", 25.95, 0.20, 0.45),
      ("whoosh", 27.0, 0.10, 0.6), ("pop", 29.35, 0.12, 0.9), ("pop", 33.35, 0.12, 1.0), ("whoosh", 34.8, 0.10, 0.6),
      ("thud", 38.22, 0.26, 0.6), ("rumble", 38.25, 0.18, 0.8), ("rumble", 39.45, 0.16, 0.9), ("flick", 40.70, 0.22, 0.5), ("thud", 41.36, 0.55, 0.42), ("thud", 41.40, 0.30, 0.75), ("dirt", 41.38, 0.34, 0.6), ("rumble", 41.40, 0.30, 0.6), ("dirt", 42.1, 0.24, 0.55), ("dirt", 42.7, 0.18, 0.55), ("dirt", 43.3, 0.16, 0.5), ("rumble", 43.1, 0.16, 0.7),
      ("pop", 48.47, 0.15, 1.3), ("tap", 51.6, 0.2, 1.0), ("tap", 52.0, 0.2, 1.0), ("tap", 52.85, 0.18, 0.95), ("tap", 53.25, 0.16, 0.95), ("thud", 55.91, 0.14, 1.1), ("tap", 56.96, 0.2, 0.8), ("tap", 57.26, 0.2, 0.75), ("thud", 60.03, 0.14, 0.8), ("rumble", 61.66, 0.09, 1.2),
      ("rumble", 66.38, 0.22, 0.6), ("rumble", 67.68, 0.20, 0.55), ("whoosh", 66.78, 0.16, 0.45), ("rumble", 74.25, 0.26, 0.5), ("rumble", 75.4, 0.20, 0.5), ("rumble", 76.35, 0.20, 0.5), ("whoosh", 76.4, 0.20, 0.45), ("thud", 78.95, 0.22, 0.5),
      ("pop", 86.35, 0.10, 1.0), ("pop", 89.85, 0.12, 0.8), ("rumble", 91.1, 0.30, 0.55), ("whoosh", 91.15, 0.24, 0.4), ("rumble", 92.2, 0.26, 0.7), ("whoosh", 93.35, 0.09, 0.6), ("whoosh", 95.95, 0.09, 1.1), ("whoosh", 97.25, 0.09, 1.1), ("tap", 99.8, 0.07, 1.6), ("tap", 100.2, 0.07, 1.7),
      ("thud", 106.18, 0.10, 1.2), ("whoosh", 108.25, 0.12, 0.8), ("whoosh", 109.05, 0.08, 1.2), ("thud", 112.45, 0.12, 1.2), ("thud", 113.05, 0.12, 1.2), ("pop", 118.95, 0.13, 1.0)]

# shots whose camera and people hold still for long: a slow one-way push in, so the picture never freezes
PUSH, AMOUNT = {"cabin", "sticks", "paper", "warn", "safe", "empty", "gauges", "litres", "scales", "balance", "half", "launch", "weather", "thrust", "control", "programs", "weak", "signal", "ahead", "approach", "silence", "both", "share"}, 0.010  # per second


def picture_(job):
    """One film frame at full size; the crop has fractions of a pixel, so the push is smooth."""
    from PIL import Image
    src, dst, size, zoom = job
    im = Image.open(src).convert("RGB")
    cx, cy = im.width * 0.5, im.height * 0.42
    im.resize(size, Image.LANCZOS, box=(cx - cx / zoom, cy - cy / zoom, cx + (im.width - cx) / zoom, cy + (im.height - cy) / zoom)).save(dst, quality=95, subsampling=0)


def shots():
    """(name, first frame, number of frames) on the film's own clock, so that rounding never adds up."""
    at = [round(t * FPS) for _, t in CUTS] + [round(END * FPS)]
    return [(n, a, b - a) for (n, _), a, b in zip(CUTS, at, at[1:])]


if __name__ == "__main__":
    if sys.argv[1:2] == ["--list"]:
        step = int(sys.argv[2]) if len(sys.argv) > 2 else 1
        print("\n".join(f"{n} {f / FPS + 0.001:.3f} {step}" for n, _, f in shots()))
        raise SystemExit
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", type=Path, required=True)
    ap.add_argument("--card", type=Path, required=True, help="folder of the follow card's PNG frames")
    ap.add_argument("--every", type=int, default=1, help="the --every the frames were rendered with")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    w, h = a.size.split("x")

    for clip in a.frames.glob("*.mp4"):  # shots that arrive as clips from another machine are unpacked first
        folder = a.frames / clip.stem
        if not folder.exists() or folder.stat().st_mtime < clip.stat().st_mtime:  # a newer clip replaces the frames unpacked before it
            folder.mkdir(exist_ok=True)
            for old in folder.glob("*.jpg"):
                old.unlink()
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-start_number", "0", "-q:v", "1", str(folder / "%04d.jpg")], check=True)
    film = a.frames / "film"  # one numbered run of pictures: a list of stills is read at 25 frames a second, which skips and repeats frames
    film.mkdir(exist_ok=True)
    for old in film.glob("*.jpg"):
        old.unlink()
    jobs = []
    for name, first, n in shots():
        for f in range(n):
            p = (a.frames / name / f"{f // a.every * a.every:04d}.jpg").resolve()
            if not p.exists():
                raise SystemExit(f"missing frame: {p}")
            jobs.append((p, film / f"{first + f:05d}.jpg", (int(w), int(h)), 1 + AMOUNT * f / FPS if name in PUSH else 1.0))
    with Pool() as pool:
        pool.map(picture_, jobs, 16)

    cards = sorted(a.card.glob("*.png"))
    digits = len(cards[0].stem.split("-")[-1])
    inputs = ["-framerate", FPS, "-i", film / "%05d.jpg", "-framerate", FPS, "-i", a.card / f"element-%0{digits}d.png", "-i", REPO / "public/vo/out-of-fuel-jet.wav", "-i", REPO / "public/music/discovery.mp3"]
    for name, *_ in TAGS:
        inputs += ["-loop", 1, "-framerate", FPS, "-i", Path(__file__).parent / f"tag-{name}.png"]
    n0 = 4 + len(TAGS)
    fx, mix = [], ""
    for i, (s, t, v, r) in enumerate(FX):
        inputs += ["-i", REPO / f"public/sfx/{s}.wav"]
        fx.append(f"[{i + n0}:a]aresample=48000,asetrate={round(48000 * r)},aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={round(t * 1000)}:all=1[f{i}]")
        mix += f"[f{i}]"
    picture = (f"[0:v]fps={FPS},scale={w}:{h}:flags=lanczos,unsharp=5:5:0.2[clay];"
               f"[1:v]scale={w}:{h},tpad=stop_mode=clone:stop_duration=5,setpts=PTS+{CARD}/TB[card];"
               f"[clay][card]overlay=enable='gte(t,{CARD})':eof_action=pass,null[t0]")
    k = float(w) / 1080
    for i, (_, t0, t1, x, y) in enumerate(TAGS):  # each tag fades in while it rises a little
        picture += (f";[{4 + i}:v]scale=iw*{k}:-1,fade=in:st=0:d=0.25:alpha=1,fade=out:st={t1 - t0 - 0.2}:d=0.2:alpha=1,setpts=PTS+{t0}/TB[g{i}];"
                    f"[t{i}][g{i}]overlay=x={x * k}-w/2:y='{y * k}-h/2+{24 * k}*pow(max(0,1-(t-{t0})/0.3),2)':enable='between(t,{t0},{t1})'[t{i + 1}]")
    picture += f";[t{len(TAGS)}]format=yuv420p[v]"
    sound = (f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{END},asplit[vo][key];"
             f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{END},volume=0.9,afade=t=in:d=1.5,afade=t=out:st={END - 1.5}:d=1.5[bed];"
             "[bed][key]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[low];" + ";".join(fx)
             + f";[vo][low]{mix}amix=inputs={len(FX) + 2}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", picture + ";" + sound, "-map", "[v]", "-map", "[a]", "-r", FPS, "-t", END,
           "-c:v", "libx264", "-crf", 17, "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out]
    subprocess.run([str(c) for c in cmd], check=True)
    print(a.out)
