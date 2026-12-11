# DRAFT — Geminids 2026: the meteor shower nobody can fully explain (post Fri 11 Dec 2026)

Status: **draft, not approved, nothing uploaded.** Made 10–11 Dec 2026 (ET) at Saawan's "make it now".

- Script: `script/geminids.txt` (full SOURCES block, including the on-screen claims). Short: `src/shorts/geminids/index.tsx` + `three.tsx`, compositions `geminids-Case` (9:16) and `geminids-CaseWide`.
- Hook: "The Geminid meteor shower peaks this weekend, and nobody can fully explain how it was made." Holds back the answer (an asteroid, not a comet) until 0:33. Opening picture: a night sky with meteors streaming from Gemini.
- Ending: "So is Phaethon a dead comet, or a rock the Sun is cracking apart?" (both options are NASA's own words: "dead comet" / "rock comet"). Then the unvoiced follow end card.
- Video: `geminids-v4.mp4`. Length: 2:01 (117.8 s of voice, then the end card). Voice: Qwen3-TTS channel narrator cloned from `public/vo/voice/huhnestly-narrator.wav`, `--tempo 1.0`, about 158 words a minute. One sentence ("...perhaps six hundred to two thousand years ago") was re-synthesised alone after the fact-check and spliced in at natural speed (no time-stretch). Machine transcript (faster-whisper) matches the script.
- Visuals: real NASA pictures (all-sky camera Geminids, Arecibo radar of Phaethon, comet NEOWISE, Parker Solar Probe's image of the Geminid trail) plus 3D: an orbit diagram drawn to Phaethon's real orbit (a = 1.271 AU, e = 0.890) with Mercury, Venus and Earth, and a 3D Phaethon for the heat, cracks, sodium tail, breakup and DESTINY+ beats. Sizes are not to scale (said in the description, not on screen).
- Fact-check (`factcheck/geminids.json`), independent passes by fresh agents. Pass 1: headline "Named after / the Sun's chariot" was wrong (named after the boy who drove it), now "a Greek myth". Pass 2: "around a thousand years ago" picked one end of a disputed range; now "six hundred to two thousand years ago" (Jewitt & Li 2010 range), tag "600–2,000 YEARS AGO?". Pass 3: **69 of 69 claims confirmed**, spoken and on screen. `npm run lint` passes; `npm run publishable` passes for geminids (it still fails on the older Tunguska quote, unchanged here).

## Thumbnail / cover (asks, does not answer)

- 9:16 cover (TikTok, Instagram, Facebook): `geminids-cover-1080x1920.png`, drawn meteor sky, "GEMINIDS 2026 / UP TO 150 AN HOUR", yellow block "WHAT MAKES THEM?".
- YouTube 16:9 thumbnail: `geminids-youtube-1280x720.jpg` (JPG, 156 KB), NASA's real all-sky Geminid photo, same words.
- YouTube subtitles: `geminids-v4.srt`.

## Captions, ready to paste

Closing question (same everywhere): **Is Phaethon a dead comet, or a rock the Sun is cracking apart?**

### TikTok
The Geminids 2026 peak the night of Dec 13 ☄️ Up to 150 meteors an hour under perfect skies, and they don't come from a comet. So where did all that dust come from?

Is Phaethon a dead comet, or a rock the Sun is cracking apart?

#geminids #geminids2026 #meteorshower #space #astronomy #science #huhnestly

### YouTube Shorts
Title: **Geminids 2026: The Meteor Shower Nobody Can Fully Explain**

Description:
The Geminids 2026 peak the night of December 13–14. Under perfect, dark skies you could see up to 150 meteors an hour; start looking after about 10 p.m. local time, and they keep coming until dawn. Most meteor showers come from comets. The Geminids come from 3200 Phaethon, a 5 km rock that dives closer to the Sun than Mercury. Where all its dust came from is still an open question.

Is Phaethon a dead comet, or a rock the Sun is cracking apart?

Sources:
- NASA Science, "Geminids" (dates, rates, viewing times, Phaethon facts)
- Jewitt & Li (2010), "Activity in Geminid Parent (3200) Phaethon", Astronomical Journal 140, 1519, arXiv:1009.2710
- Zhang et al. (2023), "Sodium Brightening of (3200) Phaethon Near Perihelion", Planetary Science Journal 4, 70, arXiv:2303.17625
- Battams et al. (2020), "Parker Solar Probe Observations of a Dust Trail in the Orbit of (3200) Phaethon", ApJ Supplement 246, 64, arXiv:1912.08838; NASA, "Revealing the Physics of the Sun with Parker Solar Probe" (Dec 2019)
- Kasuga & Jewitt (2008), arXiv:0805.2636; Cukier & Szalay (2023), arXiv:2306.11151; Battams et al. (2025), arXiv:2504.00616
- JAXA/ISAS, DESTINY+ mission page; timeanddate.com (Moon, Dec 2026)
Pictures: NASA/MSFC Meteoroid Environment Office (all-sky camera); Arecibo Observatory/NASA/NSF (Phaethon radar, Dec 2017); NASA/Lauren Hughes (comet NEOWISE, July 2020); NASA/NRL/Parker Solar Probe, Brendan Gallagher and Karl Battams (Geminid trail, Nov 2018). Orbit diagram and Phaethon are 3D illustrations; sizes not to scale.

#geminids #meteorshower #shorts

### Instagram
Geminids 2026 ☄️ Peak night: Dec 13–14. Up to 150 meteors an hour under perfect skies, from a source that isn't a comet. Look up after about 10 p.m.; they keep coming until dawn.

Is Phaethon a dead comet, or a rock the Sun is cracking apart?

Photos: NASA/MSFC, Arecibo/NASA/NSF, NASA/Lauren Hughes, NASA/NRL/Parker Solar Probe. 3D illustrations not to scale.

#geminids #geminids2026 #meteorshower #astronomy #space #science #huhnestly

### Facebook
The Geminid meteor shower peaks this weekend: the night of December 13–14, 2026. Under perfect, dark skies you could see up to 150 meteors an hour. Most showers come from comets, but the Geminids come from a 5 km rock called Phaethon, and scientists still argue about how it made so much dust.

Is Phaethon a dead comet, or a rock the Sun is cracking apart?

Photos: NASA/MSFC, Arecibo/NASA/NSF, NASA/Lauren Hughes, NASA/NRL/Parker Solar Probe. 3D illustrations not to scale.

## Needs Saawan

1. **Post by Sunday 13 Dec.** The hook says "peaks this weekend", which is only true until the peak night (Dec 13–14).
2. **Photo credits are in the captions, not on screen**, following your Dec 8 Maya note. This branch's GUARDRAILS A6 still says credits stay on screen (the change was made on the Maya branch). Say if you want them back on screen for this one.
3. **Length is 2:01.** The easiest cut is the 1983 discovery + name beat (0:28–0:47), or the Parker trail beat.
4. "Every year and a half" rounds NASA's 1.4 years (the tag shows 1.4).
5. Viewing times are local; "a thin Moon sets early" was checked for New York (19% lit, sets 8:42 pm on Dec 13).
6. The 16:9 cut (`geminids-CaseWide`) builds but was not reviewed frame by frame.
