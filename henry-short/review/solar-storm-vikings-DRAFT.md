# DRAFT — The solar storm that dated the Vikings (post Mon 14 Dec 2026)

Status: **draft, not approved, nothing uploaded.** Made 10-11 Dec 2026 (ET) during the "draft the next 4" session.

- Script: `script/solar-storm-vikings.txt` (full SOURCES block). Short: `src/shorts/solar-storm-vikings/index.tsx` (+ `three.tsx`), compositions `solar-storm-vikings-Case` (9:16) and `solar-storm-vikings-CaseWide`.
- Hook (rewritten 11 Dec after Saawan found the first one confusing; option B of the card, all three lines start within 10 s, holds back the year): "In 1859, a solar storm set telegraph paper on fire. In 993, an even bigger blast hit Earth, and trees recorded it. That tree-ring mark reveals an exact year Vikings were in America."
- Ending (last spoken line): "So do you think the Vikings got there even earlier?" Then the unvoiced Follow end card.
- Length: 108 s. Voice: Qwen3-TTS 1.7B Base, cloned from `public/vo/voice/huhnestly-narrator.wav` (A1), `--tempo 1.0`, about 150 words a minute. After fact-checks, the hook and lines 9 and 14 were re-recorded alone and spliced in at natural speed (no time-stretch).
- Real pictures: NASA SDO flare footage (2014, stands in for the Sun), Carrington's own 1859 drawing with his flare points A and B lit, NASA ASTER image of the site (2021), photo of the recreated sod houses (2003), the paper's chart of the 55 older radiocarbon dates, and the paper's photos of the three dated pieces of wood. 3D: globe (NASA Blue Marble), tree-ring logs, aurora. Drawn: telegraph, carbon-14 chart (schematic), 1021 to 1492 timeline.

## Fact-check
Four independent passes by fresh agents (`factcheck/solar-storm-vikings.json`).
- Fixes made along the way: "took three pieces of wood" became "dated three" (the team sampled four; one had no 993 ring); "the exact year Vikings were in America" became "an exact year" (1021 is one dated year, not their only one; the cover now says "A YEAR"); "in the year 993" for the 2013 discovery became "around the year 993" (the 2013 paper dated the rise 993 to 994; the exact onset came later).
- Latest pass (current script, new hook): **41 of 44 confirmed, 0 fixes, 3 unverified.** All three rest on pages the cloud cannot open, read on Saawan's Mac on 11 Dec instead:
  - Columbus 1492 (spoken "471 years before Columbus", and the timeline): Britannica, "Christopher Columbus": "on October 12 land was sighted from the Pinta" (first voyage, 1492).
  - "RECREATED SOD HOUSES (PHOTO 2003)": Parks Canada's L'Anse aux Meadows page says visitors tour the "recreated" base camp; UNESCO describes the originals as excavated remains.
  - `npm run publishable` fails on these three until the owner accepts the Mac read (as with Tunguska's eyewitness quote) or a source readable from the cloud is found.

## Thumbnail / cover (asks, does not answer)
- 9:16 cover: `solar-storm-vikings-cover-1080x1920.png`: "A TREE RING REVEALS / A YEAR VIKINGS WERE IN AMERICA", yellow "10??", over the short's own log with one glowing ring.
- YouTube 16:9: `solar-storm-vikings-youtube-1280x720.jpg` (JPG, about 110 KB).
- YouTube subtitles: `solar-storm-vikings-v2.srt`.

## Captions, ready to paste
Closing question (same everywhere): **Do you think the Vikings got there even earlier?**

Credits line (every platform): Flare footage: NASA/Goddard/SDO (2014). Earth: NASA Blue Marble. Site from orbit: NASA/METI/AIST/Japan Space Systems, U.S./Japan ASTER Science Team. Carrington's 1859 drawing (public domain). Older dates chart and wood photos (M. Kuitems), cropped: Kuitems et al. 2021, Nature, CC BY 4.0. Sod houses photo: Dylan Kereluk, CC BY 2.0. 3D scenes, the aurora and the drawn charts are illustrations.

### TikTok
In 1859 a solar storm set telegraph paper on fire. In 993 an even bigger blast hit Earth, and trees recorded it. That mark in the rings tells us an exact year Vikings were in America. 🌲☀️

Do you think the Vikings got there even earlier?

#vikings #history #science #space #treerings #huhnestly

### YouTube Shorts
Title: **A Blast From Space, Locked in Tree Rings, Dated the Vikings**

Description:
In 1859 the Carrington Event set telegraph paper on fire. Tree rings record an even bigger burst of particles around the year 993. Scientists found that same jump in three pieces of Viking wood from L'Anse aux Meadows, Newfoundland, then counted the rings out to the bark.

Do you think the Vikings got there even earlier?

Sources:
- NASA Science, "Sun: Facts" (Carrington Event)
- Miyake, Masuda & Nakamura, Nature Communications 4, 1748 (2013)
- Büntgen et al., Nature Communications 9, 3605 (2018)
- Cliver, Schrijver, Shibata & Usoskin, "Extreme solar events", Living Reviews in Solar Physics (2022)
- Kuitems et al., "Evidence for European presence in the Americas in AD 1021", Nature 601, 388 (2022)

[credits line]

#vikings #science #shorts

### Instagram
A solar storm in 1859 set telegraph paper on fire. Trees recorded an even bigger blast in 993, and it gave us an exact year Vikings were in America. 🌲

Do you think the Vikings got there even earlier?

[credits line]

#vikings #history #science #space #treerings #huhnestly

### Facebook
In 1859 a solar storm set telegraph paper on fire. Tree rings hold the mark of an even bigger burst of particles from the year 993, and scientists found it in three pieces of wood the Vikings cut in Newfoundland. Counting the rings out to the bark gave the year each tree was cut.

Do you think the Vikings got there even earlier?

[credits line]

## Needs Saawan
1. **Watch the draft** and judge the new hook and pace (108 s, about 22 shots, a new picture every 3-6 s).
2. **Accept the two Mac-read sources** (Columbus 1492, "recreated" houses) or tell me to cut those lines.
3. **"Even bigger blast"** is a comparison of particle bursts (what tree rings record). 1859 is still the strongest *magnetic* storm on record, and the script never says otherwise.
4. The 16:9 cut (`solar-storm-vikings-CaseWide`) builds but was not reviewed frame by frame.
