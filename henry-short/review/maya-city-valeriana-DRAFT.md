# DRAFT — A student found a lost Maya city on page 16 of a Google search (Wed Dec 9, 2026 slot)

Not approved, not uploaded. Nothing in this branch posts anywhere (GUARDRAILS F1).

**Revision 2 (Dec 8, Saawan's notes):** more 3D, a much stronger hook than the drawn search page, livelier narration, and a 6,764 section that is engaging and not covered by the headline box. Saawan chose 3D over the canopy photo, so the photo placeholder is gone. Render: `maya-city-valeriana-v2.mp4` (new file name).

- **Short:** `maya-city-valeriana`, composition `maya-city-valeriana-Lidar` (9:16). A 16:9 cut `maya-city-valeriana-LidarWide` also exists.
- **Length:** about 128 s (124.6 s of voice + 3.2 s follow card). Under 3 minutes (E5). No burned-in captions.
- **Voice:** Qwen3-TTS 1.7B Base clone of the channel narrator (A1 reference), one sentence per request, `--tempo 1.0`, 158 wpm. faster-whisper (base.en) transcript matches the script (ratio 0.94); differences are spellings (16, 6 764, organization, ball court, Auld) plus "slipped/bounced" and "blocks", which may be mishearings. Closing question checked with librosa pyin: a gentle rise at the end, no awkward lift.
- **Music:** `discovery` bed (CC0, already in the repo).
- **Sources:** the open-access paper (Auld-Thomas et al. 2024, *Antiquity*, doi:10.15184/aqy.2024.148, CC BY 4.0) for every scientific claim; BBC (29 Oct 2024) and Tulane (29 Oct 2024) only for his own words and role; Elizabeth Graham (Naked Scientists, 1 Nov 2024) for "you can walk right past" ruins; Fernandez-Diaz et al. 2014 (*Remote Sensing*) for pulses reaching the ground. Full SOURCES block in `script/maya-city-valeriana.txt`.
- **The angle (B2):** the top versions stop at "student finds city on Google". This one explains why nobody saw it (lidar collected for forest monitoring, not archaeology) and corrects the most-repeated number: **6,764 structures is the whole 122 km² survey, not the city.** Valeriana's block has 1,732.
- **Fact-check (A7):** gate passes (`factcheck/maya-city-valeriana.json`). Revision 2 was re-checked from scratch by two fresh checkers: the first made one fix ("archaeologists say ... never see them" overstated a single archaeologist's "sometimes"; now "In forest like this, one archaeologist says, you can walk right past really large ruins without seeing them"), and the second confirmed all 29 spoken and on-screen claims. Revision 1 had five passes. Fixes they forced: "a plane" became "an aircraft"; "put online, free for anyone" became "made freely available, online"; "he found" became "he and his colleagues found"; "houses filling every corner of the block" became "dense houses linking it all together"; a "some reports say" line was cut (no report cited); the tag "THOUSANDS OF BUILDINGS" over Block 2 became "THIS BLOCK: 1,732"; the thumbnail went from "WAS HIDING ON PAGE 16" to "HID IN DATA… ON ~PAGE 16"; "a city no one had mapped" became "a city unknown to scientists"; and the Figure 10 pointer was moved onto the authors' star. `npm run lint` and `npm run publishable` pass.

## Title

A Lost Maya City Was Found Around Page 16 of a Google Search

## Thumbnails

In `out-thumb/maya-city-valeriana/`:
- `cover-1080x1920.png` (TikTok/Reels/Shorts cover): "A LOST CITY / HID IN DATA… / ON ~PAGE 16 / OF A GOOGLE SEARCH?" over the paper's lidar of Valeriana's block, with a pager stopped on 16.
- `youtube-1280x720.jpg`: same words, left-aligned. Neither names the city, the count or how it was done (held back).

## Structure and visuals (revision 3, 2:01)

Hook: "Scientists had no idea this city existed. Pyramids, plazas, a ballcourt, all swallowed by forest. And as of 2024, the man who found it had never set foot there. He found it after clicking through to around page sixteen of a Google search." The repeated BBC quote is cut. No credit lines on screen; credits are in every caption below.

Real footage replaces the low-poly 3D everywhere except the laser scan and the count. None of the footage is Valeriana (nobody has filmed it), so each clip says where it was filmed.

1. Hook (0–7.5 s): real forest at dawn ("FOREST FOOTAGE: GUATEMALA"); on "this city" a scan line wipes it to the paper's real lidar of Valeriana's core ("THE REAL LASER SCAN"), and the camera pushes over it.
2. 7.5–16.5 s: a drone glides up a forest river ("DRONE FOOTAGE: BELIZE"); the page pager stops on 16.
3. Globe (real borders) turns to Mexico, "Campeche / Mexico".
4. Real aerial of a temple top in the canopy, then a cleared plaza ("KNOWN RUINS, GUATEMALA") for "walk right past really large ruins".
5. 3D (kept): the survey aircraft and its laser; the trees strip away to the shape of the land; "FREE ONLINE"; name plate.
6. Real Figure 3: a green layer wipes off Block 2 to show the authors' mapped buildings.
7. Real Figure 10: "Block 2 / a city unknown to scientists".
8. Real Figure 4, feature by feature with rings: "SITE CORE", "BALLCOURT", "DAM: A RESERVOIR", "HOUSES".
9. Density bars (Figure 7 peaks).
10. Real Figure 10: "VALERIANA".
11. 3D count: 6,764 blocks in six groups; "VALERIANA'S BLOCK: 1,732".
12. Real Figure 3: "Highway / CAM-269", "VALERIANA'S CORE".
13. Close: real canopy ("FOREST FOOTAGE: AMAZON"), card "How many more cities are still hiding?", then the follow card (not voiced).

## Captions

### TikTok

```
A PhD student was "on something like page 16 of Google search" when he found the data that hid a lost Maya city 🌳🔦
The laser survey was made in 2013 to monitor a forest in Campeche, Mexico. Reprocessed by archaeologists, it showed a city scientists didn't know existed, now called Valeriana. And the famous 6,764 structures? That's the whole survey, not the city.
How many more lost cities do you think are still hiding under the trees?
Source: Auld-Thomas et al. 2024, Antiquity (open access). Footage: Gun (vimeo.com/gun3301), CC BY 3.0; Benedict Kim / Esoteric Vision Photography, CC BY 4.0; NASA Goddard. Lidar: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Forest footage is from Guatemala, Belize and the Amazon, not Valeriana. Synthetic narration.
#maya #archaeology #lidar #history #mexico
```

### YouTube Shorts

Title: A Lost Maya City Was Found Around Page 16 of a Google Search

Description:
```
In 2013 an aircraft scanned the forests of Campeche, Mexico, with lidar for a forest-monitoring project. Years later, Tulane PhD student Luke Auld-Thomas came across the data "on something like page 16 of Google search". Reprocessed the way archaeologists do, it showed thousands of buildings and a city that scientists did not know existed: Valeriana, with plazas, temple pyramids, a ballcourt and a reservoir. One correction to the headlines: the 6,764 structures counted are for the whole 122 km² survey; Valeriana's block has 1,732.

How many more lost cities do you think are still hiding under the trees?

Sources:
- Auld-Thomas et al. 2024, "Running out of empty space: environmental lidar and the crowded ancient landscape of Campeche, Mexico", Antiquity 98(401): 1340-1358, doi:10.15184/aqy.2024.148 (open access, CC BY 4.0; figures used on screen)
- BBC News, 29 Oct 2024 (his "page 16" quote)
- Tulane University news, 29 Oct 2024 (his highway quote)
- The Naked Scientists, 1 Nov 2024 (Elizabeth Graham interview)
Footage (none of it filmed at Valeriana): forest at dawn and ruins, Petén, Guatemala, by Gun (vimeo.com/gun3301), CC BY 3.0, slowed and cropped; Mopan River, Belize, by Benedict Kim / Esoteric Vision Photography, CC BY 4.0, slowed; Amazon canopy, NASA Goddard Space Flight Center (no endorsement implied). Lidar images: Auld-Thomas et al. 2024, CC BY 4.0, enlarged.
The aircraft-and-laser scene and the block count are 3D illustrations (not to scale). Globe: Natural Earth. Synthetic narration.

#maya #archaeology #shorts
```

### Instagram Reels

```
He was "on something like page 16 of Google search." The data he found there hid a lost Maya city.
A 2013 laser survey made to monitor a forest in Campeche, Mexico, turned out to show thousands of buildings, and a city scientists didn't know existed: Valeriana.
How many more cities are still hiding?
Source: Auld-Thomas et al. 2024, Antiquity. Footage: Gun (vimeo.com/gun3301), CC BY 3.0; Benedict Kim / Esoteric Vision Photography, CC BY 4.0; NASA Goddard. Lidar: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Forest footage is from Guatemala, Belize and the Amazon, not Valeriana. Synthetic narration.
#maya #archaeology #lidar #history #science
```

### Facebook Reels

```
A lost Maya city was hiding in a forest-monitoring dataset that a PhD student found "on something like page 16 of Google search." Here's why nobody saw it, and why the famous 6,764 isn't the city's count. How many more lost cities do you think are still hiding under the trees? Source: Auld-Thomas et al. 2024, Antiquity. Footage: Gun (vimeo.com/gun3301), CC BY 3.0; Benedict Kim / Esoteric Vision Photography, CC BY 4.0; NASA Goddard. Lidar: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Forest footage is from Guatemala, Belize and the Amazon, not Valeriana. Synthetic narration.
```

No engagement bait (E2). Every caption fact is in the script and the fact-check. Turn on TikTok's AI-generated content label for the synthetic voice. Mark it not made for kids (E1).

## Needs Saawan

1. **Watch the v3 render** (`maya-city-valeriana-v3.mp4`). Nothing was approved; F1 approval goes on that exact MP4's hash.
2. **The laser-scan scene (about 0:30–0:58) and the count are still the low-poly 3D.** No free real footage shows a lidar flight well (NASA's clips look dated). Options: keep, shorten, or replace with a paid AI shot (labelled).
3. **Footage is 1080p landscape cropped to vertical**, so it is softer than native 4K vertical; three clips are slowed with interpolated frames.
4. **Thumbnails are still revision 1** (lidar of Valeriana's block + pager).
5. **Shared code copied from the unmerged Tunguska PR** (follow card, globe): merge order may need a small conflict fix.
6. **Listen for:** "Auld-Thomas" and "Calakmul" pronunciation.
