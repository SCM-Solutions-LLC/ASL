"""Cuts the clay shots to the narration and mixes the sound.
  .venv-qwen/bin/python kit_src/accelerator-head/edit/build.py --frames /tmp/pv --card /tmp/card --out /tmp/preview.mp4 [--size 540x960]
Each shot is a folder of numbered frames (scenes.py --clip 0 END). Times are seconds in public/vo/accelerator-head.wav."""
import argparse
import subprocess
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
FPS = 30
# shot, start; each runs until the next one starts
CUTS = [("lean", 0), ("beam", 5.0), ("what", 8.1), ("name", 10.15), ("protons", 12.75), ("call", 17.05), ("early", 22.3), ("door", 24.05), ("flash", 26.95), ("fix", 32.5), ("log", 37.2), ("night", 39.7),
        ("wounds", 42.75), ("dose", 47.2), ("ward", 51.5), ("wakes", 55.15), ("body", 57.75), ("marrow", 61.85), ("thin", 66.0), ("line", 69.65), ("cost", 73.3), ("back", 78.75), ("decades", 82.0), ("again", 86.5)]
CARD, END = 89.75, 91.4
# tag, from, to, centre x and y on a 1080 x 1920 picture (drawn by tags.py)
TAGS = [("name", 10.4, 12.65, 540, 330), ("size", 67.8, 69.6, 300, 560)]
# sound, time, volume, playback rate
FX = [("rumble", 4.8, 0.35, 1.0), ("whoosh", 5.4, 0.4, 1.2), ("whoosh", 13.2, 0.3, 0.9), ("whoosh", 14.9, 0.22, 1.1), ("tap", 18.15, 0.5, 1.0), ("tap", 22.45, 0.35, 0.9), ("tap", 23.25, 0.35, 0.9), ("thud", 25.7, 0.35, 0.7), ("thud", 29.9, 0.45, 0.6), ("whoosh", 29.85, 0.45, 0.7),
      ("flick", 37.9, 0.35, 1.0), ("pop", 43.05, 0.3, 0.8), ("pop", 45.5, 0.3, 1.0), ("pop", 47.45, 0.35, 0.7), ("dirt", 49.0, 0.5, 1.0), ("whoosh", 58.25, 0.3, 0.7), ("dirt", 62.95, 0.3, 0.8), ("whoosh", 66.0, 0.28, 1.2), ("pop", 68.05, 0.3, 1.0), ("whoosh", 69.8, 0.28, 1.2), ("rumble", 86.5, 0.35, 0.9), ("pop", 89.8, 0.3, 1.0)]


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
    film = a.frames / "film"  # one numbered run of links: a list of stills is read at 25 frames a second, which skips and repeats frames
    film.mkdir(exist_ok=True)
    for old in film.glob("*.jpg"):
        old.unlink()
    for name, first, n in shots():
        for f in range(n):
            p = (a.frames / name / f"{f // a.every * a.every:04d}.jpg").resolve()
            if not p.exists():
                raise SystemExit(f"missing frame: {p}")
            (film / f"{first + f:05d}.jpg").symlink_to(p)

    cards = sorted(a.card.glob("*.png"))
    digits = len(cards[0].stem.split("-")[-1])
    inputs = ["-framerate", FPS, "-i", film / "%05d.jpg", "-framerate", FPS, "-i", a.card / f"element-%0{digits}d.png", "-i", REPO / "public/vo/accelerator-head.wav", "-i", REPO / "public/music/gravity-turn.mp3"]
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
