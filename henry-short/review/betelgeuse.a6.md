# betelgeuse — A6 check of everything on screen (VO Kokoro, ~102.5 s)

Each on-screen string or picture, and the SOURCES item in `script/betelgeuse.txt` it rests on. Spoken
claims are fact-checked separately in `factcheck/betelgeuse.json` (A7). Everything on screen is drawn
in code (`src/shorts/betelgeuse/index.tsx`): no photos, no third-party assets. The cover
(`thumb-betelgeuse` in `src/thumbnails.tsx`) reuses the same star drawing.

**Drawn rules.** The dust darkens only the southern part of the disc (NASA20 "about a quarter of the
star's surface"; M21 "southern hemisphere"). No distance appears as one number. The companion's size,
colour and orbit are schematic, labelled so; its orbit sits inside the glow standing for the extended
outer atmosphere (NASA26: "passing through the extended outer atmosphere"). The light curve is a
shape, labelled "schematic", not plotted data.

| Beat | On screen | Basis | Verdict |
|---|---|---|---|
| Hook | Orion's seven bright stars, "Betelgeuse", "Orion", "Orion, simplified" | 1 | OK. Positions approximate, labelled simplified |
| Fade | "Brightness · Oct 2019 → Feb 2020", a bar falling to 30 %, "Under ⅓ left" | 1, 2 (NASA20: started Oct 2019; "more than two-thirds" lost by mid-Feb 2020) | OK. The bar is relative brightness, not magnitudes |
| Explode? | "Supernova?" struck through on "It wasn't" | 3, 4 | OK |
| Size | The Sun as a dot at 1/750 of Betelgeuse's radius, ringed, "The Sun · to scale"; "400,000,000+ Suns · could fit inside" | 5 (NASA26 400 million; J20 750 solar radii) | OK. The dot is drawn at least 1.2 px so it is visible; the ring is a pointer, not its size |
| Outburst | "Rewind · late 2019"; a bright plume off the southeast limb, "Hot gas · Hubble · Sept–Nov 2019"; it darkens to "Dust cloud · blocked ~¼ of the star"; the meter dims again, "late 2019 → April 2020"; "April 2020 · back to normal" | 6, 7, 8 (NASA20: material seen Sept–Nov 2019, southeast; "blocked light from about a quarter of the star's surface"; normal by April 2020) | OK. Plume size and path illustrative |
| Light | "Its light takes centuries · estimates: 530 to 725 light-years"; a dot travelling Betelgeuse → Earth | 9 (J20 530/548; NASA20 725; NASA26 650 sits inside the range) | OK. A range, not one number, as claim 9 requires |
| Cycle | "A slow brightness cycle · schematic · about 2,100 days ≈ 6 years", a wavy line, "~6 YEARS" bracket | 10 (NASA26 "2,100-day secondary period", "every six years") | OK. Shape drawn, not data; labelled schematic |
| Suspected | "A hidden companion? · suspected for about a century", a dashed orbit with "?" | 11 (NASA25 "century-old hypothesis") | OK |
| Glimpse | A faint blue dot at the edge, "A faint star? · Gemini North · 2024 · likely" | 12 (Howell: probable detection in 2024, Gemini North 'Alopeke) | OK. The question mark and "likely" keep the paper's "probable" |
| Name | "Siwarha · “her bracelet”" | 13 | OK |
| Wake | A dark trail behind the companion, "Its wake · Hubble + ground telescopes · 2026"; "Inside the giant's outer atmosphere" | 14, 15 (NASA26) | OK. 2026 is when it was reported, as the line says. Trail shape follows the NASA/STScI artist's concept (trailing, widening), drawn our own way |
| Cycle again | "One orbit ≈ one cycle?" over the schematic curve | 16 (NASA26: best explained by a companion; NASA25 "may explain") | OK. The question mark keeps the script's "may" |
| Future | "When will it explode? · one detailed study (Joyce et al. 2020)", "NOW" → "~100,000 YEARS", "too far away to harm us" | 17, 18, 19 | OK. Names the one study; the disagreement (Saio 2023) is in SOURCES and the description |
| Close | "Next good look at Siwarha · November 2027 · through telescopes" | 20 (NASA25) | OK. "Through telescopes": not a naked-eye event |
| Credit | "Illustration" → "Illustration · companion and orbit schematic" | A6 | OK |
| Cover | "BETELGEUSE · ABOUT TO EXPLODE?", the star, Siwarha with its wake | As above | OK under E2: a question the short answers (no), not a claim |
