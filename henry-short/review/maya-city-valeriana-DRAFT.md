# DRAFT — The lost Maya city Valeriana (Wed Dec 9, 2026 slot)

Not approved, not uploaded. Nothing in this branch posts anywhere (GUARDRAILS F1).

**Revision 2 (Dec 8, Saawan's notes; history only, superseded: the 6,764 count and the Elizabeth Graham line are not in the current cut):** more 3D, a much stronger hook than the drawn search page, livelier narration, and a 6,764 section that is engaging and not covered by the headline box. Saawan chose 3D over the canopy photo, so the photo placeholder is gone. Render: `maya-city-valeriana-v2.mp4` (new file name).

- **Short:** `maya-city-valeriana`, composition `maya-city-valeriana-Lidar` (9:16). A 16:9 cut `maya-city-valeriana-LidarWide` also exists.
- **Length:** 127.2 s (2:07; the last word ends at about 123.6 s, then the follow card, which is not voiced). Under 3 minutes (E5). No burned-in captions.
- **Voice:** Qwen3-TTS 1.7B Base clone of the channel narrator (A1 reference), one sentence per request, `--tempo 1.0`, 158 wpm. faster-whisper (base.en) transcript matches the script (ratio 0.94); differences are spellings (16, 6 764, organization, ball court, Auld) plus "slipped/bounced" and "blocks", which may be mishearings. Closing question checked with librosa pyin: a gentle rise at the end, no awkward lift.
- **Music:** `discovery` bed (CC0, already in the repo). Since v13 (owner, Dec 15: "increase the music a little bit so that its easier to hear but not loud enough for it to be competing agains the voiceover") the bed under the voice is at 0.25 instead of 0.18 for this short only (`musicUnderVoice`), about 3 dB louder. Measured on the two mixes over the first 118 s: voice about -15 LUFS, music about -30 LUFS in v12 and -27 LUFS in v13, so the music stays about 12 dB under the voice; peak -1.5 dB. The level after the voice ends is unchanged.
- **Sources:** the open-access paper (Auld-Thomas et al. 2024, *Antiquity*, doi:10.15184/aqy.2024.148, CC BY 4.0) for every scientific claim; BBC (29 Oct 2024) and Tulane (29 Oct 2024) only for his own words and role; Elizabeth Graham (Naked Scientists, 1 Nov 2024) for "you can walk right past" ruins; Fernandez-Diaz et al. 2014 (*Remote Sensing*) for pulses reaching the ground. Full SOURCES block in `script/maya-city-valeriana.txt`.
- **The angle (B2):** the top versions stop at "student finds city on Google". This one explains why nobody saw it (lidar collected for forest monitoring, not archaeology) and corrects the most-repeated number: **6,764 structures is the whole 122 km² survey, not the city.** Valeriana's block has 1,732.
- **Fact-check (A7):** gate passes (`factcheck/maya-city-valeriana.json`). Revision 2 was re-checked from scratch by two fresh checkers: the first made one fix ("archaeologists say ... never see them" overstated a single archaeologist's "sometimes"; now "In forest like this, one archaeologist says, you can walk right past really large ruins without seeing them"), and the second confirmed all 29 spoken and on-screen claims. Revision 1 had five passes. Fixes they forced: "a plane" became "an aircraft"; "put online, free for anyone" became "made freely available, online"; "he found" became "he and his colleagues found"; "houses filling every corner of the block" became "dense houses linking it all together"; a "some reports say" line was cut (no report cited); the tag "THOUSANDS OF BUILDINGS" over Block 2 became "THIS BLOCK: 1,732"; the thumbnail went from "WAS HIDING ON PAGE 16" to "HID IN DATA… ON ~PAGE 16"; "a city no one had mapped" became "a city unknown to scientists"; and the Figure 10 pointer was moved onto the authors' star. `npm run lint` and `npm run publishable` pass.

**Revision 5 (Dec 8, Saawan's notes on v4):** no flat map fly-over; polished 3D instead, including how the city may have looked. Every scene is now a Blender render (Cycles, made on Saawan's Mac, CC0 Poly Haven textures and sky). The real scan appears once, as proof. New ending line (approved by Saawan): would scientists go? Render: `maya-city-valeriana-v5.mp4`, 1:44.

- **Fact-check (A7), revision 5:** gate passes, 42 of 42 claims confirmed. The new ending took three checker rounds: the first wording framed his BBC answer as the reason no one had gone, and the present tense implied the city is still unvisited today; the line is now dated 2024 and includes INAH's (Mexico's heritage institute) planned visit (INAH Boletín 676).
- **Voice:** re-recorded with the same Qwen3 clone, 100.9 s.

**Revision 6 (Dec 9-10, Saawan's notes on v5):** v5's 3D was blurry (rendered at 720 wide and upscaled), so every clip is re-rendered at native 1080x1920. The structures section is slower and reads as full sentences with a bridge line ("In the scan, they could make out all the hallmarks of a Maya capital..."); "E-group" is replaced by plain words ("a group of buildings laid out in an early Maya style", tag "EARLY-STYLE BUILDINGS?"); the highway distance is given (centre within about 3 km of the highway, measured on the paper's Figure 3 as an upper bound, because the road runs off the edge of that map; ancient buildings right beside the road) and counted out on screen during the forest crossing; the opening pyramid outline is complete; the closing forest fills with glowing outlines of imagined cities; and the hook gains a second tease chosen by Saawan ("And where it was hiding is even stranger."). Render: `maya-city-valeriana-v6.mp4`, 2:03 (119.3 s of voice + follow card).

- **City model corrected (Dec 9):** the first v6 city had a pyramid inside a courtyard that the paper's Figure 4 shows flat and empty (my misreading, caught by the fact-checker). The model now follows the figure: two quadrangles of range buildings round open courts joined by a walled causeway, a temple on the central mound at the head of the plaza, the ballcourt, the dam and reservoir, and the E-Group (pyramid on its west mound facing a long east platform). The opening outline stands over the E-Group mound. Under "THE REAL LASER SCAN" the ground is the figure alone.
- **Fact-check (A7), revision 6:** gate passes, 77 of 77 claims confirmed on the sixth pass (`factcheck/maya-city-valeriana.json`). The fifth pass failed only the highway distance: "roughly three kilometres" was a single figure the paper's map cannot give, because the road runs off its edge (2.6 to 3.0 km depending on its course). That one sentence was re-recorded as "within about three kilometres of" and spliced into the same span; the tracker now ends on "within about 3 km" and the headlines over that stretch follow the picture ("Not deep in / the wilderness", "Buildings right / beside the highway", "People farm / among the ruins"). BBC, Tulane and INAH pages are blocked from the cloud, so their sentences were confirmed word for word on Saawan's Mac. No published estimate exists of how many Maya cities remain unfound, so none is given. The BBC's "15 minutes hike from a major road" is not used; the paper's own map is. The "known photo" headline carries its date ("2024: not one / known photo").
- **Voice:** same Qwen3 clone, re-recorded with the tease line; two short holds added so each structure is on screen as it is named.

**Revision 7 (Dec 10, Saawan's notes on v6):** the highway sentence had a doubled, alien-sounding voice (my splice had sped it up 3% with a tool that smears speech); it is now laid in at natural speed. The farming quote ended on a rising pitch like a question; a new take that falls is used, with a pause before "So would scientists go?". New line before the closing question, at Saawan's request (where else the method has found things): "And it isn't only the Maya. The same kind of scan has mapped one of the Khmer Empire's first capitals in Cambodia, and pyramids up to twenty-two metres tall in the Bolivian Amazon." (Chevance et al. 2019, Antiquity; Prümers et al. 2022, Nature; both open access), shown on a turning globe. Length is now 2:15.

**Revision 8 (Dec 10, Saawan's notes on v7):** the tease "And where it was hiding is even stranger" came about 20 seconds in, too late for a hook. Two hook lines are cut ("Not one known photo of it existed." and "Yet they had mapped its pyramids, its plazas, even its ballcourt."), so the tease lands at about 9 seconds and the video is about 8 seconds shorter; nothing was re-recorded. The city scenes now have people (a market in front of the temple, a ballgame, people fetching water, walkers), the highway has cars, and the buildings, ground and air have more texture and depth. The people are illustrative and sourced to Calakmul's murals of daily life and to ballplayer figurines (see the script's SOURCES). Render: `maya-city-valeriana-v8.mp4`, 2:07.

- **Fact-check (A7), revision 8:** gate passes, 79 of 79 claims confirmed (`factcheck/maya-city-valeriana.json`, Dec 11-14). Three wording fixes on the way, all in captions or SOURCES, none in the video: the people are credited to Calakmul's murals of daily life (the paper as read does not call them market scenes) and to ballplayer figurines; captions now say "the researchers said no known pictures of it existed" (it rests on one BBC sentence); and the YouTube credit line names Poly Haven and MakeHuman without a licence claim. The Bolivia globe pin is documented as a department-level marker inside Beni (Natural Earth). BBC, Tulane, INAH, Woodwell and the two PNAS papers were checked from saved copies because the cloud cannot open those sites.

**Revision 9 (Dec 13-14, Saawan's notes on v8):** "The people in the video look very awkward and some are actually sliding." The walkers were frozen poses pushed along the ground, the ballplayers drifted sideways and standing figures swivelled. Saawan chose "Keep only people who stay in place": every figure now holds one pose (a frozen moment), the walkers are gone, people stand in small groups, and the ballplayers crouch ready with the ball on the court floor (no frozen strike, nothing hanging in the air). The white headline box is switched off at Saawan's choice, as on the Geminids short; the yellow tags, name plates and cards stay. The opening now starts on the city (temple and market, then the whole city fading back to forest) before the misty forest and outline, because without the headline box the old opening was six seconds of fog; this was my recommended option on a card that was still open when v9 was rendered, and it is one switch (`COLD_OPEN`) to undo. Render: `maya-city-valeriana-v9.mp4`, 2:07.

**Revision 10 (Dec 14, Saawan's note on v9):** "The beginning of this video had too much movement and needs to be a little calmer because it can be overhwhelming". The v9 opening was three moving shots in six seconds. It is now one still picture of the temple and its market, pushed in very slowly, with a single slow dissolve into the misty forest, where the outline starts to draw in the pause before the question and holds through it. The globe that follows now arrives almost in place (a short turn and a small push) and no longer swings and zooms. The label on the opening picture is now on from the very first frame and fades with the picture, and a small dot that sat on the globe at the pin's position before the place was named is gone. Nothing else changed: same voice-over, wording, labels and later pictures. Render: `maya-city-valeriana-v10.mp4`, 2:07.

**Revision 11 (Dec 14, Saawan's notes on v10):** "i don't like the begining of the video. i think we should keep the panning of the forest and then add the outline." The opening is the forest pan again, and the outline now starts to draw as the question begins. The tease "And where it was hiding is even stranger" followed by "Campeche, Mexico" was "confusing": it sounded as if the place answered it, when the payoff is the highway. Saawan chose the re-wording "And the strangest part is what was right next to it." (one line re-recorded with the same voice). "i also want to see the people walking and moving": the people walk again, this time taking real steps, and the others move in place; Saawan saw two motion tests first and said to continue. The "TEMPLE PYRAMID" and "DAM: A RESERVOIR" tags moved so that they no longer cover the people. Render: `maya-city-valeriana-v11.mp4`.

**Revision 13 (Dec 15):** sound only. `maya-city-valeriana-v13.mp4` is the v12 picture stream copied unchanged (same stream hash) with the louder music bed; words, labels, captions and the subtitles file are the same as v12.

**Revision 12 (Dec 14, Saawan's note on v11):** "i don't think we need the occasional white captions on the bottom of the screen as i will be adding captios to all of the videos". The two white bottom labels, "HOW IT MAY HAVE LOOKED" and "TODAY", are off (`ERA_LABELS = false`). The yellow tags, name plates, distance readout and globe labels stay. The captions and descriptions still say the city is a reconstruction. Render: `maya-city-valeriana-v12.mp4`.

- **Fact-check (A7), revision 12:** gate passes, 73 of 73 claims confirmed (Dec 14). A fresh checker compared v12 with v11: the only change in the picture is the two labels, the sound is identical, and the reconstruction is still stated in every caption and description (A6).

- **Fact-check (A7), revision 11:** gate passes, 70 of 70 claims confirmed (`factcheck/maya-city-valeriana.json`, Dec 14). A fresh checker examined the whole video, the thumbnails and every caption (66 of 68 confirmed; two fixes: a stray white dot on the second globe, removed, and one note that still listed a headline as on screen). A second fresh checker compared the corrected render with the first and confirmed the fixes and the re-worded YouTube and Facebook teases.

- **Fact-check (A7), revision 10:** gate passes, 83 of 83 claims confirmed (`factcheck/maya-city-valeriana.json`, Dec 14). Fresh checkers examined the changed frames (the first 15.6 seconds; the rest of the picture and all of the audio are unchanged from v9) and the changed source notes. It took four passes: one on the opening label's timing (fixed in the picture), two on how the notes described when the outline draws (notes corrected; the outline starts in the pause before the question, not on it).
- **Fact-check (A7), revision 9:** gate passes, 78 of 78 claims confirmed on a fresh full pass of the v9 frames (`factcheck/maya-city-valeriana.json`, Dec 14). No wording had to change.

## Title

Scientists Mapped a Lost Maya City They Had Never Set Foot In

## Thumbnails

In the drafts folder:
- `cover-v8-1080x1920.png` (TikTok/Reels/Shorts cover) and `youtube-v8-1280x720.jpg` (JPG), from the revision 8 city (no people in the frame): "THEY MAPPED A LOST CITY… NONE OF THEM HAD SET FOOT IN IT / SO HOW?" over a render of the central temple from the reconstruction, tagged "HOW IT MAY HAVE LOOKED". The method is held back.
- On Dec 15 a version with the market people in front of the temple was made at the owner's choice (`cover-v12-1080x1920.png`, `youtube-v12-1280x720.jpg`) and dropped the same day at the owner's request ("the people are very small so i think we can remove the poeple from both covers"). The v8 pictures are the current thumbnails; the v12 files stay in the drafts folder unused.
- **Fact-check (A7), Dec 15:** gate passes, 83 of 83 claims confirmed after the thumbnails went back to the v8 pictures. Corrected in `public/SOURCES.json` on the way: the paper's third author is Velázquez Morlet (it had read "Morlet A.S."), the building at the centre is called the central temple (the "large pyramid" left the model on Dec 9), and two notes took the checker's wording (the city clip's light is low and warm, not late morning; the label-free Figure 4 copy also had its darkest shadow pixels lightened). While the v12 pictures were checked, one sentence in the script's SOURCES was corrected, and the correction stays because it also describes the video's market: it had said the stalls stand on ground Figure 4 shows open, but the figure shows several small low raised shapes on that strip, which the reconstruction leaves out (all but one, traced into a thatched house at the strip's corner).

## Structure and visuals (revision 12, 2:07; no headline box, so the quoted headlines below are no longer on screen)

1. Hook: a slow pan over misty forest; as the question starts (about 6.8 seconds) a white outline of a complete stepped pyramid draws itself over the trees and holds through the question. Then the globe at about 9.5 seconds, with the tease heard from about 10 seconds.
2. Survey aircraft at low level; its laser sweeps the canopy and a scanned strip grows behind it.
3. Through the leaves: the canopy dissolves into a point cloud ("FREE ONLINE").
4. The real laser scan (the paper's Figure 4 relief, "THE REAL LASER SCAN"), then the city rises from it (the white label "HOW IT MAY HAVE LOOKED" is off since revision 12).
5. The city in its day, one structure at a time, with people who move (a market in front of the temple where some walk across the plaza, porters with a basket or jar on the back among them, and the rest move on the spot; ballplayers crouched ready, shifting their weight; people standing at the reservoir): "TEMPLE PYRAMID", "PLAZAS AND CAUSEWAY", "BALLCOURT", "DAM: A RESERVOIR", "EARLY-STYLE BUILDINGS?".
6. "VALERIANA"; it dissolves to the same ground today (no "TODAY" label since revision 12): a flight across the forest with a distance counter running from "CITY CENTRE" to "HIGHWAY" (ending on "within about 3 km"), then "THE HIGHWAY" with cars, a pickup and a bus driving on it, mounds beside the road, farm clearings.
7. Rise over the forest: "2024: a visit / was planned" with a name plate for INAH, Mexico's heritage institute; glowing outlines of imagined cities light up one by one; the globe turns to "Phnom Kulen / Cambodia" and "Llanos de Mojos / Bolivia" ("Not only / the Maya"); back to the forest for the closing question card; follow card (not voiced).

## Captions

### TikTok

```
In 2024 scientists revealed a lost Maya city none of them had ever set foot in. The researchers said no known pictures of it existed 🌳
So how did they map it? And the strangest part is what was right next to it.
How many more cities do you think are still hiding under the trees?
Source: Auld-Thomas et al. 2024, Antiquity (open access). Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. The 3D scenes are illustrations, not to scale. The city is a reconstruction of how it may have looked, laid out on the authors' scan; the people in it are illustrative, based on daily life painted at Calakmul, another Maya city, and on ancient ballplayer figurines, not on finds at Valeriana; the scan's 3D relief is computed from the published image's shading, not measured heights; the glowing outlines at the end are imagined, not real sites. Synthetic narration.
#maya #archaeology #lidar #history #mexico
```

### YouTube Shorts

Title: Scientists Mapped a Lost Maya City They Had Never Set Foot In

Description:
```
In 2024, scientists revealed a lost Maya city in Campeche, Mexico, that none of them had ever set foot in. The researchers said no known pictures of it existed. So how did they map it, and what was right next to it?

How many more cities do you think are still hiding under the trees?

Sources:
- Auld-Thomas et al. 2024, "Running out of empty space: environmental lidar and the crowded ancient landscape of Campeche, Mexico", Antiquity 98(401): 1340-1358, doi:10.15184/aqy.2024.148 (open access, CC BY 4.0; Figure 4 shown as 3D relief)
- BBC News, 29 Oct 2024 (his "page 16" quote; "no-one has ever been there")
- Tulane University news, 29 Oct 2024 (his highway quote)
- Fernandez-Diaz et al. 2014, Remote Sensing 6: 9951-10001
- INAH Boletín 676 (2024): planned visit
- Chevance et al. 2019, Antiquity 93(371): 1303-1321, doi:10.15184/aqy.2019.133 (Cambodia: an early Khmer capital mapped by laser scanning)
- Prümers et al. 2022, Nature 606: 325-328, doi:10.1038/s41586-022-04780-4 (Bolivian Amazon: pyramids up to 22 m tall)
- Carrasco Vargas, Vázquez López & Martin 2009, PNAS 106(46): 19245-19249, doi:10.1073/pnas.0904374106 (murals of daily life at Calakmul: people serving, carrying and exchanging food and goods; basis for the people shown)
- Blomster 2012, PNAS 109(21): 8020-8025, doi:10.1073/pnas.1203483109 (the Mesoamerican ballgame; basis for the ballplayers shown)
All 3D scenes are illustrations made in Blender, not to scale (the aircraft, the visible laser, the point clouds and the opening pyramid outline included). The city in its day is a reconstruction of how it may have looked, laid out on the authors' lidar plan (Figure 4); the people in it are illustrative, drawn from scenes of daily life painted at Calakmul (Carrasco Vargas et al. 2009) and ballplayer figurines (Blomster 2012), not from finds at Valeriana; the cars on the highway are generic; the scan's 3D relief is computed from the published image's shading, not measured heights; the glowing city outlines at the end are imagined shapes, not real sites. The highway distance (within about 3 km of the city centre) is measured on the paper's Figure 3, where the road runs off the edge of the map. Trees, surface textures and sky: Poly Haven. Figures: MakeHuman. Synthetic narration.

#maya #archaeology #shorts
```

### Instagram Reels

```
A lost Maya city that, as of 2024, none of the scientists who revealed it had ever set foot in. No known pictures of it, the researchers said. Mapped anyway.
So how? And the strangest part is what was right next to it.
How many more cities are still hiding?
Source: Auld-Thomas et al. 2024, Antiquity. Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. The 3D scenes are illustrations, not to scale. The city is a reconstruction of how it may have looked, laid out on the authors' scan; the people in it are illustrative, based on daily life painted at Calakmul, another Maya city, and on ancient ballplayer figurines, not on finds at Valeriana; the scan's 3D relief is computed from the published image's shading, not measured heights; the glowing outlines at the end are imagined, not real sites. Synthetic narration.
#maya #archaeology #lidar #history #science
```

### Facebook Reels

```
In 2024 scientists revealed a lost Maya city that none of them had ever set foot in; the researchers said no known pictures of it existed. Here's how they mapped it anyway, and what was right next to it all along. How many more cities do you think are still hiding under the trees? Source: Auld-Thomas et al. 2024, Antiquity. Lidar images: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0. The 3D scenes are illustrations, not to scale. The city is a reconstruction of how it may have looked, laid out on the authors' scan; the people in it are illustrative, based on daily life painted at Calakmul, another Maya city, and on ancient ballplayer figurines, not on finds at Valeriana; the scan's 3D relief is computed from the published image's shading, not measured heights; the glowing outlines at the end are imagined, not real sites. Synthetic narration.
```

No engagement bait (E2). Every caption fact is in the script and the fact-check. The TikTok, Instagram and Facebook openings hold back the method and the place, and the YouTube opening holds back the method but names the place, Campeche, Mexico (owner rule, Dec 4); the YouTube source list necessarily names the method further down. Turn on TikTok's AI-generated content label for the synthetic voice. Mark it not made for kids (E1).

## Needs Saawan

1. **Watch the v13 render** (`maya-city-valeriana-v13.mp4`: the v12 picture with the music a little louder). Nothing is approved; F1 approval goes on that exact MP4's hash.
2. **Length:** v4 was 1:27, v7 was 2:15, v8 to v13 are 2:07. The additions were all requested, but it is still long for a short.
3. **"Never set foot in" and the visit are dated to 2024** on purpose; no later visit was found, but one can't be ruled out.
4. **Shared code copied from the unmerged Tunguska PR** (follow card).
5. **Listen for:** "Auld-Thomas" pronunciation, the two added pauses in the structures list, and the closing question's pitch.
