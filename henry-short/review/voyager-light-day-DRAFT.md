# DRAFT — Voyager 1 is now one light-day away (Dec 4, 2026 slot)

Not approved, not uploaded. Nothing in this branch posts anywhere (GUARDRAILS F1).

- **Short:** `voyager-light-day`, composition `voyager-light-day-Space` (9:16). A 16:9 cut `voyager-light-day-SpaceWide` also exists.
- **Length:** about 104 s (102.7 s of voice + outro). Under the 3-minute limit (E5). No burned-in captions (E5).
- **Voice:** Saawan's pick A1, cloned with Qwen3-TTS 1.7B Base (Apache-2.0) in VoiceStudio on Saawan's Mac. A1 itself is a Qwen3 VoiceDesign voice, so the reference is synthetic. One request per line, seed 1, joined with 0.42 s gaps; word times from local Whisper mapped onto the script (D2, D3).
- **Music:** `space` bed (CC0, already in the repo), looped under the read.
- **Sources:** every spoken line is sourced to NASA's own Voyager pages, read 2026-12-03 (`script/voyager-light-day.txt`, SOURCES block).
- **Revision 2 (Dec 3, after Saawan's review):** new hook, new opening, richer motion throughout. The 1976 test photo is gone.
- **Revision 3 (Dec 3, Saawan's second note):** real Voyager images and the transmission quote. A real photo of the Voyager 1 launch (1977), Suzanne Dodd's exact words about waiting two days for a reply (read out and shown word by word beside a NASA photo of her), and a closing shot on NASA's artist's concept of Voyager in deep space.
- **Revision 4 (Dec 3, Saawan's third note):** the hook is now a question with a held-back answer. "If you sent Voyager 1 a message right now, guess when it would actually get it. This time tomorrow." The headline reads "Message sent. / Arrives when?" while the clock runs, and switches to "Arrives tomorrow." when the answer lands at about 5 s.
- **Revision 5 (Dec 3, Saawan's fourth note):** the answer is held back until about 21 s. The hook asks "how long would it take to get there? Minutes? Hours?", the Moon/Sun/Neptune ladder builds, and "Your message wouldn't arrive until this time tomorrow" lands as the pulse tops out. New dated line "As of December 2026, it's more than one light-day away" (headline "One light-day+ / as of Dec 2026"). The Pale Blue Dot now credits Carl Sagan's idea and shows his words, verbatim: "Look again at that dot. That's here. That's home. That's us." The short ends on a question to viewers: "If you could send Voyager 1 one last message, what would you say?", with a yellow question card.
- **Revision 6 (Dec 3, voice):** Kokoro replaced by Saawan's pick A1, cloned so the narrator matches A1 exactly (the first v6 pass used VoiceDesign from the description and drifted to a different voice). Visuals re-timed to the new read.
- **Fact-check (A7):** 47 of 47 claims confirmed (`factcheck/voyager-light-day.json`, 10th independent pass, against script sha256 d44c50fb…2bf). Sagan's quote is checked against NASA quoting his book (the book itself could not be opened from here). One stale note: SOURCES item 1 says the answer lands "about 15 s in"; the recording puts it at 21.5 s. Left as is so the fact-check stays valid. Earlier passes caught a wrong launch-photo credit (pass 7) and a wrong km digit (pass 5). `npm run lint` and `npm run publishable` pass.

## Title

Voyager 1 Is Now One Light-Day From Earth

## Structure and visuals (B3)

The idea: the whole short measures distance in light-travel time.

1. Hook, spoken: "If you sent Voyager 1 a message right now, how long would it take to get there? Minutes? Hours?" Headline "Message sent. / Arrives when?". On screen, a message card reads "Hello, Voyager 1", "Sent: today 9:00 AM", with a running clock and "In transit…" while a yellow pulse leaves Earth. No answer yet. Labelled as an illustration; 9:00 AM is an example time.
2. A light-time ladder drawn to scale in light-travel time. A pulse climbs with a running light-time clock, past the Moon (1.3 s), the Sun (8 min 20 s) and Neptune (4 h 10 min). Neptune's distance stacks 2×, 3×, 4×, 5× up the axis ("ALMOST 6×"), and on "this time tomorrow" the pulse reaches Voyager 1 (24 h). Headline flips to "Arrives tomorrow."
3. Camera pulls back from Earth to reveal Voyager. Headline "One light-day+ / as of Dec 2026". A km counter rolls up to 25,902,068,371. Tags: "18 NOV 2026" and "25.9 BILLION KM".
4. Real photo of the Voyager 1 launch (NASA PIA21747, 5 Sep 1977), with the label "Voyager 1 launch / Cape Canaveral, 5 Sep 1977" and a "LAUNCHED 1977" tag. Then a 1977 to 2026 timeline, with stars streaking past and a year counter: "61,000 KM/H", "49 YEARS".
5. The quote. NASA's 2017 photo of project manager Suzanne Dodd, with a name plate. Her words, verbatim from NASA's Voyager page, light up as they're read: "If you want to say hello to Voyager, you send your message and then you go home and you wait two days before you finally get a response." "two days" is highlighted, plus a "2 DAYS" tag.
6. The real Pale Blue Dot (NASA's 2020 reprocessing), with a leader on Earth and "6 BILLION KM FROM THE SUN". Then Carl Sagan's words in a card, lighting up as read: "Look again at that dot. That's here. That's home. That's us." Credited "Carl Sagan, Pale Blue Dot (1994)".
7. Instrument panel: rows slide in, then 8 toggle switches flick off one by one, leaving the magnetometer and plasma wave glowing. "−4 W A YEAR".
8. Nearest other star: the shot opens zoomed in on one light-day as a big yellow block, then pulls back about 1,500× past tick marks (10 and 100 light-days, then 1 to 4 light-years) to reveal Proxima Centauri. It's labelled "to scale" only once the whole bar is in view.
9. Gliese 445, with radio rings pulsing from Voyager that stop when the line says "goes quiet". Tags: "~1.7 LIGHT-YEARS AT CLOSEST", "IN ~40,000 YEARS". Headline "Still going."
10. "Long after it goes quiet…": NASA's artist's concept of Voyager in deep space (PIA21839), slow push-in, labelled "Artist's concept".
11. Ending question, spoken: "If you could send Voyager 1 one last message, what would you say?" A yellow card pops in: "Your last message to Voyager 1?" A genuine question, not "comment X" bait (E2).

There are three real photos (the launch, Suzanne Dodd, the Pale Blue Dot) and one labelled NASA artist's concept. Everything else is a diagram on Night, with parallax stars, camera pushes, springs and counters.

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

Photos: NASA/JPL-Caltech (PIA21747 Voyager 1 launch; PIA23645 Pale Blue Dot Revisited; PIA21839 artist's concept), NASA/Aubrey Gemignani (Suzanne Dodd, 2017). Quote: Suzanne Dodd, Voyager project manager, via NASA. Synthetic narration.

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

- **Listen for:** how "Gliese 445" is pronounced, and whether the narrator sounds like A1 throughout.

1. **Watch the render** (link in the PR). Nothing was approved; F1 approval goes on that exact MP4's hash.
2. **The script is dated "As of December 2026".** If it goes up later, update that line. The trip grows about 30 minutes a year; "this time tomorrow" holds until about mid-2027.
3. **Re-check "Only two are still on" on the day you upload.** NASA's instrument table was last updated Apr 17, 2026. If NASA turns another one off, that line and the "2 of 10" panel are wrong.
4. **First Huhnestly-brand short built in code.** Check that the look (photo + leader labels, white headline box, yellow tags, Night diagrams) matches what you approved on Dec 2. It uses the repo's Inter Black. Inter Tight would need its font file added (docs/brand.md).
5. **Music bed loops.** The `space` bed is 45 s and the short is about 104 s, so it loops under the voice. Swap it for a longer CC0 track if the loop is audible.
6. **One source quirk, now noted in SOURCES.** NASA's FAQ still calls Pluto the most distant planet, while the script follows NASA's newer light-day page.
7. **No placeholder cards.** All four images are public-domain NASA images, declared in `public/SOURCES.json`. The unused 1976 photo has been removed.
8. **A real person on screen.** Suzanne Dodd is a living public figure. She appears only beside her own words, quoted exactly as NASA prints them, and the narrator reads them as a quote. Check that you're comfortable with this; the fallback is the same quote card without her photo.
9. **Length went up to about 104 s** (84 s in v4) with the held-back answer, the Sagan line and the ending question. If retention dips, the first cut to try is the Gliese 445 line.
