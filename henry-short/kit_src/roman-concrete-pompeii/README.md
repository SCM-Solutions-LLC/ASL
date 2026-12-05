# Pompeii building site: AI edit candidate

`site-edit-7.jpg`. AI edit of a real photograph (not a photograph itself). Generated locally on Apple Silicon, 2026-12-05.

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
| Generation time | ~1757 s (weights already cached); peak MLX memory 39.9 GB |
| Input photo | `base-1.jpg`: Pompeii, Via di Mercurio with Vesuvius, by RealCarlo, CC BY 2.0 ([file page](https://commons.wikimedia.org/wiki/File:Pompeii;_via_di_Mercurio_with_Mount_Vesuvius_(7495177630).jpg)). Downscaled from 4288 x 2848 to 2048 x 1360 (Lanczos), then centre-cropped to 1088 x 1360 (4:5) before editing. |

Credit on use: the base photo is CC BY 2.0, so credit "RealCarlo, CC BY 2.0" with the edit.

## Prompt

```
Turn this photo into a photorealistic reconstruction of the same place in Pompeii in 79 AD as an active Roman building site that was abandoned mid-job. Keep the exact walls, layout and camera angle, and Vesuvius in the background. Make the walls complete and roofed where they are ruined, except for one wall in the foreground that is only half built, with rough stone courses and grey mortar, and wooden boards and a ladder against it. On the ground in front, put several heaps of dry building material: grey-black volcanic ash mixed with small white chunks of lime, plus a neat stack of yellow tuff blocks, a few clay amphorae, a wooden trowel and a bucket. No people. Late-afternoon light, a faint grey ash haze in the sky, documentary realism, natural colours, no text.
```

## Result

- Kept: Vesuvius in the same spot, now behind a grey ash haze; the line of house walls receding to the right; no people; no text.
- Done: heaps of grey-black ash with white lime chunks, a stack of yellow tuff blocks, two clay amphorae, a wooden bucket, boards leaning on the foreground wall.
- Not kept: the camera angle and layout changed. The paved street and kerbs are gone, replaced by a dirt yard; the left-hand wall became a different blocky building.
- Not done: no ladder; the walls are mostly still ruined and unroofed (only one tiled roof, top left); the foreground wall reads as finished, not half built.
- Anachronisms: the grey mortar bands look like modern cement or cinder blocks; the boards look like modern sawn planks; the "trowel" is a long-handled metal spade; the tuff blocks are too bright and uniform, almost like foam.
- Seams/artefacts: none obvious at full size.
- Verdict: strong mood and a clear "abandoned building site under Vesuvius" read for a cover, but not an accurate Roman reconstruction.

