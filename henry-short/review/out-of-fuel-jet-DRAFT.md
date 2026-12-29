# DRAFT: the jet that ran out of fuel (Fri 1 Jan 2027)

Status: **draft, not approved, not posted.** Version 2. Length: 1:55 (voice 1:52, then a silent follow card).

Closing question (same on every platform): **If your gauges were blank, but the math said you had enough, would you have taken off?**

## Needs Saawan

1. **Watch it and say yes or what to change.** Nothing is uploaded until you approve this exact video.
2. **Full-size render.** This draft was rendered at half size in the cloud and enlarged. After you approve the picture, a sharp 1080 x 1920 version can be rendered on your Mac.
3. **Real name, invented clay figure.** Captain Robert Pearson is named on screen, as in the public inquiry. I followed your choice for the particle accelerator short: real name, no likeness.
4. **Left out on purpose:** some accounts, CBC's among them, say go-cart races were running on the runway that day. The inquiry only says that part of the runway had become a drag strip, with families camping just beyond it, so the video says that.
5. **The airline's rules:** the video now says that by the airline's own rules the jet should never have left. The inquiry calls it an illegal dispatch. It also says the captain honestly believed the flight was allowed, so the video blames nobody.

## Changed from version 1

- New opening, picked by Saawan: "Sixty-nine people are six miles up, and both engines just died."
- It now says when (July 23, 1983), what could have happened (a full plane or a fire would have meant disaster), what changed (pilots and mechanics measure separately, then compare) and why it matters (NASA lost a Mars spacecraft to the same kind of mistake in 1999).
- Much more detail in every scene, and four new scenes. Sound effects are at about half of their old volume.

## Changed from the calendar

The calendar hook said the jet ran out of fuel at 41,000 feet. The inquiry puts the first warning at 41,000 feet and both engines out at 35,000 feet, which is 6.6 miles, so the hook says six miles.

## Files

- Video: `out-of-fuel-jet-v2.mp4`
- 9:16 cover: `out-of-fuel-jet-cover-1080x1920-v2.jpg`, headline "THEY CHECKED THE FUEL TWICE"
- YouTube thumbnail: `out-of-fuel-jet-youtube-1280x720-v2.jpg`, same headline
- Subtitles for YouTube: `out-of-fuel-jet-v2.srt`
- Upload settings: not made for kids; turn on TikTok's "AI-generated content" label (synthetic voice).

## Captions, ready to paste

### TikTok
69 people, six miles up, and both engines just died. The crew had checked the fuel. Twice. ✈️

If your gauges were blank, but the math said you had enough, would you have taken off?

#aviation #history #science #truestory #planes #huhnestly

### YouTube Shorts
Title: **How Did This Jet Run Out of Fuel Mid-Flight? #aviation #history #shorts**

Description:
On July 23, 1983, Air Canada Flight 143 lost both engines at 35,000 feet with 69 people on board. The crew had checked the fuel by hand before takeoff, twice. So what did everyone miss?

If your gauges were blank, but the math said you had enough, would you have taken off?

Sources:
- Final Report of the Board of Inquiry into the Air Canada Boeing 767 C-GAUN accident, Gimli, Manitoba, July 23, 1983 (Mr. Justice George H. Lockwood, 1985), copy hosted by the US Federal Aviation Administration
- FAA Airplane Flying Handbook, chapter 9 (slips)
- NASA Lessons Learned 641: Mars Climate Orbiter Mishap Investigation Board, Phase I Report (1999)
- NIST Special Publication 811 (pound and kilogram)

Music: "GSF Discovery" by vitalezzz (CC0). Scenes are clay-style 3D illustrations, not to scale. The figures are not likenesses of real people, and the staging is invented. Synthetic narration.

#aviation #history #shorts

### Instagram
Blank fuel gauges. Two checks by hand. And then both engines stopped at 35,000 feet. ✈️

If your gauges were blank, but the math said you had enough, would you have taken off?

#aviationhistory #historyfacts #sciencefacts #planes #truestory #huhnestly

### Facebook
On July 23, 1983, a passenger jet lost both engines six miles up. The crew had checked the fuel by hand before takeoff, twice. The pilots had to aim for an old air base, and families were camping just past the end of its runway.

If your gauges were blank, but the math said you had enough, would you have taken off?

## Checks

- Fact-check: 43 of 43 claims confirmed by a separate checker that had not seen the script being written, cover and title included (`factcheck/out-of-fuel-jet.json`).
- Voice: "warm storyteller", the male narrator Saawan picked on 28 Dec. Synthetic, cloned with Qwen3-TTS, 178 words a minute with the pauses. Every line matches the script in a speech check.
- What it teaches: a number means nothing without its unit. The figure 1.77 turns litres of jet fuel into pounds; for kilograms it is about 0.8.
- Two source sites are blocked from the cloud (faa.gov and cbc.ca). Both were read through a web reader instead.
- Video file: 1080 x 1920, 30 frames a second, 3,450 frames, no frozen stretches of half a second or more, loudness -14.5 LUFS. SHA-256 `72337906d282d77a884a952a9a3265f87cad66a1b39bb12360bc01d713303b03`.
- The "Render short" workflow covers Remotion shorts only. This one is made in Blender and cut with ffmpeg: `kit_src/out-of-fuel-jet/edit/render.sh`, then `edit/build.py`.
