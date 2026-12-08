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

## Structure and visuals (revision 4, 1:27)

Owner's brief: shorter, built on what makes the place interesting, more movement, one place name.

Hook: "In 2024, scientists revealed a lost Maya city that none of them had ever set foot in. Not one known photo of it existed. Yet they had mapped its pyramids, its plazas, even its ballcourt. So how do you map a city you have never seen?"

The paper's real lidar images are laid flat as the ground of a 3D scene and the camera flies low over them (images unaltered). Places named: Campeche, Mexico, and Valeriana only.

1. Hook (0–17 s): low 3D flight over the real scan of the city's core, no tag (the "how" is held back).
2. Globe snippet (3.5 s): "Campeche / Mexico", label held the whole time.
3. 3D illustration: the survey aircraft and its laser; trees peel away; "FREE ONLINE".
4. High over the real survey block, dimmed: name plate, then the page pager stops on 16.
5. "He processed it": the picture brightens and the camera dives to the city; "THE REAL LASER SCAN".
6. Feature flight on the real scan, a ring on each: "SITE CORE", "BALLCOURT", "DAM: A RESERVOIR", "E-GROUP" ("Founded / before AD 150?").
7. Pull out: "VALERIANA".
8. Flight from the core across the block to the highway: "Highway / CAM 269".
9. Close: a steady forest still (label "NOT THE CITY. NO KNOWN FOOTAGE OF IT (2024)"), card "How many more cities are still hiding?", follow card (not voiced).

Cut from v3: the structure counts, the density comparison, the Calakmul comparison, all footage from other countries and their labels.

## Title

The lost Maya city its discoverers had never set foot in

## Captions

### TikTok

```
In 2024 scientists revealed a lost Maya city none of them had ever set foot in. Not one known photo existed 🌳
It was mapped from the air: a 2013 laser survey made to monitor a forest in Campeche, Mexico, found years later by a PhD student "on something like page 16 of Google search". They named it Valeriana.
How many more cities do you think are still hiding under the trees?
Source: Auld-Thomas et al. 2024, Antiquity (open access). Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Closing forest picture is NASA footage of the Amazon, not the city. Synthetic narration.
#maya #archaeology #lidar #history #mexico
```

### YouTube Shorts

Title: Scientists Mapped a Lost Maya City They Had Never Set Foot In

Description:
```
In 2024, archaeologists announced Valeriana, a Maya city in Campeche, Mexico, that none of them had visited and that had no known photo. It was found in lidar data collected in 2013 for a forest-monitoring project and left freely available online, where Tulane PhD student Luke Auld-Thomas came across it "on something like page 16 of Google search".

How many more cities do you think are still hiding under the trees?

Sources:
- Auld-Thomas et al. 2024, "Running out of empty space: environmental lidar and the crowded ancient landscape of Campeche, Mexico", Antiquity 98(401): 1340-1358, doi:10.15184/aqy.2024.148 (open access, CC BY 4.0; lidar figures shown, enlarged and viewed at an angle)
- BBC News, 29 Oct 2024 (his "page 16" quote; "no-one has ever been there")
- Tulane University news, 29 Oct 2024 (his highway quote)
- Fernandez-Diaz et al. 2014, Remote Sensing 6: 9951-10001
The aircraft-and-laser scene is a 3D illustration (not to scale). The closing forest picture is NASA Goddard footage of the Amazon, not the city. Globe: Natural Earth. Synthetic narration.

#maya #archaeology #shorts
```

### Instagram Reels

```
A lost Maya city that, as of 2024, none of the scientists who revealed it had ever set foot in. No known photo. Mapped anyway.
The data came from a 2013 laser survey of a forest in Campeche, Mexico. A PhD student found it "on something like page 16 of Google search". They named the city Valeriana.
How many more cities are still hiding?
Source: Auld-Thomas et al. 2024, Antiquity. Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Closing forest picture is NASA footage of the Amazon, not the city. Synthetic narration.
#maya #archaeology #lidar #history #science
```

### Facebook Reels

```
In 2024 scientists revealed a lost Maya city that none of them had ever set foot in, with no known photo of it. Here's how they mapped it anyway, and how close to a highway it was all along. How many more cities do you think are still hiding under the trees? Source: Auld-Thomas et al. 2024, Antiquity. Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. Closing forest picture is NASA footage of the Amazon, not the city. Synthetic narration.
```

No engagement bait (E2). Every caption fact is in the script and the fact-check. Turn on TikTok's AI-generated content label for the synthetic voice. Mark it not made for kids (E1).

## Needs Saawan

1. **Watch the v4 render** (`maya-city-valeriana-v4.mp4`). Nothing was approved; F1 approval goes on that exact MP4's hash.
2. **The aircraft-and-laser scene (about 0:21–0:41) is still the low-poly 3D.**
3. **"Not one known photo" and "never set foot in" are dated to 2024** on purpose; no later visit or photo was found, but none can be ruled out.
4. **Thumbnails are still revision 1** and should be redone for the new hook.
5. **Shared code copied from the unmerged Tunguska PR** (follow card, globe).
6. **Listen for:** "Auld-Thomas" pronunciation and the closing question's pitch.
