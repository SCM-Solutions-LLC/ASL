# DRAFT — A student found a lost Maya city on page 16 of a Google search (Wed Dec 9, 2026 slot)

Not approved, not uploaded. Nothing in this branch posts anywhere (GUARDRAILS F1).

- **Short:** `maya-city-valeriana`, composition `maya-city-valeriana-Lidar` (9:16). A 16:9 cut `maya-city-valeriana-LidarWide` also exists.
- **Length:** about 120 s (117.1 s of voice + 3.2 s follow card). Under 3 minutes (E5). No burned-in captions.
- **Voice:** Qwen3-TTS 1.7B Base clone of the channel narrator (A1 reference), one sentence per request, `--tempo 1.0`, 158 wpm. faster-whisper (base.en) transcript matches the script; its only differences are spellings (16, organization, Calakmul, Valeriana, Auld).
- **Music:** `discovery` bed (CC0, already in the repo).
- **Sources:** the open-access paper (Auld-Thomas et al. 2024, *Antiquity*, doi:10.15184/aqy.2024.148, CC BY 4.0) for every scientific claim; BBC (29 Oct 2024) and Tulane (29 Oct 2024) only for his own words and role; Elizabeth Graham (Naked Scientists, 1 Nov 2024) for "you can walk right past" ruins; Fernandez-Diaz et al. 2014 (*Remote Sensing*) for pulses reaching the ground. Full SOURCES block in `script/maya-city-valeriana.txt`.
- **The angle (B2):** the top versions stop at "student finds city on Google". This one explains why nobody saw it (lidar collected for forest monitoring, not archaeology) and corrects the most-repeated number: **6,764 structures is the whole 122 km² survey, not the city.** Valeriana's block has 1,732.
- **Fact-check (A7):** gate passes (`factcheck/maya-city-valeriana.json`). Five independent passes. Fixes they forced: "a plane" became "an aircraft"; "put online, free for anyone" became "made freely available, online"; "he found" became "he and his colleagues found"; "houses filling every corner of the block" became "dense houses linking it all together"; a "some reports say" line was cut (no report cited); the tag "THOUSANDS OF BUILDINGS" over Block 2 became "THIS BLOCK: 1,732"; the thumbnail went from "WAS HIDING ON PAGE 16" to "HID IN DATA… ON ~PAGE 16"; "a city no one had mapped" became "a city unknown to scientists"; and the Figure 10 pointer was moved onto the authors' star. `npm run lint` and `npm run publishable` pass.

## Title

A Lost Maya City Was Found Around Page 16 of a Google Search

## Thumbnails

In `out-thumb/maya-city-valeriana/`:
- `cover-1080x1920.png` (TikTok/Reels/Shorts cover): "A LOST CITY / HID IN DATA… / ON ~PAGE 16 / OF A GOOGLE SEARCH?" over the paper's lidar of Valeriana's block, with a pager stopped on 16.
- `youtube-1280x720.jpg`: same words, left-aligned. Neither names the city, the count or how it was done (held back).

## Structure and visuals

1. Hook (0–6 s): a drawn search-results page (no logo) pages 1 → 16; note "his words: 'something like page 16'". Headline "A lost Maya city / and a Google search".
2. "How does a whole city stay lost?": globe (Natural Earth, real borders) turns to Mexico, leader "Campeche / Mexico". Then a canopy card. **Placeholder** for a real photo (see Needs Saawan 1).
3. 2013 survey: drawn aircraft firing laser pulses through three parallax layers of trees; on "ground" the returns light the ground line, on "shape" the trees fade and the mounds stand out. Tag "FREE ONLINE".
4. The quote: name plate "Luke Auld-Thomas / PhD student, Tulane University (2024)"; his BBC words light up as read.
5. Reveal: the paper's Figure 3 lidar of Block 2, a forest layer wiped away by a scan line. Tag "THIS BLOCK: 1,732".
6. Figure 10: from the survey map down to the authors' star. Leader "Block 2 / a city unknown to scientists".
7. Figure 4 site core: camera tours the authors' own labelled features with rings and tags "SITE CORE", "BALLCOURT", "DAM: A RESERVOIR", "HOUSES".
8. Density bars (Figure 7 peaks): Calakmul 770, Valeriana's block 426, Becan 264, Block 1 195, Oxpemul 149, Block 3 84.
9. Named: Figure 10 again, "VALERIANA" tag.
10. Count grid: 677 squares (1 = 10 structures) fill to 6,764; on "Valeriana's block" 173 turn yellow, "Valeriana's block: 1,732".
11. Highway: Figure 3, leader "Highway / CAM-269", tag "VALERIANA'S CORE". His Tulane quote about the highway and farming among the ruins.
12. Close: Figure 4 dimmed, card "Which forest would you scan first?". Then the follow card (not voiced).

## Captions

### TikTok

```
A PhD student was "on something like page 16 of Google search" when he found the data that hid a lost Maya city 🌳🔦
The laser survey was made in 2013 to monitor a forest in Campeche, Mexico. Reprocessed by archaeologists, it showed a city scientists didn't know existed, now called Valeriana. And the famous 6,764 structures? That's the whole survey, not the city.
If you could scan any forest on Earth with lasers, where would you look first?
Source: Auld-Thomas et al. 2024, Antiquity (open access). Lidar figures CC BY 4.0. Synthetic narration.
#maya #archaeology #lidar #history #mexico
```

### YouTube Shorts

Title: A Lost Maya City Was Found Around Page 16 of a Google Search

Description:
```
In 2013 an aircraft scanned the forests of Campeche, Mexico, with lidar for a forest-monitoring project. Years later, Tulane PhD student Luke Auld-Thomas came across the data "on something like page 16 of Google search". Reprocessed the way archaeologists do, it showed thousands of buildings and a city that scientists did not know existed: Valeriana, with plazas, temple pyramids, a ballcourt and a reservoir. One correction to the headlines: the 6,764 structures counted are for the whole 122 km² survey; Valeriana's block has 1,732.

If you could scan any forest on Earth with lasers, where would you look first?

Sources:
- Auld-Thomas et al. 2024, "Running out of empty space: environmental lidar and the crowded ancient landscape of Campeche, Mexico", Antiquity 98(401): 1340-1358, doi:10.15184/aqy.2024.148 (open access, CC BY 4.0; figures used on screen)
- BBC News, 29 Oct 2024 (his "page 16" quote)
- Tulane University news, 29 Oct 2024 (his highway quote)
- The Naked Scientists, 1 Nov 2024 (Elizabeth Graham interview)
Search page and survey diagram are illustrations. Globe: Natural Earth. Synthetic narration.

#maya #archaeology #shorts
```

### Instagram Reels

```
He was "on something like page 16 of Google search." The data he found there hid a lost Maya city.
A 2013 laser survey made to monitor a forest in Campeche, Mexico, turned out to show thousands of buildings, and a city scientists didn't know existed: Valeriana.
Which forest would you scan first?
Source: Auld-Thomas et al. 2024, Antiquity. Lidar figures CC BY 4.0. Synthetic narration.
#maya #archaeology #lidar #history #science
```

### Facebook Reels

```
A lost Maya city was hiding in a forest-monitoring dataset that a PhD student found "on something like page 16 of Google search." Here's why nobody saw it, and the number most headlines got wrong. If you could scan any forest on Earth with lasers, where would you look first? Source: Auld-Thomas et al. 2024, Antiquity. Synthetic narration.
```

No engagement bait (E2). Every caption fact is in the script and the fact-check. Turn on TikTok's AI-generated content label for the synthetic voice. Mark it not made for kids (E1).

## Needs Saawan

1. **One photo placeholder (10–14 s).** The "forest so thick" beat shows a "PHOTO NEEDED" card on a drawn canopy. Wanted: Wikimedia Commons "Estructura I, as seen from Estructura II.jpg" by CHeitz (CC BY 2.0), Calakmul's pyramid rising out of the forest. Commons rate-limits the cloud (429), so it needs fetching from the Mac into `public/img/maya-city-valeriana/calakmul-structure-1.jpg`, then set `PHOTO` in `src/shorts/maya-city-valeriana/index.tsx` and declare it in `public/SOURCES.json`. Until then this beat should not be posted.
2. **Watch the render** (link in the PR). Nothing was approved; F1 approval goes on that exact MP4's hash.
3. **Shared code copied from the unmerged Tunguska PR.** The follow card (`src/brand/ui.tsx`) and the globe (now `src/geo/earth.tsx`, shared) were copied in so this branch renders on its own. Merge order may need a small conflict fix.
4. **"Years later" is undated.** No source gives the year of his search, so the script doesn't.
5. **Listen for:** "Auld-Thomas" and "Calakmul" pronunciation, and line 6 ("Some of those pulses reach the ground"): the transcript heard "reached", which may be a mishearing.
