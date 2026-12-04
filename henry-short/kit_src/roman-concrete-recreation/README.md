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
