# Edit for "Why we drop a ball at New Year"

1. In an empty work folder: `npm i world-atlas@2 topojson-client@3 d3-geo@3`, then copy in `graphics.html`,
   `graphics.js`, `Inter-Black.otf` and `LiberationSerif-Bold.ttf` (both from `public/fonts/`).
2. `node graphics.js v g1 4.8 /tmp/nyb-edit/g1.mp4`, `v g2 4.6 .../g2.mp4`, `v g3 5.8 .../g3.mp4`,
   and `node graphics.js PNG end 1.2 /tmp/nyb-edit/endcard`.
3. `python3 build.py v8 OUT.mp4` cuts the clips to the narration's line times and adds the sound.
4. `python3 cover.py OUTDIR` makes the cover and the thumbnail.

Maps: Natural Earth (public domain) through world-atlas (ISC). Sea, storm and ticking sounds are synthesised in
`build.py`. Music: `public/music/discovery.mp3` (CC0).

Versions 3 and 4 (narration v7 and v8; v4 is 92.2 s and uses clip 20_v3 from 3.0 s in): globe 25.1-28.8 s, two capes map 31.3-35.9 s, one minute map 50.7-56.2 s, name plate CHARLES SCOTT at 10.0-13.4 s and 46.5-48.2 s, end card from 91.0 s. Clip 20_v3 is used from 2.7 s in, so the ball lands as the question ends.
Version 5 is the same cut with the clay clips. Version 6 keeps key content out of the bottom quarter (captions): the beach name plate sits above Scott (46.5-48.2 s), NOON HERE sits above the ship, six clips were re-framed, and build.py adds crowd swells and thuds from public/sfx (set FX=0 to leave them out).
Version 7: today's crowd (clip 20, first 2.6 s) from 2.07 s, clip 09 from 2.0 s in at 6.50-8.83 s, a brightness grade (GR) on shots 02, 07, 08, 09, the beach plate across Scott's legs, plane and rope sounds, louder cheers. Stills for the picture check are in v7-stills/.
