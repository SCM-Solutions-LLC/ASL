# Sunken-ship survivor: the painted 3D kit

Everything on screen is drawn by code: three.js in a headless browser, with a painted light shader, ink lines and paper grain. No GPU and no paid tool.

Run in `henry-short/`, in this order (`K=kit_src/sunken-ship-survivor`):

1. `.venv-qwen/bin/python $K/voice.py /tmp/vo 1`, then seed 2 for lines 0, 2 and 4. Then `.venv-qwen/bin/python $K/assemble.py /tmp/vo /tmp/kit` writes the narration, the word times and `timing.json`.
2. `cp public/fonts/Inter-Black.otf /tmp/work/`, then `sh $K/render.sh /tmp/work /tmp/frames` draws all frames (about 25 minutes on 4 processors). A width of 360 as the third argument gives a quick preview.
3. `.venv-qwen/bin/python $K/sound.py /tmp/mix.wav`; `npx remotion render $K/card.tsx card /tmp/card --sequence --image-format=png`; `sh $K/finish.sh /tmp/frames /tmp/card /tmp/mix.wav out/sunken-ship-survivor-v1.mp4`.
4. `covers.py` and `srt.py` make the covers and the subtitles.

- `web/engine.js`: renderer, materials, light beams, particles, water. `web/figure.js`: posing. `web/props.js`: diver, tug, rooms, sea. `web/film.js`: the 27 shots; each starts on a spoken word from `timing.json`.
- `body.py` builds `model/` from the MakeHuman base mesh and targets (CC0, github.com/makehumancommunity/mpfb2). Run `python body.py <makehuman dir> model man`, then the same with `diver`. The man is a painted likeness of Harrison Okene (build, round face, close crop, thin moustache and goatee), shaped by eye from published news photos; no photo is used in the render or kept here.
