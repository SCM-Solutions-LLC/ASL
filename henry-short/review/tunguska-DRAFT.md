# DRAFT — Tunguska: the blast that left no crater (post Mon 7 Dec 2026)

Status: **draft, not approved, nothing uploaded.** Made by the scheduled draft run on 5 Dec 2026 (ET).

- Script: `script/tunguska.txt` (full SOURCES block). Short: `src/shorts/tunguska/index.tsx`, composition `tunguska-Case` (9:16) and `tunguska-CaseWide`.
- Hook (Saawan, Dec 7 morning: "the real hook is that no one still knows what caused it"): "In 1908, something flattened millions of trees in Siberia, and no one can say for sure what it was." ("for sure" because NASA does have a leading explanation; what nobody has is proof.) Opening picture: 3D illustration of the taiga, the fireball coming in and the forest going down.
- Ending: "So, did it blow up in mid-air, or skim past Earth and fly away?" (rewritten Dec 7 after Saawan found the old question's intonation awkward: shorter, two plain options. Measured pitch rises on "skim past" and falls on "fly away", the natural shape for an either/or question. A trial "Tell me what you think." after it rose at the end, so it was dropped.)
- Length: 100.5 s. Voice: Qwen3-TTS channel narrator, cloned from `public/vo/voice/huhnestly-narrator.wav`, `--tempo 1.0` (about 160 words a minute).
- Structure (B3): a case file with two suspects. Evidence in Kulik's own 1920s photos and diagrams (globe and fireball, the fallen area drawn from above with a shock wave knocking trees outward, a side-view airburst, the Lake Cheko map), then the 2020 "skimmer" drawn over NASA's Blue Marble photo, then both suspects side by side.
- Fact-check: independent passes, each by a fresh agent (`factcheck/tunguska.json`). Pass 1 flagged two lines as unverified; both were narrowed ("for a few nights" became "Afterwards"; "the lake is older than 1908" became "Other scientists dispute it"). Latest pass (Dec 7, new hook): 41 of 41 claims confirmed, spoken and on screen. `npm run lint` and `npm run publishable` pass.

## Thumbnail / cover (rule f: asks, does not answer)

Rebuilt Dec 7 (v3, after Saawan found v2 hard to read): a 3D view from above of the flattened forest with the burst glowing over the centre; no "3D illustration" label (Saawan: obvious).
- 9:16 cover (TikTok, Instagram, Facebook): `out-thumb/tunguska/tunguska-cover-v3-1080x1920.png`, "SIBERIA, 1908 / MILLIONS OF TREES DOWN", yellow block "WHERE'S THE CRATER?".
- YouTube 16:9 thumbnail: `out-thumb/tunguska/tunguska-youtube-v3-1280x720.jpg` (JPG, 226 KB).
- YouTube subtitles: `out-thumb/tunguska/tunguska-v9.srt` (from the v9 word timings).

## Captions, ready to paste

Closing question (same on every platform, G2): **Did it blow up in mid-air, or skim past Earth and fly away?**

### TikTok
In 1908 something flattened millions of trees in Siberia. More than a century later, no one can say for sure what it was. 🌲

Did it blow up in mid-air, or skim past Earth and fly away?

#tunguska #science #history #space #asteroid #mystery #huhnestly

### YouTube Shorts
Title: **1908: Something Flattened a Siberian Forest. Where's the Crater?**

Description:
In June 1908 a blast over Siberia knocked down trees across about 2,150 km². When the first expedition finally reached the site in 1927, there was no crater and no piece of whatever did it. NASA's account is an asteroid airburst. A 2020 paper proposed something stranger.

Did it blow up in mid-air, or skim past Earth and fly away?

Sources:
- NASA History, "115 Years Ago: The Tunguska Asteroid Impact Event" (J. Uri, 2023)
- Science@NASA, "The Tunguska Event--100 Years Later" (30 June 2008): the trading-post eyewitness account
- Khrennikov et al., "On the possibility of through passage of asteroid bodies across the Earth's atmosphere", MNRAS 493, 1344 (2020), arXiv:2009.14234
- Foschini et al., "The atmospheric fragmentation of the 1908 Tunguska Cosmic Body", arXiv:1810.07427 (Lake Cheko)
Photo: Wikimedia Commons, attributed to the Kulik expedition, 1929. Earth: NASA / Apollo 17. Everything else is 3D illustration, not to scale.

#tunguska #science #shorts

### Instagram
1908, Siberia: millions of trees down, and no confirmed crater. 🌲 The first expedition took 19 years to get there, and found no crater. So what happened?

Did it blow up in mid-air, or skim past Earth and fly away?

#tunguska #sciencefacts #history #space #asteroid #mystery #huhnestly

### Facebook
In 1908, something flattened trees across about 2,150 square kilometres of Siberian forest. More than a century later, no one can say for sure what it was: no confirmed crater, and no piece of it has ever been found. NASA's account is an asteroid that exploded in mid-air. A 2020 paper proposed something stranger.

Did it blow up in mid-air, or skim past Earth and fly away?

## Needs Saawan

0. **Animation rework (Dec 6 evening).** After your note: the globe now has real continents and country borders (Natural Earth, today's borders, Russia highlighted); the Europe glow is shown on the same globe; the forest map, airburst diagram (fireball, shock rings, trees falling outward, centre trees left standing), Lake Cheko map (fragment flying to the lake) and the two suspect cards were redrawn. Dec 7 follow-up: new hook and fireball opening; both NASA photos enlarged 3x (plain Lanczos resampling, no AI) and shown bigger and brighter; small print moved clear of the pictures; the airburst diagram now has a morning sky.
1. **Sharper photo: your call.** Wikimedia worked briefly on Dec 7 and gave a much sharper felled-forest photo (Commons "Tunguska_Ereignis-1.jpg", tagged public domain, said to be Kulik's May 1929 expedition). The fact-check would not pass it: Commons' only source for who took it and when is a 2020 Russian news site. The draft keeps NASA's verified (soft) copies. The sharper file is in the project folder as `option-sharper-forest-commons.jpg` if you're happy to accept Commons' attribution.
2. **Not "80 million trees".** The calendar hook used the popular 80 million figure. Boslough and Bruno (Scientific Reports, 2025) argue it is inflated, about four times too high, so the script uses NASA's "millions" instead (A4).
3. **Listen for two words.** The machine transcript matched the script apart from spelling and numbers, but it heard "reindeer herder" (script: herders) and "No scientists" (script: No scientist). Probably transcription noise; worth one listen (new recording, so the times moved by a couple of seconds).
4. **Sources not read directly** (still blocked from the cloud on Dec 7, even after the allow-list update): the published MNRAS page (OUP refuses cloud requests; read the authors' arXiv copy instead), Boslough and Bruno's full text (nature.com needs idp.nature.com for its login cookie), and the Lake Cheko papers by Collins et al. (2008, Wiley) and Rogozin et al. (2017). That is why the lake line only says "Other scientists dispute it".
5. **Length is 100 s**, longer than most of your shorts. Every beat earns its place, but the Europe-sky line (0:20 to 0:25) is the easiest cut if you want it tighter.
6. The 16:9 cut (`tunguska-CaseWide`) builds but was not reviewed frame by frame.

## Owner check: eyewitness quote (2026-12-07, 3:47 PM ET)
Saawan opened the Wayback Machine copy of Science@NASA, "The Tunguska Event--100 Years Later"
(30 June 2008, ed. Dr. Tony Phillips; web.archive.org capture of 2 Jul 2008) and pasted its text.
It prints, word for word: "Suddenly in the north sky… the sky was split in two, and high above the
forest the whole northern part of the sky appeared covered with fire…", the account of "the man
based at the Vanara trading post", gathered by "Kulik's expeditions". The same page opens with "a
trading post at Vanavara in Siberia", which supports the card's spelling. The cloud fact-checker
cannot reach web.archive.org, so factcheck/tunguska.json still lists claims 4-6 as unverified. The
owner's read is recorded here; the report itself is not edited.
