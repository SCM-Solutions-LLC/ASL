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
CUTS = [("jet", 0), ("crew", 3.72), ("sticks", 4.89), ("what", 8.45), ("cruise", 10.25), ("cabin", 13.05), ("warn", 15.61), ("look", 18.05), ("turn", 19.15), ("route", 20.8), ("engines", 22.65), ("screens", 26.1), ("glide", 28.65), ("divert", 32.4),
        ("strip", 35.85), ("camp", 38.6), ("final", 41.5), ("glider", 44.2), ("slip", 46.95), ("touch", 52.15), ("stop", 57.25), ("safe", 60.2), ("empty", 62.4), ("litres", 65.6), ("scales", 71.0), ("balance", 75.35), ("half", 77.85), ("gauges", 80.85), ("leave", 84.2), ("full", 87.8),
        ("compare", 92.2), ("mars", 98.35), ("unit", 105.25), ("ask", 107.7)]
CARD, END = 112.3, 115.0
# tag, from, to, centre x and y on a 1080 x 1920 picture (drawn by tags.py)
TAGS = [("date", 10.45, 13.0, 540, 330), ("name", 19.25, 20.75, 540, 330), ("winnipeg", 21.0, 22.6, 290, 1105), ("winnipeg", 32.55, 35.8, 290, 1105), ("gimli", 34.4, 35.8, 270, 500),
        ("litre", 71.4, 75.3, 540, 400), ("pounds", 72.7, 75.3, 285, 1360), ("kilograms", 73.3, 75.3, 795, 1360), ("mars", 99.9, 105.0, 540, 330)]
# sound, time, volume, playback rate
FX = [("rumble", 0.0, 0.13, 0.8), ("whoosh", 0.95, 0.18, 0.55), ("whoosh", 1.75, 0.20, 0.5), ("flick", 6.2, 0.12, 0.8), ("whoosh", 10.3, 0.11, 0.7), ("flick", 17.06, 0.20, 0.9), ("flick", 17.53, 0.16, 0.9), ("flick", 17.96, 0.16, 0.9),
      ("pop", 20.95, 0.13, 0.9), ("whoosh", 24.2, 0.22, 0.5), ("whoosh", 25.35, 0.22, 0.45), ("pop", 27.45, 0.15, 0.6), ("whoosh", 28.7, 0.11, 0.6), ("pop", 32.75, 0.13, 1.0), ("whoosh", 41.6, 0.11, 0.6), ("whoosh", 47.35, 0.15, 0.6), ("whoosh", 49.55, 0.13, 0.55),
      ("thud", 52.5, 0.24, 0.6), ("rumble", 52.55, 0.18, 0.8), ("rumble", 53.5, 0.13, 0.9), ("thud", 54.6, 0.26, 0.5), ("dirt", 54.8, 0.22, 0.7), ("dirt", 56.0, 0.18, 0.7), ("rumble", 57.25, 0.13, 0.7), ("dirt", 57.95, 0.13, 0.6),
      ("pop", 63.77, 0.15, 1.3), ("thud", 69.05, 0.14, 1.1), ("tap", 72.35, 0.2, 0.8), ("tap", 72.75, 0.2, 0.75), ("thud", 76.55, 0.14, 0.8), ("rumble", 78.0, 0.09, 1.2), ("tap", 81.8, 0.2, 1.0), ("tap", 82.2, 0.2, 1.0), ("tap", 83.05, 0.18, 0.95),
      ("rumble", 84.2, 0.11, 0.9), ("whoosh", 85.6, 0.14, 0.5), ("whoosh", 98.4, 0.13, 0.45), ("thud", 106.9, 0.13, 1.2), ("pop", 112.3, 0.13, 1.0)]

# shots whose camera and people hold still for long: a slow one-way push in, so the picture never freezes
PUSH, AMOUNT = {"cabin", "camp", "stop", "crew", "gauges", "sticks", "what", "warn", "look", "screens", "safe", "empty", "litres", "scales", "balance", "half", "full", "compare", "unit", "ask"}, 0.010  # per second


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
