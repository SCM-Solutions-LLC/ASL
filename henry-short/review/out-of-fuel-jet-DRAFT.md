# DRAFT: the jet that ran out of fuel (Fri 1 Jan 2027)

Status: **draft, not approved, not posted.** Version 3. Length: 1:51 (voice 1:48, then a silent follow card).

Closing question (same on every platform): **So what's a small mistake you made that turned into a huge problem?**

## Needs Saawan

1. **Watch it and say yes or what to change.** Nothing is uploaded until you approve this exact video.
2. **Full-size render.** This draft was rendered at half size in the cloud and enlarged. After you approve the picture, a sharp 1080 x 1920 version can be rendered on your Mac.
3. **Real name, invented clay figure.** Captain Robert Pearson is named on screen, as in the public inquiry. I followed your choice for the particle accelerator short: real name, no likeness.
4. **"Metric mix-up" is avoided on purpose.** The inquiry calls that label "simplistic and inaccurate". Its point: the error was made turning litres into a weight, and the blank gauges, missing training and poor communication mattered too. The video says the gauges weren't working and that the crew were given the number for pounds, and it blames nobody. Please keep "metric mix-up" out of titles and replies.
5. **Two simplifications.** "The crew" who did the math includes ground staff. The inquiry's summary gives 1.77 for both airports; its detailed evidence gives 1.78 at the second one.

## Changed from version 2 (Saawan's notes of Dec 30)

- **Opening:** one fact at a time, for someone who has never heard of this. "This passenger jet is about to run out of fuel in the middle of a flight."
- **Less about the plane, more about NASA:** the Mars spacecraft now fills more than a third of the story instead of a few seconds, with ten new scenes (launch, thrusters, control room, two programs, the two paths past Mars).
- **Hands and clipboards:** the clipboards are rebuilt and held by the edge. Every shot with people was measured for overlaps before rendering.
- **More detail:** sewn shirts with pockets, cuffs, buttons, belts, badges and shoulder stripes, combed hair, a control room with keyboards, mugs and screens.
- **Closing question:** now something anyone can answer from their own life.

## Files

- Video: `out-of-fuel-jet-v3.mp4`
- 9:16 cover: `out-of-fuel-jet-cover-1080x1920-v2.jpg`, headline "THEY CHECKED THE FUEL TWICE"
- YouTube thumbnail: `out-of-fuel-jet-youtube-1280x720-v2.jpg`, same headline
- Subtitles for YouTube: `out-of-fuel-jet-v3.srt`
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

Music: "GSF Discovery" by vitalezzz (CC0). Scenes are clay-style 3D illustrations, not to scale. The figures are not likenesses of real people, and the staging is invented. Synthetic narration.

#aviation #history #shorts

### Instagram
A jet full of people and a spacecraft on its way to Mars, sixteen years apart. Both were caught out by the same kind of small mistake. ✈️🚀

What's a small mistake you made that turned into a huge problem?

#aviationhistory #historyfacts #sciencefacts #planes #truestory #huhnestly

### Facebook
On July 23, 1983, a passenger jet lost both engines six miles up. The crew had checked the fuel by hand before takeoff, twice. Sixteen years later, the same kind of mistake cost NASA a spacecraft at Mars.

What's a small mistake you made that turned into a huge problem?

## Checks

- Fact-check: 43 of 43 claims confirmed by a separate checker that had not seen the script being written (`factcheck/out-of-fuel-jet.json`).
- Voice: "warm storyteller", the male narrator Saawan picked on 28 Dec. Synthetic, cloned with Qwen3-TTS, 187 words a minute with the pauses. The speech check matched 331 of the 336 words directly.
- What it teaches: a number means nothing without its unit. The figure 1.77 turns litres of jet fuel into pounds; for kilograms it is about 0.8.
- Two source sites are blocked from the cloud (faa.gov and cbc.ca). Both were read through a web reader instead.
- Video file: 1080 x 1920, 30 frames a second, 3,323 frames, no frozen stretches of half a second or more, loudness -14.5 LUFS. SHA-256 `f0d477a136cf33721a3a8852f3a1ce53a971fdb85ab18a77bd79481c89f09c57`.
- The "Render short" workflow covers Remotion shorts only. This one is made in Blender and cut with ffmpeg: `kit_src/out-of-fuel-jet/edit/render.sh`, then `edit/build.py`.
