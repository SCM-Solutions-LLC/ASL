# DRAFT — Voyager 1 is now one light-day away (Dec 4, 2026 slot)

Not approved, not uploaded. Nothing in this branch posts anywhere (GUARDRAILS F1).

- **Short:** `voyager-light-day`, composition `voyager-light-day-Space` (9:16). A 16:9 cut `voyager-light-day-SpaceWide` also exists.
- **Length:** about 79 s (77.7 s of voice + outro). Under the 3-minute limit (E5). No burned-in captions (E5).
- **Voice:** Kokoro `af_heart`, `npm run tts -- voyager-light-day --speed 1.08 --trim 0.2` (D3).
- **Music:** `space` bed (CC0, already in the repo), looped under the read.
- **Sources:** every spoken line is sourced to NASA's own Voyager pages, read 2026-12-03 (`script/voyager-light-day.txt`, SOURCES block).
- **Fact-check (A7):** 32 of 32 claims confirmed (`factcheck/voyager-light-day.json`, 4th independent pass, against script sha256 6488fc55…0656). Earlier passes made these changes: "nearest star" became "nearest star beyond the Sun", "about" was restored on 1.7 light-years, the Gliese tag now reads "~1.7 light-years at closest", the bar tag reads "≈ 1,550 light-days", the headline reads "Nearest other star", and the photo label reads "A Voyager spacecraft". `npm run lint` and `npm run publishable` pass.

## Title

Voyager 1 Is Now One Light-Day From Earth

## Structure and visuals (B3)

The idea: the whole short measures distance in light-travel time.

1. Hook on a real NASA photo of a Voyager in testing (PIA21733, 18 Nov 1976), with the label "A Voyager spacecraft". NASA doesn't say which one, so it isn't called Voyager 1. "24 HOURS" tag.
2. Earth to Voyager diagram: "18 NOV 2026", "25.9 BILLION KM" (marked not to scale).
3. A light-time ladder drawn to scale in light-travel time. A yellow pulse climbs past the Moon (1.3 s), the Sun (8 min 20 s) and Neptune (4 h 10 min) to Voyager 1 (24 h). "ALMOST 6×".
4. 1977 to 2026 timeline: "61,000 KM/H", "49 YEARS".
5. Message out, one day; reply back, one day: "2 DAYS".
6. The real Pale Blue Dot (NASA's 2020 reprocessing), with a leader on Earth and "6 BILLION KM FROM THE SUN".
7. Instrument panel: 8 of 10 go dark, the magnetometer and plasma wave stay on. "−4 W A YEAR".
8. Nearest other star bar, to scale: one light-day is about 1/1550 of the way to Proxima Centauri.
9. Gliese 445: "~1.7 LIGHT-YEARS AT CLOSEST", "IN ~40,000 YEARS". Headline "Still going."

There's no 3D scene. The two moments a camera can show are real photos, and every number is a flat diagram, which fits the brand split.

## Captions

### TikTok

```
A radio signal now takes a full day to reach Voyager 1 📡
On Nov 18, 2026, Voyager 1 became the first thing humans have built to reach one light-day from Earth: about 25.9 billion km. It launched in 1977. Say hello and you wait two days for a reply.
Source: NASA Voyager mission pages.
Synthetic narration. Photos: NASA/JPL-Caltech. Diagrams marked to scale or not to scale.
#voyager1 #nasa #space #astronomy #science
```

### YouTube Shorts

Title: Voyager 1 Is Now One Light-Day From Earth

Description:
```
On November 18, 2026, NASA's Voyager 1 became the first human-made object to reach one light-day from Earth: the distance light travels in 24 hours, about 25.9 billion km. A radio signal now takes a full day to reach it, so a reply takes two. It launched in 1977 and is cruising at about 61,000 km/h. Only two of its ten instruments are still on, and in about 40,000 years it will pass within about 1.7 light-years of the star Gliese 445.

Sources (all NASA, read Dec 3, 2026):
- Where Are Voyager 1 and 2 Now? (date, distance, instrument status): science.nasa.gov/mission/voyager/where-are-voyager-1-and-voyager-2-now/
- What Is a Light-Day? (light-day, light times, speed, 49 years, Proxima Centauri, Gliese 445): science.nasa.gov/mission/voyager/voyager-1/voyager-1-what-is-a-light-day/
- Voyager FAQ (power falls 4 W a year): science.nasa.gov/mission/voyager/frequently-asked-questions/
- Voyager 1's Pale Blue Dot (1990 photo, 6 billion km): science.nasa.gov/mission/voyager/voyager-1s-pale-blue-dot/

Photos: NASA/JPL-Caltech (PIA21733; PIA23645 Pale Blue Dot Revisited). Synthetic narration.

#voyager1 #nasa #space #shorts
```

### Instagram Reels

```
A radio signal now takes a full day to reach Voyager 1.
On Nov 18, 2026, it became the first thing humans have built to get one light-day from Earth, about 25.9 billion km. Launched in 1977, it took 49 years. Send it a message and you wait two days for the answer.
Source: NASA. Photos: NASA/JPL-Caltech. Synthetic narration.
#voyager1 #nasa #space #astronomy #science
```

### Facebook Reels

```
A radio signal now takes a full day to reach Voyager 1. On Nov 18, 2026 it reached one light-day from Earth, about 25.9 billion km, farther than anything else humans have built. Source: NASA. Photos: NASA/JPL-Caltech. Synthetic narration.
#voyager1 #nasa #space
```

No engagement bait (E2). Every caption fact is in the script and the fact-check. Turn on TikTok's AI-generated content label for the synthetic voice. Mark it not made for kids (E1).

## Needs Saawan

1. **Watch the render** (link in the PR). Nothing was approved; F1 approval goes on that exact MP4's hash.
2. **The hook only works in December.** "As of last month" is true for a post on Dec 4 to Dec 31, 2026. If it slips to January, change it to "In November 2026" and re-record.
3. **Re-check "Only two are still on" on the day you upload.** NASA's instrument table was last updated Apr 17, 2026. If NASA turns another one off, that line and the "2 of 10" panel are wrong.
4. **First Huhnestly-brand short built in code.** Check that the look (photo + leader labels, white headline box, yellow tags, Night diagrams) matches what you approved on Dec 2. It uses the repo's Inter Black. Inter Tight would need its font file added (docs/brand.md).
5. **Music bed loops.** The `space` bed is 45 s and the short is about 79 s, so it loops once under the voice. Swap it for a longer CC0 track if the loop is audible.
6. **One source quirk, not in the video.** NASA's Voyager FAQ still calls Pluto "the most distant planet". The script follows NASA's newer light-day page ("Neptune, the most distant planet"). The fact-checker suggested noting this in the SOURCES block. It isn't added yet, because adding it means one more fact-check pass.
7. **No placeholder cards.** Both photos are public-domain NASA images, downloaded and declared in `public/SOURCES.json`.
