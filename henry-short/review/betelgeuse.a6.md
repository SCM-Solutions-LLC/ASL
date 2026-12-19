# betelgeuse — A6 check of everything on screen (VO Kokoro 1.1×, trimmed gaps, ~102 s; 28 shots)

Each on-screen string or picture, and the SOURCES item in `script/betelgeuse.txt` it rests on. Spoken
claims: `factcheck/betelgeuse.json` (A7, 24/24, including the ESO line). Pictures are of three kinds:
**3D** (own work: Blender clips, `tools/blender/betelgeuse_world.py` → `public/3d/betelgeuse-*.mp4`, and
scenes drawn live in three.js, `src/shorts/betelgeuse/three.tsx`; every 3D star is shown whole), **ESO photos**
(real VLT images of the star, CC BY 4.0, full credit burned in while each shows, "(cropped, edges faded)"
where cropped and faded; VLT panels are shown as a round crop around the star, which leaves ESO's
frames and date labels out), two other real photos (Apollo 17 Earth, public domain; a ship's wake, CC0), the real Gemini North image
of Betelgeuse and its companion (NOIRLab, CC BY 4.0, credited while shown),
and **drawn** diagrams. "Illustration + ESO images" is on every frame.

**Rules.** The 3D dust darkens only the southern part of the disc (NASA20 "about a quarter"; M21
"southern hemisphere"). No distance is one number. Both supernova flashes are labelled imagined. The 3D
convection pattern, the imagined explosion, the companion's size and orbit, the eyepiece, the light
curve and the wake comparison are illustrative or schematic. Every ESO photo is shown with ESO's own labels or ours taken
from ESO's caption, never relabelled.

| Shot | On screen | Basis | Verdict |
|---|---|---|---|
| 1 Star | The whole 3D star (three.js), a slow push in, "2019" | 1 | OK. Illustrative surface |
| 2 Chart | Star chart of Orion drawn from catalogue positions (J2000 RA/Dec) and magnitudes, faint stick figure, Betelgeuse ringed in orange; "The constellation Orion · star chart", "Betelgeuse" | 1 | OK. A chart, labelled so; positions and relative brightness as catalogued |
| 3 Fade | ESO VLT images eso2003c, "Jan 2019" then "Dec 2019" (ESO's own labels in the image, ours in the tag); meter "Brightness · Oct 2019 → Feb 2020" to 30 %; "⅔ · of its light, gone"; credit "ESO/M. Montargès et al. (cropped, edges faded)" | 1, 2 | OK. The VLT images are from Jan and Dec 2019, labelled so; the ⅔ (by mid-Feb 2020) is the meter's, not the picture's |
| 4 Imagined | The whole 3D star (three.js), then an imagined explosion: a white flash and a shell of hot gas blowing out, the camera backing off to keep it whole; "Supernova?", "what people imagined" | 3 | OK. Labelled imagined; nothing in it is measured |
| 5 No | "Supernova?" struck out | 4 | OK |
| 6 Scale | 3D pull-back (three.js) from the Sun until Betelgeuse fits the frame whole, the Sun at 1/750 of its radius just off its limb; a ring tracks the Sun, "the Sun", then "the Sun · too small to see" once it is under a pixel; "The Sun" → "Sun and Betelgeuse · drawn to scale"; "400,000,000+ · Suns could fit inside" | 5 (NASA26; J20 750 solar radii) | OK. The ring is a marker, not the Sun's size |
| 7 Outburst | The whole 3D star (three.js), glowing gas bursting off its southeast limb (lower left); "Hubble · Sept–Nov 2019"; "Hot gas" | 6 | OK. Sizes illustrative |
| 8 Cooling | The same take as shot 7, carried on: the gas drifting and darkening; "Dust" | 7 | OK |
| 9 Blocked | The whole 3D star (three.js), dark dust spreading over its southern (lower) part only, the meter falling from 100% to 30%; "Dust cloud · blocked ~¼ of the star" above it | 7 | OK. Meter schematic within NASA20's "more than two-thirds" lost |
| 10 Recovery | ESO VLT images eso2109a one by one, "Jan 2019", "Dec 2019", "Jan 2020", "Mar 2020" (ESO's caption); then the 3D star, "Apr 2020 · back to normal"; credit "ESO/M. Montargès et al. (cropped, edges faded)" | 2, 8 | OK. Months as ESO dates them; April has no image, so the 3D star stands in, labelled by month only |
| 11 Timeline | A timeline from the star down to Earth: "~1300–1500 · it dimmed (at the star)", a pulse of light travelling down it, "its light took 530 to 725 years to get here", "2019 · we saw it dim (on Earth)" | 9 (530 to 725 ly; 2019 − 725 ≈ 1294, 2019 − 530 ≈ 1489) | OK. Light-years as years of travel; the range covers every estimate |
| 12 Light | 3D: flying back from the star through streaking stars, "following its light · toward Earth", "Hundreds of years · estimates: 530 to 725 light-years" | 9 | OK. Not to scale; the stars are illustrative |
| 13 Card | "Mystery #2" | 10 | OK |
| 14 Cycle | Drawn curve under the 3D star, which brightens and dims with the pen; "~6 years", "brightness · schematic" | 10 | OK. Schematic, labelled |
| 15 Suspected | The whole 3D star (three.js) with a faint, pulsing, unconfirmed glow on a dashed orbit, a "?", "A hidden companion? · suspected for about a century" | 11 | OK. The glow is a placeholder for a suspicion, not a detection |
| 16 Gemini | Real image: Gemini North/'Alopeke, NOIRLab noirlab2523c (Type: Observation; dated 9 Dec 2024 in NOIRLab's annotated version), a push in; "Real image · Gemini North telescope · 9 Dec 2024"; credit "International Gemini Observatory/NOIRLab/NSF/AURA/M. Zamani (cropped)" | 12 | OK. CC BY 4.0, credited while shown |
| 17 Glimpse | The same real image, closer; a ring on the blue star, "Siwarha", "Betelgeuse" on the orange one (NOIRLab's own labels: Companion, Betelgeuse); "A faint star? · a likely glimpse" | 12 | OK |
| 18 Edge | The whole 3D star and the companion's full orbit seen from above (three.js), its wake behind it; "hugging the edge of the giant" | 12 | OK. Orbit schematic |
| 19 Name | "Siwarha", "“her bracelet”" over the 3D orbit | 13 | OK |
| 20 Wake | 3D companion with a trailing wake; "Reported 2026 · Hubble + ground telescopes"; "Its wake · a trail of dense gas behind it" | 14 (NASA26 "a trail of dense gas") | OK |
| 21 Inside | The whole 3D star nearly edge-on (three.js), the companion crossing inside the glowing outer atmosphere, its wake behind; "inside the giant's outer atmosphere", "Siwarha" | 15 | OK. Schematic, as the orbit clip |
| 22 Boat | Real photo of a ship's V-shaped wake (CC0, "Photo: Rhetos (CC0)") over the 3D companion and its wake; "a ship · water", "Siwarha · gas" | 15 (Dupree's comparison) | OK. A comparison of shape only |
| 23 Lap | The 3D star, small, with a drawn orbit and curve, "One lap ≈ one cycle? · schematic" | 16 | OK |
| 24 ESO | The ESO image is not shown (unreadable at phone size); the 3D star and companion instead, "illustration"; "ESO's “Very Large Telescope” · released July 2026 (that is its real name)", "clearest image yet of Siwarha (most likely)", "~3× · the Sun's mass" | 17 (paper 2.6–3.1; ESO "around two to three") | OK |
| 25 One day | The whole 3D star (three.js), the imagined explosion, "One day", "supernova · imagined" | 18 | OK |
| 26 When | "When?", then a quick counter roll to "~100,000 · one detailed study · lead author, ANU 2020 · years away" | 19 (the figure is the lead author's, in the ANU release) | OK. Attributed to the release, not the paper |
| 27 Safe | Real Earth (NASA Apollo 17 photo, "Earth: NASA / Apollo 17"), Betelgeuse a glowing point far off, "Too far to harm us" | 20 | OK. Not to scale |
| 28 Close | 3D (three.js): the companion swinging out to the far side of its orbit as seen nearly edge-on, "November 2027 · Siwarha at its farthest from the giant: easiest to spot", then "What will they find?" (spoken too) | 21 (NASA25 "greatest separation… easiest to detect"), 22 (a question, no claim) | OK. Orbit schematic |
| Cover | "BETELGEUSE · ABOUT TO EXPLODE?" | As above | OK under E2 |
