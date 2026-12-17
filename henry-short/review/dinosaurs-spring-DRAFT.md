# DRAFT — The dinosaur asteroid struck in spring (post Fri 18 Dec 2026)

Status: **draft, not approved, nothing uploaded.** Made on 10-11 Dec 2026 (ET) when Saawan asked to draft the next four calendar posts early. **v4 (16 Dec):** hook opens on the impact and the fish with glass in their gills (Saawan chose all four ideas from the research on viral videos about this topic), a minute counter at Tanis (~6 min shaking, ~15 min glass, under 1 hour fish buried; DePalma 2019), title close to the searched phrase ("The Asteroid That Ended the Age of Dinosaurs"; "the Dinosaurs" failed fact-check, birds survived), and a closing question about mammals like us. River shot is a C++ render (v3). **v2 (14 Dec):** fact-check passes 3 and 4 fixes, white headline boxes removed (Saawan's 11 Dec choice). **v3 (14 Dec):** the river shot is now our own C++ render (`tools/cpp-river`, adapted from cpp-motion-guide, MIT), dropped in as a clip with the same labels and timing; script and voice unchanged.

- Script: `script/dinosaurs-spring.txt` (full SOURCES block). Short: `src/shorts/dinosaurs-spring/index.tsx` and `three.tsx`, composition `dinosaurs-spring-Case` (9:16) and `dinosaurs-spring-CaseWide`.
- Hook (about 12 s): "Sixty-six million years ago, an asteroid ended the age of dinosaurs. Minutes later, these fish had glass stuck in their gills. They hold a clue to what season it hit. And that season may help explain who survived." Opens on the impact, then the published gill scan; holds back the season.
- Ending: "So if the asteroid had struck in a different season, would mammals like us still be here?" then the unvoiced follow card.
- Length: about 1:58 (VO 115 s). Voice: Qwen3-TTS channel narrator cloned from `public/vo/voice/huhnestly-narrator.wav`, `--tempo 1.0`. Three sentences were re-made alone after fact-check pass 1 and spliced in at natural speed (no time-stretch); a machine transcript of each matched the script.
- Story: one paper, During et al. 2022 (Nature, CC BY 4.0). Fish at the Tanis site in North Dakota died within the hour of the impact with impact beads in their gills; their bone growth bands and one jawbone's carbon record show they died just after winter. So the impact came in northern spring and southern autumn, which the authors suggest may explain some of who survived.
- Real pictures: the paper's own scans and thin sections (Figs 1-3, Extended Data Fig. 1, Supplementary Video 1 of beads in a paddlefish's gill rakers), a USFWS photo of a living paddlefish, NASA Blue Marble for the globe. Drawn 3D: the impact, the river surge with falling beads, a bone disc showing yearly bands, a nest of eggs, a burrow cutaway.

## Fact-check

Pass 1 (fresh agent): 50 of 58 confirmed. Fixed: "studied six ... and scanned some with X-rays" (only some were scanned), dropped "small" before mammals, "southern forests" became "Patagonia" (one study region), headline "The south" became "Patagonia", leader "Its last weeks" became "Its last growth". "Glass beads" was then sourced verbatim from DePalma et al. 2019 (PNAS, PMC copy opened on the Mac).

Pass 2 (fresh agent): 57 of 62 confirmed, 0 to fix, 5 unverified. All five rest on DePalma 2019 (the ~3,000 km distance, spoken and on screen, and "glass" in one spoken line and two tags). The cloud cannot open pnas.org or PMC, and the checker would not count the Mac's verbatim copy. A third pass with Firecrawl (credits reset 1 PM ET today) is scheduled to open PMC directly. Until it passes, `npm run publishable` fails on this short.

Pass 3 (14 Dec, approved by Saawan): the distance and "glass" now pass from the PMC copy. Fixed: "particle accelerator" cut (unverified), "North America" made "western North America" (spoken and chart bar), spring worded as the team's conclusion ("So, the team concluded, the asteroid struck in spring"), gill-scan tag "IMPACT BEADS IN ITS GILLS", the gill clip now plays from its 0:12 so beads show inside the gills, the "Caught in the gills" pointer moved onto the beads, "Mouth open / how it strains food". Three sentences re-made alone and spliced at natural speed; machine transcripts matched.

Pass 4 (fresh agent): 32 of 32 confirmed after one fix: title and thumbnail "Fossil Fish Know" became "Fossil Fish Hold a Clue" (the old wording stated the season as settled). Gate passes.

## Thumbnail / cover (asks, does not answer)

- 9:16 cover: `dinosaurs-spring-cover-v2-1080x1920.png`: the asteroid seconds before impact, "66 MILLION YEARS AGO / IT HIT IN", yellow "WHICH SEASON?", "FOSSIL FISH HOLD A CLUE", small "TODAY'S COASTLINES".
- YouTube 16:9: `dinosaurs-spring-youtube-v2-1280x720.jpg`.
- YouTube subtitles: `dinosaurs-spring-v4.srt`.

## Captions, ready to paste

Closing question (every platform): **If the asteroid had struck in a different season, would mammals like us still be here?**

### TikTok
66 million years ago an asteroid ended the age of dinosaurs. Minutes later, these fish had glass stuck in their gills, and their bones hold a clue to what time of year it was. 🐟☄️

If the asteroid had struck in a different season, would mammals like us still be here?

#dinosaurs #asteroid #fossils #science #paleontology #huhnestly

### YouTube Shorts
Title: **The Asteroid That Ended the Age of Dinosaurs: Fish That Died That Day Hold a Clue**

Description:
Fish at the Tanis fossil site in North Dakota died within an hour of the Chicxulub impact, with impact beads still caught in their gills. Their bones kept a yearly growth record, and it shows when in the year they died.

If the asteroid had struck in a different season, would mammals like us still be here?

Sources:
- During et al., "The Mesozoic terminated in boreal spring", Nature 603, 91-94 (2022), doi:10.1038/s41586-022-04446-1 (figures and scan video used under CC BY 4.0)
- DePalma et al., "A seismically induced onshore surge deposit at the KPg boundary, North Dakota", PNAS 116, 8190 (2019), doi:10.1073/pnas.1817407116
- Donovan et al., "Rapid recovery of Patagonian plant-insect associations after the end-Cretaceous extinction", Nature Ecology & Evolution 1, 0012 (2016)
Images: During et al. 2022, Nature, CC BY 4.0. Earth: NASA Earth Observatory / Blue Marble Next Generation (today's coastlines). Paddlefish photo: U.S. Fish and Wildlife Service. The impact, river, bone, nest and burrow scenes are 3D illustrations, not to scale.

#dinosaurs #science #shorts

### Instagram
The asteroid that ended the age of dinosaurs hit in a particular season, and scientists worked out which one from fish that died that day. 🐟☄️ Their bones kept a calendar.

If the asteroid had struck in a different season, would mammals like us still be here?

Credits: figures and scans During et al. 2022, Nature, CC BY 4.0; Earth NASA Blue Marble; paddlefish USFWS. 3D scenes are illustrations.

#dinosaurs #asteroid #fossils #sciencefacts #paleontology #huhnestly

### Facebook
66 million years ago, the Chicxulub asteroid ended the age of dinosaurs. About 3,000 km away, in what is now North Dakota, a surge of water buried fish alive with impact beads caught in their gills. Their bones grew a new band every year, and that record shows what time of year they died.

If the asteroid had struck in a different season, would mammals like us still be here?

Sources: During et al. 2022 (Nature, CC BY 4.0); DePalma et al. 2019 (PNAS); Donovan et al. 2016 (Nature Ecology & Evolution). Earth: NASA Blue Marble. Paddlefish: USFWS. 3D scenes are illustrations.

## Needs Saawan

1. **The 3D scenes are code-built, not Blender.** The nest, burrow and river read better than earlier drafts (real leaf cards, a proper cutaway) but are not Blender quality. If you want them polished, the Mac can redo those three in Blender (about 3-4 hours of renders, best overnight).
2. **One team, one site.** The spring finding comes from one paper; the script says "the team concluded" and marks the survival link as the authors' suggestion. Tanis and its first describer (DePalma) have been the subject of public disputes; During et al. is an independent team, which is why the video leans on their work.
3. **Fact-check pass 3** (see above) is pending on the DePalma source.
4. **Length about 1:58**, longer than most shorts. The easiest cut is the chemistry line ("Chemistry in one jawbone agreed...", about 5 s).
5. The 16:9 cut builds but was not reviewed frame by frame.
