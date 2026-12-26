# Carrión short, Blender shots: assets and licences

Rendered in Blender 5.3 (Cycles 24 spp, denoised, AgX, 1080x1920, 30 fps) by
`tools/blender/carrion_world.py`, driven by `tools/blender/carrion_shots.sh`; encoded H.264 CRF 20, no audio.
Everything else in the frames (rooms, ward, beds, furniture, shelves, books, lamp, lancet, tray, glass dish,
transfusion cylinder and tubing, stamp, newspapers, railway bed, sleepers, rails, trestle, tents, terrain,
street facades, modern corridor, desk flag, candle, portrait frame) is modelled in that script: no third-party meshes.
Only CC0 assets are used. Nothing is NC, ND or "fair use".

| Asset | Used for | Source | Licence |
|---|---|---|---|
| `white_stucco` (2K) | room, ward and street walls | Poly Haven, https://polyhaven.com/a/white_stucco | CC0 (https://polyhaven.com/license) |
| `rough_linen` (2K) | mattresses, blankets, tents | Poly Haven, https://polyhaven.com/a/rough_linen | CC0 |
| `rock_face_03` (2K) | Andean valley slopes (03) | Poly Haven, https://polyhaven.com/a/rock_face_03 | CC0 |
| `dry_ground_01` (2K) | railway bed (03), street (15b) | Poly Haven, https://polyhaven.com/a/dry_ground_01 | CC0 |
| MakeHuman base mesh, macro sliders, skin `young_asian_male`, eyes `low-poly`, eyebrows | all figures (generic; no likeness) | MakeHuman system assets, https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/ | CC0 |
| MakeHuman hair `short01`-`short04`, `bob02` | hair | same pack | CC0 |
| MakeHuman clothes `male_elegantsuit01`, `male_casualsuit01`, `male_worksuit01`, `female_elegantsuit01`, `fedora01`, `shoes02`, `shoes03`, `shoes05` | period suits, shirts, workers, street crowd | same pack; recoloured flat, the original diffuse textures (with MakeHuman logos) dropped | CC0 |

MPFB 2.0 (GPL-3.0) is the Blender extension that builds the MakeHuman figures. It is a program, not an
asset: nothing of it is in the renders. Fetch the textures with `tools/blender/fetch_assets.sh`.

Figures are generic period people. Nobody is a portrait of Daniel Carrión or anyone else; the portrait in
16 is a plain silhouette. The flag in 16 is the plain red-white-red civil flag of Peru, no coat of arms.
No text appears in any frame: notebook, case book and newspaper marks are illegible noise or bands.
No blood, no wounds: the inoculation and transfusion are shown with objects only; the bumps in 04 are
smooth stylised nodules.
