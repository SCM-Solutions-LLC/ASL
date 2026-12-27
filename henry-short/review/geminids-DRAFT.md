# DRAFT — Geminids 2026: the meteor shower nobody can fully explain (post Fri 11 Dec 2026)

Status: **draft, not approved, nothing uploaded.** Made 10–11 Dec 2026 (ET) at Saawan's "make it now".

- Script: `script/geminids.txt` (full SOURCES block, including the on-screen claims). Short: `src/shorts/geminids/index.tsx` + `three.tsx`, compositions `geminids-Case` (9:16) and `geminids-CaseWide`.
- v5 (11 Dec, after Saawan's "looks a bit bland / stronger hook / better question" note):
  - Hook (Saawan's card choice): "Up to a hundred and fifty shooting stars an hour this weekend, and scientists still can't say how this shower was made. That's under perfect skies, more than two a minute." Holds back the asteroid and the dust puzzle. Opening picture: a 3D Earth at night (NASA Black Marble 2016 city lights) with the shower falling over North America, headline "Geminids 2026 / Still a mystery".
  - Ending (Saawan's card choice, reworded for accuracy): "So what do you think broke apart to make all that dust?" Phaethon itself is intact; the sources say an earlier parent body broke up. Card: "What broke apart?", shown over the rock breaking up. Then the unvoiced follow end card.
  - Livelier visuals: cratered, side-lit 3D Phaethon with a heat glow, busier night skies with a tree line, breakup scene at the end.
  - Line 6 now says Phaethon "didn't look like a comet" (headline "1983: / no comet tail"); "wasn't a comet" overstated NASA, which calls it an asteroid or possible "rock comet".
- v6 (11 Dec, Saawan: comet dust not visible, radar hard to see, Parker pointer unclear): the NEOWISE photo now pushes in on the comet; the radar shows 9 clear frames of the rotating rock; the Parker image is cropped on NASA's red arrows with a dashed yellow line tracing the faint trail between them (NASA's own description: the arrows point to the ends of the streak). Fact-check: 68 of 68 confirmed.
- v7 (11 Dec, Saawan: add real past-Geminids video; "instead of asking a question, let's add how you can best see the geminids this weekend"): the video now ends on five spoken viewing tips (night of Dec 13, after about 10, far from city lights, lie back and give your eyes half an hour, thin Moon sets early, until dawn) over real footage: ESO's time-lapse of the 2012 Geminids over the Paranal Observatory in Chile (ESO/Gianluca Lombardi, CC BY 4.0), labelled "REAL FOOTAGE: GEMINIDS 2012, CHILE". No question is spoken any more; it lives only in the captions. The clip's meteors are real but thin, so each recorded streak is held on screen for about half a second (`tools/meteor_hold.py`; nothing is drawn). NASA's "What's Up" meteor clips were checked and not used: their on-frame credits show they belong to other photographers.
  - Two wording changes so every line rests on a source that could be opened on 11 Dec: Phaethon is named "after the character in Greek myth" (NASA's word; was "the boy", which rested on Britannica, blocked that night), and DESTINY+ "is planned to fly past Phaethon" (the papers' word; was "is being built"). JAXA's page, read from the Mac on 11 Dec, lists DESTINY+ under "Developing" with no launch date. Label: "DESTINY+ / JAXA, planned".
  - Fact-check on the v7 script: **25 of 25 claims confirmed**, gate passes.
- v8 (11 Dec, Saawan: meteors in the end footage barely visible; the mid-1800s line "feels like a random part"; "explain what Geminid means"; asked which countries can see them and whether we see Phaethon):
  - New line 3: "They're called Geminids because they seem to shoot out of the constellation Gemini, the Twins."
  - The mid-1800s line now follows the comet-dust lines and leads into: "And they have been growing ever since. Models show their dust trail has been slowly drifting toward Earth's orbit, and the shower is still getting stronger." (Ryabova & Rendtel 2018). No source says why the first sightings were only in the 1800s, so the video does not claim a reason.
  - Tips add "You can see them from almost anywhere on Earth." (NASA: "visible across the globe"). The last line is "And every streak you see is a tiny piece of that dust trail, burning up.", over NASA's all-sky photo. That answers "do we see Phaethon?": no, we see its dust.
  - End footage: each recorded streak is now held about a second and brightened 2.4x. The ESO clip only contains a handful of meteors, so it still is not a "sky full of meteors"; the all-sky photo carries that.
  - Headline "DESTINY+ / planned flyby" (was "going to look").
  - Fact-check on the v8 script: **93 of 93 claims confirmed**, gate passes (third pass; the first two caught the DESTINY+ headline and an unsourced "why so late").
- v9 (11 Dec, Saawan: "the video of the geminids at the end needs to be replaced ... you don't really see much (if any) geminids ... and the ones you do see are in the corner"):
  - The ESO time-lapse is gone. The tips now play over a real photo: NOIRLab's "Geminids Over Kitt Peak National Observatory" (KPNO/NOIRLab/NSF/AURA/R. Sparks, CC BY 4.0), the 2023 peak night over Arizona, labelled "REAL PHOTO: GEMINIDS 2023, ARIZONA / 2 HOURS OF METEORS IN ONE FRAME" for the whole section. It is a stacked photo with a slow camera move, not video: no freely licensed Geminids video with clear, mid-frame meteors was found (ESO's time-lapses, NASA sky-camera videos and Wikimedia Commons were searched).
  - Script wording is unchanged from v8; only the SOURCES note for the ending picture changed.
  - Fact-check on the v9 script: first pass 76 of 77 (the checker could not open noirlab.edu); second fresh pass the same day opened NOIRLab's page and confirmed **53 of 53 claims**, gate passes.
- v11 (11 Dec, Saawan: remove the white headline block, "it takes a lot of space", platform captions do that job): all twenty headline cards (`HeadlineBox`) taken out; tags, labels and the follow card stay. Script, voice and pictures unchanged. Built on the Blender version (v10). Fact-check on the v11 script: **52 of 52 confirmed**, gate passes. Video: `geminids-v11.mp4`, subtitles `geminids-v11.srt`. Note: with the box gone, nothing on screen names the shower until the third spoken line.
- v10 (11 Dec, Saawan: "use blender to fix the 3d animations"): same cut as v9 with the seven Phaethon beats (hero rock, heat, cracks, dust tail, sodium tail, breakup, flyby) replaced by Blender (Cycles) clips from `tools/blender/phaethon.py`, rendered on the Mac. Script and voice unchanged, so the v9 fact-check applies. Known weak spots: the hot rock reads red-orange, the dust tail is faint at phone size, and the scenes are dark with an empty lower third. v9 (code-built rock) is kept for comparison; `BLENDER` in index.tsx switches between them.
- Video: `geminids-v10.mp4` (Blender) or `geminids-v9.mp4`. Length: 2:24.
- Visuals: real NASA pictures (all-sky camera Geminids, Arecibo radar of Phaethon, comet NEOWISE, Parker Solar Probe's image of the Geminid trail) plus 3D: an orbit diagram drawn to Phaethon's real orbit (a = 1.271 AU, e = 0.890) with Mercury, Venus and Earth, and a 3D Phaethon for the heat, cracks, sodium tail, breakup and DESTINY+ beats. Sizes are not to scale (said in the description, not on screen).
- Fact-check (`factcheck/geminids.json`), independent passes by fresh agents. v5 final pass: **67 of 67 claims confirmed**. Earlier: pass 1: headline "Named after / the Sun's chariot" was wrong (named after the boy who drove it), now "a Greek myth". Pass 2: "around a thousand years ago" picked one end of a disputed range; now "six hundred to two thousand years ago" (Jewitt & Li 2010 range), tag "600–2,000 YEARS AGO?". `npm run lint` passes; `npm run publishable` passes for geminids (it still fails on the older Tunguska quote, unchanged here).

## Thumbnail / cover (asks, does not answer)

- 9:16 cover (TikTok, Instagram, Facebook): `geminids-cover-1080x1920.png`, drawn meteor sky, "GEMINIDS 2026 / UP TO 150 AN HOUR", yellow block "WHAT MAKES THEM?".
- YouTube 16:9 thumbnail: `geminids-youtube-1280x720.jpg` (JPG, 156 KB), NASA's real all-sky Geminid photo, same words.
- YouTube subtitles: `geminids-v9.srt`.

## Captions, ready to paste

Question for the comments (same everywhere; in v7 it is in the captions only, not spoken): **So what do you think broke apart to make all that dust?**

### TikTok
The Geminids 2026 peak the night of Dec 13 ☄️ Up to 150 meteors an hour under perfect skies, and scientists still can't say how this shower was made.

So what do you think broke apart to make all that dust?

Photos: KPNO/NOIRLab/NSF/AURA/R. Sparks (CC BY 4.0); NASA.

#geminids #geminids2026 #meteorshower #space #astronomy #science #huhnestly

### YouTube Shorts
Title: **Geminids 2026: The Meteor Shower Nobody Can Fully Explain**

Description:
The Geminids 2026 peak the night of December 13–14. Under perfect, dark skies you could see up to 150 meteors an hour; start looking after about 10 p.m. local time, far from city lights, give your eyes about half an hour to adjust, and they keep coming until dawn. Most meteor showers come from comets. The Geminids come from 3200 Phaethon, a 5 km rock that dives closer to the Sun than Mercury. Its trail holds far more dust than Phaethon gives off today, and how all that dust got there is still an open question.

So what do you think broke apart to make all that dust?

Sources:
- NASA Science, "Geminids" (dates, rates, viewing times, Phaethon facts); NASA/JPL, "What's Up: December 2026" (viewing tips)
- Ryabova & Rendtel (2018), "Increasing Geminid meteor shower activity", MNRAS Letters 475, L77, arXiv:1712.01516
- Jewitt, Li & Agarwal (2013), "The Dust Tail of Asteroid (3200) Phaethon", ApJ Letters 771, L36, arXiv:1306.3741
- Jewitt & Li (2010), "Activity in Geminid Parent (3200) Phaethon", Astronomical Journal 140, 1519, arXiv:1009.2710
- Zhang et al. (2023), "Sodium Brightening of (3200) Phaethon Near Perihelion", Planetary Science Journal 4, 70, arXiv:2303.17625
- Battams et al. (2020), "Parker Solar Probe Observations of a Dust Trail in the Orbit of (3200) Phaethon", ApJ Supplement 246, 64, arXiv:1912.08838; NASA, "Revealing the Physics of the Sun with Parker Solar Probe" (Dec 2019)
- Kasuga & Jewitt (2008), arXiv:0805.2636; Cukier & Szalay (2023), arXiv:2306.11151; Battams et al. (2025), arXiv:2504.00616
- timeanddate.com (Moon, Dec 2026)
Real photo of the 2023 Geminids over Kitt Peak, Arizona: KPNO/NOIRLab/NSF/AURA/R. Sparks (CC BY 4.0, noirlab.edu), two hours of meteors stacked in one frame. Other pictures: NASA Earth Observatory (Black Marble 2016 night lights, used on a 3D Earth); NASA/MSFC Meteoroid Environment Office (all-sky camera); Arecibo Observatory/NASA/NSF (Phaethon radar, Dec 2017); NASA/Lauren Hughes (comet NEOWISE, July 2020); NASA/NRL/Parker Solar Probe, Brendan Gallagher and Karl Battams (Geminid trail, Nov 2018). Opening Earth, orbit diagram and Phaethon are 3D illustrations; meteors drawn oversized, sizes not to scale.

#geminids #meteorshower #shorts

### Instagram
Geminids 2026 ☄️ Peak night: Dec 13–14. Up to 150 meteors an hour under perfect skies, and scientists still can't say how this shower was made. Look up after about 10 p.m.; they keep coming until dawn.

So what do you think broke apart to make all that dust?

Geminids 2023 photo: KPNO/NOIRLab/NSF/AURA/R. Sparks (CC BY 4.0). Other photos: NASA Earth Observatory, NASA/MSFC, Arecibo/NASA/NSF, NASA/Lauren Hughes, NASA/NRL/Parker Solar Probe. 3D illustrations not to scale.

#geminids #geminids2026 #meteorshower #astronomy #space #science #huhnestly

### Facebook
The Geminid meteor shower peaks this weekend: the night of December 13–14, 2026. Under perfect, dark skies you could see up to 150 meteors an hour. Most showers come from comets, but the Geminids come from a 5 km rock called Phaethon, and scientists still argue about how it made so much dust.

So what do you think broke apart to make all that dust?

Geminids 2023 photo: KPNO/NOIRLab/NSF/AURA/R. Sparks (CC BY 4.0). Other photos: NASA Earth Observatory, NASA/MSFC, Arecibo/NASA/NSF, NASA/Lauren Hughes, NASA/NRL/Parker Solar Probe. 3D illustrations not to scale.

## Needs Saawan

1. **Post by Sunday 13 Dec.** The hook says "this weekend", which is only true until the peak night (Dec 13–14).
2. **Photo credits are in the captions, not on screen**, following your Dec 8 Maya note. This branch's GUARDRAILS A6 still says credits stay on screen (the change was made on the Maya branch). Say if you want them back on screen for this one.
3. **Length is 2:23**, up from 1:58 in v6. Each added explanation costs about 5 s. If it drags, cut the myth line and the DESTINY+ line (about 12 s). The easiest cut is the 1983 discovery + name beat, or the Parker trail beat.
4. v10 uses Blender clips for the rock; v9 keeps the code-built rock. Pick whichever reads better on your phone.
5. "Every year and a half" rounds NASA's 1.4 years (the tag shows 1.4).
6. Viewing times are local; "a thin Moon sets early" was checked for New York (19% lit, sets 8:42 pm on Dec 13).
7. **The ending is a real photo, not video.** It is a two-hour stack, which the label says.
8. The 16:9 cut (`geminids-CaseWide`) builds but was not reviewed frame by frame.
