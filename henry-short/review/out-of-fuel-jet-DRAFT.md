# DRAFT: the jet that ran out of fuel (Fri 1 Jan 2027)

Status: **draft, not approved, not posted.** Length: 1:42 (voice 1:39, then a silent follow card).

Closing question (same on every platform): **If your gauges were blank, but the math said you had enough, would you have taken off?**

## Needs Saawan

1. **Watch it and say yes or what to change.** Nothing is uploaded until you approve this exact video.
2. **Full-size render.** This draft was rendered at half size in the cloud and enlarged. After you approve the picture, a sharp 1080 x 1920 version can be rendered on your Mac.
3. **Real name, invented clay figure.** Captain Robert Pearson is named on screen, as in the public inquiry. I followed your choice for the particle accelerator short: real name, no likeness.
4. **Left out on purpose:** some accounts, CBC's among them, say go-cart races were running on the runway that day. The inquiry only says that part of the runway had become a drag strip, with families camping just beyond it, so the video says that.
5. **Expect this comment:** "They were not allowed to fly with blank gauges." The inquiry does cover a misunderstanding about whether the jet could legally leave. The video asks the question and does not claim it was legal.

## Changed from the calendar

The calendar hook said the jet ran out of fuel at 41,000 feet. The inquiry puts the first warning at 41,000 feet and both engines out at 35,000 feet, so the hook now says 35,000.

## Files

- Video: `out-of-fuel-jet-v1.mp4`
- 9:16 cover: `out-of-fuel-jet-cover-1080x1920.jpg`, headline "THEY CHECKED THE FUEL TWICE"
- YouTube thumbnail: `out-of-fuel-jet-youtube-1280x720.jpg`, same headline
- Subtitles for YouTube: `out-of-fuel-jet.srt`
- Upload settings: not made for kids; turn on TikTok's "AI-generated content" label (synthetic voice).

## Captions, ready to paste

### TikTok
They checked the fuel by hand. Twice. Then both engines stopped at 35,000 feet. ✈️

If your gauges were blank, but the math said you had enough, would you have taken off?

#aviation #history #science #truestory #planes #huhnestly

### YouTube Shorts
Title: **How Did This Jet Run Out of Fuel Mid-Flight? #aviation #history #shorts**

Description:
In July 1983, Air Canada Flight 143 lost both engines at 35,000 feet with 61 passengers on board. The crew had checked the fuel by hand before takeoff, twice. So where did it go?

If your gauges were blank, but the math said you had enough, would you have taken off?

Sources:
- Final Report of the Board of Inquiry into the Air Canada Boeing 767 C-GAUN accident, Gimli, Manitoba, July 23, 1983 (Mr. Justice George H. Lockwood, 1985), copy hosted by the US Federal Aviation Administration
- FAA Airplane Flying Handbook, chapter 9 (slips)
- NIST Special Publication 811 (pound and kilogram)

Music: "GSF Discovery" by vitalezzz (CC0). Scenes are clay-style 3D illustrations, not to scale. The figures are not likenesses of real people, and the staging is invented. Synthetic narration.

#aviation #history #shorts

### Instagram
Blank fuel gauges. Two checks by hand. And then both engines stopped at 35,000 feet. ✈️

If your gauges were blank, but the math said you had enough, would you have taken off?

#aviationhistory #historyfacts #sciencefacts #planes #truestory #huhnestly

### Facebook
In 1983, a passenger jet lost both engines at 35,000 feet. The crew had checked the fuel by hand before takeoff, twice. The pilots had to aim for an old air base, and families were camping just past the end of its runway.

If your gauges were blank, but the math said you had enough, would you have taken off?

## Checks

- Fact-check: 37 of 37 claims confirmed by a separate checker that had not seen the script being written, cover and title included (`factcheck/out-of-fuel-jet.json`).
- Voice: "warm storyteller", the male narrator Saawan picked on 28 Dec. Synthetic, cloned with Qwen3-TTS, 165 words a minute with the pauses. Every line matches the script in a speech check.
- What it teaches: a number means nothing without its unit. The figure 1.77 turns litres of jet fuel into pounds; for kilograms it is about 0.8.
- Two source sites are blocked from the cloud (faa.gov and cbc.ca). Both were read through a web reader instead.
- Video file: 1080 x 1920, 30 frames a second, 3,066 frames, no frozen stretches of half a second or more, loudness -14.8 LUFS. SHA-256 `c8a209ba54c60b10415b50c48601626a80aae555741a621cec93ae25d18c2209`.
- The "Render short" workflow covers Remotion shorts only. This one is made in Blender and cut with ffmpeg: `kit_src/out-of-fuel-jet/edit/render.sh`, then `edit/build.py`.
