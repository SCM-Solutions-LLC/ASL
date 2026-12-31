# DRAFT: the jet that ran out of fuel (Fri 1 Jan 2027)

Status: **draft, not approved, not posted.** Version 5. Length: 2:02 (voice 1:59, then a silent follow card).

Closing question (same on every platform): **So what's a small mistake you made that turned into a huge problem?**

## Needs Saawan

1. **Watch it and say yes or what to change.** Nothing is uploaded until you approve this exact video.
2. **Full-size render.** This draft was rendered at half size in the cloud and enlarged. After you approve the picture, a sharp 1080 x 1920 version can be rendered on your Mac.
3. **Real name, invented clay figure.** Captain Robert Pearson is named on screen, as in the public inquiry. I followed your choice for the particle accelerator short: real name, no likeness.
4. **"Metric mix-up" is avoided on purpose.** The inquiry calls that label "simplistic and inaccurate". Its point: the error was made turning litres into a weight, and the blank gauges, missing training and poor communication mattered too. The video says the gauges weren't working and that the crew were given the number for pounds, and it blames nobody. Please keep "metric mix-up" out of titles and replies.
5. **Two simplifications.** "The crew" who did the math includes ground staff. The inquiry's summary gives 1.77 for both airports; its detailed evidence gives 1.78 at the second one.

## Changed from version 4 (Saawan's note of Dec 30, 11:04 PM ET)

- **More people in the airplane:** the cabin near the start now shows sixteen passengers with different faces and clothes, in four full rows, instead of about four.
- **A second passenger scene:** the same people, worried, just before the landing (0:36 to 0:37). It takes the second half of the approach shot.
- **No pointing hand:** the hand and its tapping sounds are gone from the dashboard scene (0:51). The view moves in slowly on the three dark fuel windows instead.
- Script, voice, length and every other scene are unchanged.

## Files

- Video: `out-of-fuel-jet-v5.mp4`
- 9:16 cover: `out-of-fuel-jet-cover-1080x1920-v2.jpg`, headline "THEY CHECKED THE FUEL TWICE"
- YouTube thumbnail: `out-of-fuel-jet-youtube-1280x720-v2.jpg`, same headline
- Subtitles for YouTube: `out-of-fuel-jet-v5.srt`
- Upload settings: not made for kids; turn on TikTok's "AI-generated content" label (synthetic voice).

## Captions, ready to paste

### TikTok
A passenger jet with 69 people on board is about to run out of fuel in the middle of a flight. The crew had checked it. Twice. ✈️

What's a small mistake you made that turned into a huge problem?

#aviation #history #science #truestory #planes #huhnestly

### YouTube Shorts
Title: **How Did This Jet Run Out of Fuel Mid-Flight? #aviation #history #shorts**

Description:
On July 23, 1983, Air Canada Flight 143 lost both engines at 35,000 feet with 69 people on board. The crew had checked the fuel by hand before takeoff, twice. Sixteen years later, the same kind of mistake cost NASA a spacecraft at Mars. So what did everyone miss?

What's a small mistake you made that turned into a huge problem?

Sources:
- Final Report of the Board of Inquiry into the Air Canada Boeing 767 C-GAUN accident, Gimli, Manitoba, July 23, 1983 (Mr. Justice George H. Lockwood, 1985), copy hosted by the US Federal Aviation Administration
- NASA Lessons Learned 641: Mars Climate Orbiter Mishap Investigation Board, Phase I Report (1999)
- NIST Special Publication 811 (pound and kilogram)

Music: "GSF Discovery" by vitalezzz (CC0). Scenes are clay-style 3D illustrations, not to scale. The figures are not likenesses of real people, and the staging is invented, including the sparks at the nose and the glow around the spacecraft. Synthetic narration.

#aviation #history #shorts

### Instagram
A jet full of people and a spacecraft on its way to Mars, sixteen years apart. Both were caught out by the same kind of small mistake. ✈️🚀

What's a small mistake you made that turned into a huge problem?

#aviationhistory #historyfacts #sciencefacts #planes #truestory #huhnestly

### Facebook
On July 23, 1983, a passenger jet lost both engines six miles up. The crew had checked the fuel by hand before takeoff, twice. Sixteen years later, the same kind of mistake cost NASA a spacecraft at Mars.

What's a small mistake you made that turned into a huge problem?

## Checks

- Fact-check: 45 of 45 claims confirmed by a separate checker that had not seen the script being written (`factcheck/out-of-fuel-jet.json`).
- Voice: "warm storyteller", the male narrator Saawan picked on 28 Dec. Synthetic, cloned with Qwen3-TTS, 184 words a minute with the pauses. The speech check matched 359 of the 365 words directly.
- What it teaches: a number means nothing without its unit. The figure 1.77 turns litres of jet fuel into pounds; for kilograms it is about 0.8.
- Two source sites are blocked from the cloud (faa.gov and cbc.ca). Both were read through a web reader instead.
- Video file: 1080 x 1920, 30 frames a second, 3,650 frames, no frozen stretches of half a second or more, loudness -14.5 LUFS. SHA-256 `5418692898447b123c41a199236dcbb175855c81c4e8e393721cd8a20f3240bd`.
- The "Render short" workflow covers Remotion shorts only. This one is made in Blender and cut with ffmpeg: `kit_src/out-of-fuel-jet/edit/render.sh`, then `edit/build.py`.
