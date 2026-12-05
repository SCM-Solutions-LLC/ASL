# Roman concrete cover: AI recreation candidate

AI-generated historical reconstruction (not a photograph). Generated locally on Apple Silicon, 2026-12-04.

| Field | Value |
|---|---|
| Model | `Qwen/Qwen-Image-2512` (Hugging Face) |
| Licence | Apache-2.0 (commercial use of outputs allowed) |
| Tool | mflux 0.24.0 (`mflux-generate-qwen --model qwen-image`) |
| Quantisation | 8-bit (`-q 8`) |
| Steps | 30 |
| Guidance | 4.0 (passed as `--guidance 4.0`) |
| Size | 1088 x 1360 (4:5) |
| Seeds | 7 (`seed-7.jpg`) |
| Output | PNG converted to JPEG quality 90 |
| Generation time | ~673 s (plus one-time weight download) |

Why not FLUX.1-schnell: `black-forest-labs/FLUX.1-schnell` is gated on Hugging Face (click-through terms) and this machine has no HF token, so the Apache-2.0 fallback Qwen-Image was used. Only one seed was rendered, per Saawan's request for a single image.

## Known inaccuracies

- Coffers are shown on the outside of the dome; the real Pantheon's coffers are inside.
- Columns wrap the whole rotunda; the real Pantheon has a front portico only.
- Background buildings look Renaissance/modern (glazed windows, bell tower), not 2nd-century Rome.
- Dome reads as nearly finished rather than half built.

## Prompt

```
Photorealistic cinematic historical reconstruction of the Pantheon in ancient Rome around 125 AD, its giant concrete dome half built. Wide view from high on the wooden scaffolding across the unfinished dome: rings of grey Roman concrete with stepped square coffers rising in layers, a huge timber framework of wooden centering filling the inside, many small Roman workers in tunics carrying baskets of mortar up ladders and spreading concrete, a wooden treadwheel crane with ropes. The round opening at the top not yet closed. Rome's terracotta rooftops behind in hazy golden late-afternoon light, warm dust in the air, long shadows. Epic scale, documentary realism, natural colours, 35mm film photograph, no text.
```

## v2: Plan A, image edit from a real photo (2026-12-04)

`v2-planA-7.jpg`. AI edit of a real photograph (not a photograph itself).

| Field | Value |
|---|---|
| Model | `Qwen/Qwen-Image-Edit-2511` (Hugging Face) |
| Licence | Apache-2.0 (commercial use of outputs allowed) |
| Tool | mflux 0.24.0 (`mflux-generate-qwen-edit --model qwen-image-edit-2511`) |
| Quantisation | 8-bit (`-q 8`) |
| Steps | 30 |
| Guidance | 4.0 |
| Size | 1088 x 1360 (4:5) |
| Seed | 7 |
| Output | PNG converted to JPEG quality 90 |
| Generation time | ~2690 s including first-time weight download; peak MLX memory 39.9 GB |
| Input photo | `henry-short/public/img/roman-concrete/dome-ceiling.jpg`: Pantheon coffered ceiling with oculus, by Szilas, CC0 (public domain dedication). Downscaled to 906 x 1360, then centre-cropped to 906 x 1132 (4:5) before editing. |

### Prompt

```
Turn this photo into a photorealistic reconstruction of the same dome under construction in ancient Rome around 125 AD. Keep the exact coffer pattern, the oculus and the camera angle. Fill the space under the dome with a huge timber framework of wooden centering, scaffolding towers and ladders. Add small Roman workers in tunics on the wooden platforms carrying baskets of mortar. Make the upper part of the dome near the oculus unfinished, with rough grey wet concrete and wooden formwork, and blue sky visible through the open oculus. Warm daylight streaming down through the oculus, dust in the air, documentary realism, natural colours, no text.
```

### Accuracy check against the real Pantheon

- Correct: coffers are on the inside of the dome, five rings of stepped square coffers, open oculus with sky, view from the floor looking up.
- Reads as under construction: rough grey concrete band and timber formwork near the oculus, timber platforms and ladders below.
- Anachronisms: one scaffold tower right of centre is a modern steel tube frame, and both tall ladders look like metal; a small white pail at bottom left looks modern.
- Simplification: the timber is drawn as flat ring platforms, not the arched centering that would have carried the dome; the finished lower coffers sitting above the scaffold are plausible but the build order is not shown accurately.
- People: no badly warped figures at this size; faces are small and generic.

## v3: cleanup edit pass on v2 (2026-12-04)

`v3-cleanup-7.jpg`. Second AI edit, run on `v2-planA-7.jpg`, to remove modern objects.

| Field | Value |
|---|---|
| Model | `Qwen/Qwen-Image-Edit-2511` (Apache-2.0) |
| Tool | mflux 0.24.0 (`mflux-generate-qwen-edit --model qwen-image-edit-2511`) |
| Quantisation | 8-bit (`-q 8`) |
| Steps | 30 |
| Guidance | 4.0 |
| Size | 1088 x 1360 |
| Seed | 7 |
| Input | `v2-planA-7.jpg` (itself derived from the CC0 Szilas photo, see v2) |
| Output | PNG converted to JPEG quality 90 |
| Generation time | ~1997 s |

### Prompt

```
Keep everything exactly the same except: replace the metal tube scaffold tower on the right with a tower made of rough wooden beams lashed with rope; replace both metal ladders with rough wooden ladders; replace the white plastic bucket at bottom left with a woven basket. No metal or plastic anywhere. Keep the dome, coffers, oculus, light, workers and composition unchanged.
```

### Result

- Fixed: the white pail at bottom left is now a woven basket.
- Not fixed: the steel tube scaffold tower right of centre is unchanged; the smaller steel frame behind the lower right ladder is still there; both ladders still look like grey metal.
- Regression: the whole image picked up heavy over-sharpening and blotchy dark speckle texture, worst on the dome and the concrete band near the oculus. Composition, workers and light are otherwise unchanged.
- Verdict: worse than v2. Keep `v2-planA-7.jpg` as the better candidate.

## v4: patch edits on v2 (2026-12-04)

`v4-patched-7.jpg`. `v2-planA-7.jpg` with three small regions AI-edited and blended back in; everything outside the patches is unchanged v2.

| Field | Value |
|---|---|
| Model | `Qwen/Qwen-Image-Edit-2511` (Apache-2.0) |
| Tool | mflux 0.24.0, 8-bit (`-q 8`), 30 steps, guidance 4.0, seed 7 |
| Base | `v2-planA-7.jpg` (from the CC0 Szilas photo, see v2) |
| Method | Crop patch, Lanczos upscale to short side 768 px, edit, Lanczos downscale back, paste with a ~20 px feathered (Gaussian) mask |
| Output | JPEG quality 90, 1088 x 1360 |

| Patch | Box in v2 (x0, y0, x1, y1) | Edit size | Prompt |
|---|---|---|---|
| Tower | 640, 360, 1000, 860 | 768 x 1072 | `Replace the metal tube scaffold tower with a tower of rough wooden beams lashed with rope, same size and position. Keep the coffered concrete dome, light and everything else exactly the same. No metal.` |
| Left ladder | 30, 920, 230, 1350 | 768 x 1648 | `Replace the metal ladder with a rough wooden ladder, and any metal frame with wooden beams. Keep everything else the same.` |
| Right ladder | 690, 970, 910, 1350 | 768 x 1328 | same as left ladder |

### Result

- Fixed: the steel scaffold tower is now a rope-lashed timber tower; both ladders are rough wooden ladders; the steel frame behind the right ladder inside the patch is now timber.
- Still modern: a thin grey steel frame survives just right of the right-ladder patch (about x 890-930, y 1085-1300, behind the right-hand worker). The white pail at bottom left (from v2) is unchanged, as it was outside the patches.
- Seams: none visible at full size. The new tower's wood is slightly greyer than the orange platform timber, which reads as weathered wood rather than a mismatch.

## v5: timber centering patch on v4 (2026-12-05)

`v5-centering-7.jpg`. `v4-patched-7.jpg` with the unfinished upper dome AI-edited to show timber centering; everything outside the patch is unchanged v4.

| Field | Value |
|---|---|
| Model | `Qwen/Qwen-Image-Edit-2511` (Apache-2.0) |
| Tool | mflux 0.24.0, 8-bit (`-q 8`), 30 steps, guidance 4.0, seed 7 |
| Base | `v4-patched-7.jpg` |
| Patch box in v4 (x0, y0, x1, y1) | 144, 0, 956, 428 |
| Method | Crop, Lanczos upscale to 1456 x 768, edit, Lanczos downscale back, paste with a ~20 px feathered (Gaussian) mask; the top edge is the image border, so it is not feathered |
| Output | JPEG quality 90, 1088 x 1360 |
| Generation time | ~1218 s |

### Prompt

```
Under the unfinished upper part of the concrete dome, add a dense curved timber framework of wooden centering: radiating curved wooden ribs following the curve of the dome, with wooden boards (formwork) on top of them holding up the wet concrete, supported by vertical wooden props. Rough, weathered timber, Roman construction. Keep the coffers, the open oculus with blue sky, the light and everything else the same. No metal.
```

### Result

- Done: the grey unfinished band is now a ring of radiating curved timber ribs with boards behind them, closing in on the oculus; oculus and sky kept; no metal.
- Not done: no vertical props are visible; the ribs look like they hang from the dome rather than stand on supports.
- Changed in passing: the two orange timber ledges at the edge of the band (from v2) are gone, replaced by the new centering; the coffer rows next to the band were slightly redrawn but keep the same pattern.
- Seams: none visible at full size.
- Accuracy: timber centering under a Roman concrete dome is plausible, but how the Pantheon dome was actually supported is not recorded and historians disagree (full centering vs. partial or stepped formwork). The rib-and-board layout here is an illustration, not evidence.
