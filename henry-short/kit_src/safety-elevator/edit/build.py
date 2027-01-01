"""Cuts the clay shots to the narration and mixes the sound.
  .venv-qwen/bin/python kit_src/safety-elevator/edit/build.py --frames /tmp/pv --every 2 --out /tmp/preview.mp4 [--size 540x960]
Each shot is a folder of numbered frames (scenes.py --clip 0 END) or a clip named after it. Times are seconds in public/vo/safety-elevator.wav."""
import argparse
import subprocess
from pathlib import Path

from PIL import Image

REPO = Path(__file__).resolve().parents[3]
FPS = 30
# shot, start in the film, first frame used of that shot; each runs until the next one starts
CUTS = [("hook", 0.0, 0), ("rope", 2.65, 0), ("hoist", 4.0, 0), ("snap", 5.35, 0), ("fall", 7.2, 0), ("wary", 9.55, 0), ("street", 11.65, 0), ("stairs", 14.55, 0),
        ("spring", 18.9, 0), ("slide", 21.05, 0), ("bite", 22.95, 0), ("ride", 28.65, 0), ("rope", 31.4, 45), ("cut", 32.95, 0), ("holds", 34.8, 0), ("store", 36.2, 0),
        ("skyline", 40.2, 0), ("view", 44.9, 0), ("name", 48.85, 0), ("photo1", 50.85, 0), ("photo2", 52.7, 0), ("today", 54.4, 0), ("invite", 56.3, 0)]
CARD, END = 57.85, 59.65
PUSH = {"skyline": (90, 0.0009)}  # shot: frame where a slow push in starts, growth per frame; the towers finish growing before the cut
# sound, time, volume, playback rate
FX = [("whoosh", 7.25, 0.35, 0.8), ("thud", 8.0, 0.9, 0.75), ("thud", 27.05, 0.6, 1.3), ("thud", 34.45, 0.6, 1.2),
      ("whoosh", 41.05, 0.3, 0.7), ("tap", 50.85, 0.4, 1.0), ("tap", 52.7, 0.4, 1.0), ("tap", 55.3, 0.5, 1.0), ("pop", 58.0, 0.3, 1.0)]


def shots():
    """(name, first frame, number of frames, first frame used of the shot) on the film's own clock, so that rounding never adds up."""
    at = [round(t * FPS) for _, t, _ in CUTS] + [round(END * FPS)]
    return [(n, a, b - a, k) for (n, _, k), a, b in zip(CUTS, at, at[1:])]


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frames", type=Path, required=True)
    ap.add_argument("--card", type=Path, required=True, help="folder of the follow card's PNG frames")
    ap.add_argument("--every", type=int, default=1, help="the --every the frames were rendered with")
    ap.add_argument("--sharpen", action="store_true")
    ap.add_argument("--size", default="1080x1920")
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    w, h = a.size.split("x")

    for clip in a.frames.glob("*.mp4"):  # shots that arrive as clips from another machine are unpacked first
        folder = a.frames / clip.stem
        if not folder.exists():
            folder.mkdir()
            subprocess.run(["ffmpeg", "-v", "error", "-i", str(clip), "-start_number", "0", "-q:v", "1", str(folder / "%04d.jpg")], check=True)
    film = a.frames / "film"  # one numbered run of links: a list of stills is read at 25 frames a second, which skips and repeats frames
    film.mkdir(exist_ok=True)
    for old in film.glob("*.jpg"):
        old.unlink()
    for name, first, n, skip in shots():
        for f in range(n):
            p = (a.frames / name / f"{(f + skip) // a.every * a.every:04d}.jpg").resolve()
            if not p.exists():
                raise SystemExit(f"missing frame: {p}")
            to = film / f"{first + f:05d}.jpg"
            begin, rate = PUSH.get(name, (n, 0))
            if f + skip <= begin:
                to.symlink_to(p)
                continue
            k = f + skip - begin
            z = 1 + rate * (k * k / 60 if k < 30 else k - 15)  # eases in over a second
            im = Image.open(p)
            im.transform(im.size, Image.EXTENT, (im.width * (1 - 1 / z) / 2, im.height * 0.4 * (1 - 1 / z), im.width * (1 + 1 / z) / 2, im.height * (0.4 + 0.6 / z)), Image.BICUBIC).save(to, quality=97)

    cards = sorted(a.card.glob("*.png"))
    digits = len(cards[0].stem.split("-")[-1])
    inputs = ["-framerate", FPS, "-i", film / "%05d.jpg", "-framerate", FPS, "-i", a.card / f"element-%0{digits}d.png", "-i", REPO / "public/vo/safety-elevator.wav", "-i", REPO / "public/music/discovery.mp3"]
    fx, mix = [], ""
    for i, (s, t, v, r) in enumerate(FX):
        inputs += ["-i", REPO / f"public/sfx/{s}.wav"]
        fx.append(f"[{i + 4}:a]aresample=48000,asetrate={round(48000 * r)},aresample=48000,aformat=channel_layouts=stereo,volume={v},adelay={round(t * 1000)}:all=1[f{i}]")
        mix += f"[f{i}]"
    sharpen = "unsharp=5:5:0.5" if a.sharpen else "null"  # only for frames rendered below full size
    picture = (f"[0:v]fps={FPS},scale={w}:{h}:flags=lanczos,{sharpen}[clay];"
               f"[1:v]scale={w}:{h},tpad=stop_mode=clone:stop_duration=5,setpts=PTS+{CARD}/TB[card];"
               f"[clay][card]overlay=enable='gte(t,{CARD})':eof_action=pass,format=yuv420p[v]")
    sound = (f"[2:a]aresample=48000,aformat=channel_layouts=stereo,apad,atrim=0:{END},asplit[vo][key];"
             f"[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{END},volume=0.9,afade=t=in:d=1.5,afade=t=out:st={END - 1.5}:d=1.5[bed];"
             "[bed][key]sidechaincompress=threshold=0.03:ratio=4:attack=60:release=500[low];" + ";".join(fx)
             + f";[vo][low]{mix}amix=inputs={len(FX) + 2}:normalize=0:duration=first,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[a]")
    cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", *inputs, "-filter_complex", picture + ";" + sound, "-map", "[v]", "-map", "[a]", "-r", FPS, "-t", END,
           "-c:v", "libx264", "-crf", 17, "-preset", "medium", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.out]
    subprocess.run([str(c) for c in cmd], check=True)
    print(a.out)
