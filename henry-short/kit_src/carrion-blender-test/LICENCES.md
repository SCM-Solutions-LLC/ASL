# Carrión Blender style test: assets and licences

Rendered in Blender 5.3 (Cycles, denoised, AgX) by `tools/blender/carrion_world.py`, driven by
`tools/blender/carrion_render.sh`. Everything else in the frames (the ward, beds, windows, table,
chair, lamp, lancet, inkwell, notebook, dust) is modelled in that script: no third-party meshes.
Only CC0 assets are used. Nothing is NC, ND or "fair use".

| Asset | Used for | Source | Licence |
|---|---|---|---|
| `white_stucco` (diffuse, normal, roughness, 2K) | ward and room walls | Poly Haven, https://polyhaven.com/a/white_stucco | CC0 (https://polyhaven.com/license) |
| `rough_linen` (diffuse, normal, roughness, 2K) | mattresses, pillows, blankets | Poly Haven, https://polyhaven.com/a/rough_linen | CC0 |
| MakeHuman base mesh and macro sliders | all four figures (generic; no likeness) | MakeHuman system assets, https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/ | CC0 |
| MakeHuman skin `young_asian_male` | all figures (tinted sallow in scene 3) | same pack | CC0 |
| MakeHuman eyes `low-poly`, eyebrows `eyebrow001`-`009`, hair `short02`, `short03`, `short04` | faces and hair | same pack | CC0 |
| MakeHuman clothes `male_elegantsuit01`, `male_casualsuit01`, `shoes02` | dark suits; shirts and patient clothes | same pack; recoloured flat, the original diffuse texture (with MakeHuman logos) dropped | CC0 |

MPFB 2.0 (GPL-3.0) is the Blender extension that builds the MakeHuman figures. It is a program, not
an asset: nothing of it is in the renders. Fetch the assets with `tools/blender/fetch_assets.sh`.

Figures are generic period people. Nobody is a portrait of Daniel Carrión or anyone else.
No text appears in any frame; the notebook's marks are illegible noise strokes.
