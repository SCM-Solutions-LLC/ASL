# DRAFT: Pompeii's unfinished building site (Roman concrete carousel, Sat 2026-12-05)

Draft only. Nothing has been posted or approved. Rebuilt 2026-12-05 after Saawan said the 8-slide self-healing version wasn't interesting enough; Saawan picked rebuilding it around the Pompeii building site.

- **Format:** 6 slides, 1080x1350 (4:5), no voice-over. PNGs in `henry-short/out-carousel/roman-concrete/01.png` … `06.png`.
- **Structure:** 1 hook: a house abandoned mid-rebuild, one pile goes against the famous recipe (answer held back) · 2 what the 2023 dig found (shovel imprint, half-built wall) · 3 Vitruvius' recipe: soak the lime first · 4 the pile: quicklime mixed dry (hot mixing) · 5 why it matters: cracks heal, lab test · 6 open question + the Pantheon.
- **Images:** slide 1 AI recreation (Qwen-Image-Edit-2511, Apache-2.0) of a photo by RealCarlo, CC BY 2.0, labelled on screen; slide 2 Black Room fresco from the same block (Chappsnet, CC BY-SA 4.0), marked as not the building site; slide 3 Vitruvius engraving (public domain, imagined likeness); slide 6 Pantheon ceiling (Szilas, CC0).

**Fact-check status: the rebuilt text has NOT had an independent fact-check pass yet.** The claim map is at the top of the SOURCES block in `script/roman-concrete.txt`. The round below was for the 8-slide version.

**Slide 1 image flaws:** grey bands in the wall look like modern cement, the spade looks metal and modern, the tuff blocks are too bright, and the "half-built" wall reads as finished. The heaps, blocks and amphorae are illustrative, not the site's real layout.

## Fact-check

Independent pass (GUARDRAILS A7, fresh agent each round), `factcheck/roman-concrete.json`: **33 of 33 claims confirmed**, 0 fix, 0 unverified, against the script as committed. Round 1 fixed two things: slide 2 no longer implies the photo shows the lime lumps, and slide 6 says the lab test used a modern concrete made with quicklime, not Roman concrete.

## Needs Saawan

1. **No photo of the lime lumps themselves.** The clearest images are the 2025 paper's figures, but that article is CC BY-NC-ND (no commercial use, no edits), so they are not used. Slide 2 shows a real piece of Roman concrete (CC BY 4.0) without pointing at a specific lump.
2. **Slide 4's photo is Pompeii's Forum with Vesuvius, not the building site** (no allowed photo of the site exists). The small print says so.
3. **Pantheon date is "about 1,900 years".** The only authoritative source reachable was Platner & Ashby (1929: Hadrian's rebuild "after 126"); newer brick-stamp dating says a few years earlier. No exact year is on the slide.
4. **Sources are partly non-commercial.** Seymour 2023 is CC BY-NC and the 2025 paper is CC BY-NC-ND. The slides only state facts from them (no figures or text copied), which is fine; just don't reuse their figures.

5. **Slide 1 is now an AI recreation (artist's impression), not a photo.** Made by editing a real CC0 interior photo, so the dome, coffers and oculus match the real building. The timber centering (the wooden frame under the upper dome), platforms, scaffold and workers are illustrative: how the dome was actually supported isn't recorded, and historians still debate full versus partial centering. The image shows one plausible version, with no vertical props drawn. Labelled on screen as "Artist's impression (AI)".

## Captions

The closing question is the same everywhere: *Which building from today will still be standing in 2,000 years?*

**Instagram**

The Pantheon's concrete dome is about 1,900 years old and has no steel inside. The clue to why Roman concrete lasts is a detail people used to call sloppy mixing. Swipe for the evidence, including a Pompeii building site frozen mid-job in 79 AD.

Which building from today will still be standing in 2,000 years?

#romanconcrete #pantheon #pompeii #ancientrome #history #science

**TikTok (photo post)**

Why has Roman concrete lasted 2,000 years? The answer was hiding in little white lumps. Which building from today will still be standing in 2,000 years? #romanconcrete #pantheon #pompeii #ancientrome #history

**Facebook**

The Pantheon's concrete dome has stood for about 1,900 years with no steel inside. Scientists think part of the secret is "hot mixing" with quicklime, and a Pompeii building site buried mid-job in 79 AD backs them up. Which building from today will still be standing in 2,000 years?

#romanconcrete #pantheon #history

Sources: Seymour et al., "Hot mixing: Mechanistic insights into the durability of ancient Roman concrete", Science Advances 9, eadd1602 (2023), doi:10.1126/sciadv.add1602; Vaserman et al., "An unfinished Pompeian construction site reveals ancient Roman building technology", Nature Communications (2025), doi:10.1038/s41467-025-66634-7.

## Images

All real photos from Wikimedia Commons, credited on screen: slide 1 an AI recreation (Qwen-Image-Edit-2511, Apache-2.0, from Szilas' CC0 photo), Roman concrete piece (Tiia Monto, CC BY 4.0), Pompeii Forum (Gary Todd, public domain), Pantheon piazza (Warren LeMay, CC0), Pantheon ceiling (Szilas, CC0). Slides 3, 5 and 6 are flat diagrams. All declared in `public/SOURCES.json`; originals and LICENCES.md in `kit_src/roman-concrete-photos/`.
