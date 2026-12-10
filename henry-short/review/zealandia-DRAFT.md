# DRAFT: Zealandia, the continent hiding under the Pacific (carousel, Sat 2026-12-12)

Draft only. Nothing has been posted or approved.

- **Format:** 7 slides, 1080x1350, no voice-over, short-hook style. PNGs in `out-carousel/zealandia/01.png` … `07.png`; square copies for a YouTube Community post (1350x1350, blurred side fill) in `out-carousel/zealandia/youtube-square/`. Code: `src/carousel/zealandia.tsx`; script + sources: `script/zealandia.txt`; map generator: `tools/zealandia_maps.py`.
- **Cover:** slide 1 is the cover. Headline "A continent almost nobody can point to." over NASA's satellite image of New Zealand. It names neither Zealandia nor the fact that it is underwater (rule f).
- **Structure:** 1 hook (New Zealand from orbit) · 2 reveal: flat-blue sea next to the real seafloor, "ZEALANDIA" · 3 94% underwater (New Zealand vs Lord Howe Rise, Chatham Rise, Campbell Plateau) · 4 why it counts as a continent (ISS photo of the South Island) · 5 25 km from being part of Australia (Cato Trough) · 6 why it sank (cross-section diagram) · 7 the 2023 rock map + closing question.
- **Maps are real data:** seafloor from the public-domain GEBCO grid, land from Natural Earth, drawn by our own script. No AI imagery. Every label position was checked against the depth grid by the fact-checker.

## Fact-check

Independent passes, `factcheck/zealandia.json`: 39 claims, all confirmed. Fixed along the way: Lord Howe Rise label moved off the headline box; slide 7 headline narrowed from "Its full map came only in 2023" (the outline was known earlier) to "Its rock map was finished in 2023"; slide 2 left-panel label changed from "How maps show it" to "Sea drawn flat" (no source for how maps in general draw it). Slide 5 headline tightened to "25 km from being part of Australia."

## Needs Saawan

1. **Topic demand vs your "unique" rule.** The calendar shows Zealandia's best short at 17M with 3 over 1M, so it is a proven, fairly covered subject. The fresh angle here is the real seafloor map and the 2023 rock map. Your call whether that is unique enough.
2. **94% or 95%?** The 2017 paper says 94% underwater, the same team's 2023 paper says 95%. The slides use 94%.
3. **Slide 6 is a simplified diagram**, not to scale; the description says so (no on-screen label, per your Dec 7 rule).

## Captions

Closing question everywhere: *Should schools teach Zealandia as a continent?*

**Instagram**

There's a continent almost nobody can point to on a map, and you've probably seen a tiny piece of it. Swipe to see the real seafloor of the southwest Pacific.

Should schools teach Zealandia as a continent?

#zealandia #geology #earthscience #newzealand #continents #sciencefacts

**TikTok (photo post)**

A continent almost nobody can point to on a map. Should schools teach Zealandia as a continent? #zealandia #geology #earthscience #sciencefacts #newzealand

**Facebook**

Under the southwest Pacific lies about 4.9 million km² of continental crust, and 94% of it is underwater. Only New Zealand, New Caledonia and a few small islands stick out. Should schools teach Zealandia as a continent?

**YouTube Community post** (use the square images)

There's a continent almost nobody can point to on a map. Swipe through the real seafloor. Should schools teach Zealandia as a continent?

Sources: Mortimer et al., "Zealandia: Earth's hidden continent", GSA Today 27(3), 2017; Mortimer et al., "Reconnaissance basement geology and tectonics of North Zealandia", Tectonics, 2023. Seafloor maps drawn from the GEBCO grid (public domain) and Natural Earth land, Web Mercator; slide 6 is a simplified diagram, not to scale. Photos: NASA (Suomi NPP VIIRS 2015; ISS photo iss071e051532, 2024; Landsat 7, 2001).

## Images

NASA/Goddard Suomi NPP VIIRS, New Zealand, 9 Jan 2015; NASA ISS photo iss071e051532, Lake Tekapo, 5 May 2024; NASA Landsat 7, New Caledonia lagoons, 10 May 2001 (all public domain). Seafloor maps: own work from GEBCO 2025/2026 Grid (public domain) and Natural Earth (public domain). All in `public/SOURCES.json`.
