# Why a ball drops at New Year: sources, licences, period details

Stills are in `stills/`, silent animated clips in `clips/`. The recorded wording is `narration_v8.wav` (24 Dec 2026).

## 1. Original sources for the script

**The wreck, told by a survivor.** *Asiatic Journal*, vol. II, July 1816, pp. 32-34, "Loss of the Arniston. Cape Lagullas": narrative of Charles Stewart Scott, carpenter's mate, dated Cape Town, 27 June 1815. Public domain. https://archive.org/details/in.ernet.dli.2015.530479 (second scan: https://archive.org/details/in.ernet.dli.2015.20795). OCR spelling corrected.
- She sailed "under convoy of His Majesty's ship Africaine and Victor sloop of war, with six Indiamen"; about 26 May "the Arniston parted company from the convoy, owing to stress of weather"
- "supposing the land seen was near Table Bay, the hands were turned out, bore up N.W. and set the foresail, intending to run for St. Helena"
- "breakers were seen, called Lagullas reef, which we could not weather on either tack; being completely embayed, clewed up the sails, and cut away three anchors."
- "In about eight minutes afterwards she struck forwards" ... "the ship in a very short time was quite in pieces" ... the shore "was about a mile and a half distant."
- "Of the whole crew, consisting of about 350 persons, only six men reached the shore"
- "At day-light, the stern post was the only part of the ship to be seen"
- "331 bodies thrown on shore, had been interred near the beach."

**No chronometer, because of the cost.** Captain Basil Hall RN, *Fragments of Voyages and Travels* (collected edition, 1840), the chapter before "XVI. Island of Johanna", about pp. 87-88. Public domain. https://archive.org/details/india.history.resource.36928
- "She had no chronometer on board"
- "the cost of a good chronometer being at least fifty or sixty guineas, and that the owners considered the expense needless"
- He also describes the daily one o'clock longitude signals from the other ships, and "only half-a-dozen seamen reached the coast alive".

**Who was aboard, and position copied from the convoy.** Basil Hall, *Edinburgh Philosophical Journal*, vol. 2, no. 4, April 1820, about pp. 280-282. Public domain. https://archive.org/details/edinburghphiloso21820brew
- "returning with invalids to the number of several hundred, together with upwards of fifty women and children"
- "It was the daily practice to telegraph the longitude to the Arniston"

**Wauchope and the Greenwich ball.** Royal Museums Greenwich.
- https://www.rmg.co.uk/collections/objects/rmgc-object-79752 : the time ball "dropped at 1pm every day, was mounted in 1833 as a time signal for mariners within sight on the Thames"; the first, "the invention of Captain Wauchope", was at Portsmouth in 1829; the 1833 ball was of wood and canvas.
- https://www.rmg.co.uk/collections/objects/rmgc-object-247981 : maker (Maudslay, Son and Field) and the north-eastern turret.

**New York, 1907.** An iron and wood ball, 5 ft across, 700 lb, with one hundred 25-watt bulbs, after the city banned the fireworks: Times Square Alliance, New Year's Eve history, https://www.timessquarenyc.org/ ; Smithsonian magazine agrees. WNYC gives 20-watt bulbs.

**Today's ball.** Constellation Ball: 12.5 ft, 12,350 lb, 5,280 circular crystals in three sizes. https://onetimessquare.com/new-years-eve-ball/facts

**Idaho potato drop, now in Caldwell, not Boise.** Pages naming Caldwell for 31 December 2026: https://idahopotatodrop.com/ , https://fromboise.com/2026/12/01/new-years-eve-boise/ , https://thisisboise.com/boise-new-years-eve/ . Background on the move: https://www.ktvb.com/article/entertainment/events/potato-drop-officially-being-hosted-caldwell-exact-location-pending/277-48bb36b0-62b8-49b5-bb12-bfb7135f0e7f

**One minute = about seventeen miles.** Arithmetic: 24,901 miles / 1,440 minutes = 17.3 miles at the equator.

**The Times tower, 1907** (views j_v2, 17, 18). Site 137.84 ft on the west, 58.33 ft on 42nd Street, 143 ft on the east and 20 ft at the north end; northern part 228 ft high; the tower over the southern part about 362 ft above the street; limestone, cream brick and terracotta. https://en.wikipedia.org/wiki/One_Times_Square (secondary; it cites contemporary reports).

**New York before 1907** (view 16). The Western Union Telegraph Building, 195 Broadway, dropped a noon time ball from 1877, released by telegraph from the Naval Observatory in Washington. Walls 140 ft, clock tower 230 ft, three-storey mansard, about 75 ft on Broadway by 150 ft on Dey Street; the ball was copper, about 42 in across, on a 22 ft staff. https://en.wikipedia.org/wiki/Western_Union_Telegraph_Building , https://untappedcities.com/2020/07/17/the-day-that-new-york-had-two-noons-a-century-after-losing-11-days/ (secondary; no primary document was read for this view).

### Where the script is looser than the sources
- "wounded" (02b): the 1820 text says "invalids".
- "a different cape" (04b): the survivors thought the land was near Table Bay; the journal's editor says the captain believed he had passed the Cape of Good Hope.
- "north" (04c): the ship bore up north-west.
- "close to shore" (04d): about a mile and a half.
- "More than three hundred" (05a): Scott gives about 350 aboard; Hall's later book says about 500.
- **Wauchope's pronunciation: Saawan approved "WAW-kup" on 22 December 2026; the evidence is weak.** No authoritative source was found. The voice says "WAW-kup". Wikipedia ("Don-Wauchope baronets") gives a "ch" as in "loch" and quotes an 1892 press report: "the proper pronunciation appears to be Woke-up".

## 2. Narration
`narration.wav` (24 kHz mono), `transcript.txt`, `timings.json`. Huhnestly narrator clone, `public/vo/voice/huhnestly-narrator.wav`, through Qwen3-TTS 1.7B Base (Apache-2.0), one sentence per request, 0.42 s gaps, no time-stretching. Checked by re-transcription, pitch at line ends, and level at line ends. The installed VoiceStudio refused to clone with its 1.7B Base model, so the repo's `qwen_tts` route made it with the same reference. Both questions (01a, 10b) rise at the end; the closing one rises only slightly.

`narration_v8.wav`, with `transcript_v8.txt` and `timings_v8.json`, is the version to use (24 Dec 2026). It is version 7 with only the closing question (11b) replaced by take C, `takes/11b_C_line.wav`, which Saawan picked by ear; the words are the same. Before it: `narration_v7.wav`, with `transcript_v7.txt` and `timings_v7.json` (24 Dec 2026: Charles Scott named, second half shortened). Before that: `narration_v6.wav`, with `transcript_v6.txt` and `timings_v6.json`, was used in video v2 (22 Dec 2026: Saawan picked the potato, MoonPie and onion ending). Clip 05b, the owner refusing the clock, is invented staging; 19b and 19c simplify the real MoonPie and onion. About version 5: Saawan asked for a closing question about what drops where the viewer lives, so 11b is now "So what do they drop where you live?", worded by the project's assistant. 02b now says "sailing home", which is what the period sources say. Every other line is the same take as in version 4.

`narration_v4.wav`, with `transcript_v4.txt` and `timings_v4.json`, is the version before that. Saawan rejected the version 3 question and asked for one about the viewer's own New Year tradition, keeping the potato. Line 11b is now "So what's your New Year's Eve tradition?", worded by the project's assistant, and 11a comes before 10a. Every other line is the same take as in version 3.

`narration_v3.wav`, with `transcript_v3.txt` and `timings_v3.json`, is older. A separate fact check rejected lines 01b, 01c, 02b, 02d, 04b, 04c and 09c of version 2, so those seven were reworded and recorded again; every other line is the same take. The notes above on "wounded", "a different cape" and "north" describe the earlier wording.

`narration_v2.wav`, with `transcript_v2.txt` and `timings_v2.json`, is older still. Saawan asked for a more open-ended question, so line 10b ("So what should your town drop?") is replaced by 11a and 11b, worded by the project's assistant. Everything up to 11a is the same recording. 11a, "Ships don't need time balls anymore", rests on general knowledge: ships now take time from radio and satellite signals. No separate source was read for it.

## 3. Licences
| Item | Source | Licence |
|---|---|---|
| Textures, skies and models listed in `fetch_assets.py` | https://polyhaven.com | CC0 |
| Bodies, clothes, hair, skins | MakeHuman / MPFB core assets, fetched by `tools/blender/fetch_assets.sh` | CC0 |
| Face expressions, teeth, tongue, lashes, cloth folds | Expression units and garment maps bundled with MPFB; its LICENSE.md, part C, releases bundled assets under CC0 (read 24 Dec 2026) | CC0 |
| Ships, ball, buildings, clock, uniform, potato, hats | Modelled in code here | Own work |
| Clay puppets and miniature sets | Modelled in code in `toy.py`, on the same CC0 bodies; look after our own KFC short | Own work |
| Helpers in `kit.py` | This repo, branch `draft/carrion-self-experiment` | Own work |

No photo, painting, logo or copyrighted text was used or committed. References were read, not copied.

## 4. Period details in each still
| Still | Built to match | Uncertain or changed on purpose |
|---|---|---|
| a. Times Square now | 12.5 ft ball, 5,280 round crystals in three sizes | Light pattern invented; this year's design was not public. Buildings are generic, with blank panels |
| b. Arniston | East Indiaman, three masts, 176 ft x 43 ft, two painted gun strakes, red ensign | No plan or portrait of her was used; the paint is typical, not documented |
| c. Empty box | Brass-bound box, empty pivots, stern windows, brass lantern | The empty box is a picture of the missing clock, not a recorded object |
| d. Convoy | Nine sail: the Arniston, six Indiamen, HMS Africaine and the sloop Victor, as the survivors stated | All share one hull model; the two warships are only smaller |
| e. Reef | Ship embayed between a reef and a low shore, sails partly blown out, afternoon of 30 May 1815 | Reef drawn nearer than in life, to fit the frame |
| f. Dawn | Six men, wreck planks, casks, the sternpost still standing offshore | No bodies are shown, though the survivor describes them |
| g. Chronometer | Gimballed, silvered dial, Roman hours, seconds at VI, up-and-down dial at XII, no maker's name | Generic early 19th-century pattern |
| h. Wauchope | Post-captain: dark blue double-breasted coat, two gold epaulettes, black stock, white trousers, cocked hat fore and aft | The face is invented, not a likeness |
| i. Greenwich | Flamsteed House, octagon room, ball and vane on the north-eastern turret, Hospital domes, Thames shipping | The first ball is drawn dark: the Observatory's history site (royalobservatorygreenwich.org, article 916) calls it black leather until about 1919; the river is drawn nearer |
| j. 1907 | 5 ft iron and wood ball, 100 bulbs, flagpole, men lowering it by rope | Tower drawn at about 70 m, not its real 110 m, so the crowd reads on a phone |
| k. Potato | Giant russet lowered by crane at night, small Idaho downtown, no Boise Capitol | Street is generic, not a copy of Caldwell |

### Redone stills and the views made for the clips
Every clip runs at real speed. Distances and sizes are changed for the frame where noted, so none of this is to scale (GUARDRAILS A6).
| View | Built to match | Uncertain or changed on purpose |
|---|---|---|
| h_v2, clip 12. Wauchope from behind | Captain's undress coat with tails, two gold epaulettes, two bands of cuff lace, cocked hat; a roadstead of moored ships, boats and two ships under way | No named port. The moored ships share one hull model |
| j_v2, clips 17-18. 1907 from the street | Tower at its real 110 m with an 18 m flagpole, seen from about 205 m to the north; the ball 5 ft across | Facade ornament is simplified. Pole height is estimated. The glow is stronger than life so the ball reads on a phone |
| 02, 07, 08. Storm | Heavy south-coast sea, ships under reefed sail | Weather detail is invented |
| 04. Deck | Soldiers in red coats, women, children and seamen, as in the 1820 account | Faces and dress colours are invented; everyone looks fit, though many soldiers were invalids |
| 09. Reef | Foremast falling, timber washing out, no people in the water | The order in which she broke up is not recorded; she is shown in low daylight so she can be seen |
| 13. Ball on a signal mast | The idea of a hoisted ball seen by ships | A made-up tower, not a picture of Portsmouth in 1829 |
| 15. Thames deck | Ball falling on Flamsteed House, a mate at an open chronometer box | The hill is drawn far closer than the real half mile or so |
| 16. New York about 1880 | The Western Union building described above, low blocks around it, noon on the clock | Ornament simplified, telegraph wires fewer, no signs |
| 10_v2. The survivors | Same view as clip 10; loose shirts worn outside wide trousers, wet and torn, are general seamen's dress of the time | The clothes are generic; no source describes what these six men wore |
| 15_v2. Setting the clock | The chronometer of clip 11 at one o'clock, with the 1833 ball falling behind it | The hill is lower and much closer to the river than in life, and the trees below the house are left out |
| 18b. The 1907 ball close to | A hundred round bulbs on an iron and wood ball five feet across, as sourced for still j | How the bulbs were spaced and the pattern of the iron ribs are guesses; the city beyond is generic |
| 20. Today's ball from the crowd | Same ball as still a, on a pole above a building with plain light panels | The ball hangs far lower and closer than in life; no real sign or logo is shown |
| 04_v2, 05a_v2, 05b_v2, 10_v3, 12_v2, 13_v2, 18_v2, 19_v2, 20_v2. Moving people | The same views; every person now acts. Movements are made in `acting.py` and `acts.py`, own work, on the same CC0 figures | The meeting in 05b is staged: Hall reports the owners' refusal, not a scene, and the faces and room are invented. The master wears a plain dark tailcoat of the 1810s with no naval marks |
| 04s. Charles Scott at work | "Carpenter's mate of the Arniston" (1816 account); soldiers, seamen, women and children on board, as in clip 04 | All of the staging is invented: planing a plank on trestles, his face, age, hair and clothes. No portrait or description of him is known to us |
| 10w. On deck as she strikes | The ship embayed on the reef in a gale, with families and soldiers aboard; the foremast goes over the side | Who stood where, the rope, the reaching out and the clothes are invented. The survivors' account has the masts go some hours after she struck; the clip shows both at once, with some sails still set, though the survivors had clewed them up. Nobody is shown hurt |
| 10_v3. Which survivor is Scott | He heads the 1816 list of the six | The seated man at front right is named as Scott; which man he was, and how he looked, is invented. He is the same figure as in 04s and 10w |
| 18b_v2, 20_v3. The balls again | Same scenes as 18b and 20 | The speeds are for the frame: the real ball of today takes about a minute, and the 1907 speed is not recorded. In 20_v3 the confetti falls before the ball lands |
| 13_v4 and 15_v4. Black time ball | Wauchope's own paper asks for black canvas over iron wire (Edinburgh New Philosophical Journal, vol. 8, 1829-30, pp. 160-162 and 289-291) | He used two balls; we show one. The clay versions 13_v3 and 15_v3 had it blue by mistake and are not used |
| 19_v5. Lit potato | Today's Idaho potato is lit from inside (kivitv.com, idahopotatodrop.com) | The glow is plain warm light with no colour changes |
| 19b. MoonPie, Mobile | A lit twelve-foot disc coming down on cables beside a pale 34-storey slab with small windows | The real one is a flat upright sign with the brand's artwork; ours is a plain chocolate-coated sandwich biscuit, whole like the real one since clip 19b_v4 (earlier versions had a bite out), and no name. The real one stops on a low roof, not above a square. The tower and street are simplified |
| 19c. Onion, St George's | A light-covered onion lowered from a pole at the gable of a terracotta town hall with white corners, stepped white roof and green shutters, on an open square | The coat of arms, cannons and twin side stairs are left out; the steps are straight. The onion is drawn larger than it looks in photos. Its lights are all warm white, its earlier look; for the last drop, after repairs in 2025, it had a gold centre and coloured lights |
| 04s_v2, 10w_v2, 05b_v3, 10_v4, 12_v3. Faces and movement | Same scenes, people and timing as the earlier versions | Every expression is invented acting. No source records how Charles Scott, the other survivors, the shipmaster, the owner or Captain Wauchope looked or felt at these moments |
| 19_v3, 19b_v2, 19c_v2. The three crowds | Winter coats and hats for a cold Idaho night, light jackets, beads and party hats for Mobile, blazers with Bermuda shorts and long socks for St George's | Dress, ages and looks are illustrative, not taken from photographs of the events, and nobody shown is a real person. The people are made in `towns.py`, own work, on the same CC0 figures. No brand or slogan is shown |
| 04s_v3, 04_v3, 05b_v4, 10w_v3, 10_v5, 12_v4, 13_v3, 15_v3, 18_v3, 19_v4, 19b_v3, 19c_v3, 20_v4. Clay people | Same scenes, cameras, timing and staging as the versions before them; the sets are softened to look like models | The people are stylised clay puppets. Their faces, hair, builds, expressions and dress are illustrative and are not portraits; no likeness of Charles Scott, Captain Wauchope or anyone else is claimed. The three towns' crowds and the New York crowd are invented mixes of people, not taken from photographs |
| 13_v4, 15_v4, 19_v5, 19b_v5, 19c_v4, 20_v5. Framing and confetti | Framed higher so that the bottom quarter stays free for captions. 19b_v5 replaces 19b_v4: the same shot without falling confetti | No source was found that shows confetti at the midnight drop in Mobile, so there is none |

## 5. Rebuild
`tools/blender/fetch_assets.sh`, `python3 fetch_assets.py`, `blender -b --factory-startup --python scenes.py -- --scene bake`, `./render.sh RAWDIR 24 100 a b c d e f g h i j k`, then `python3 finish.py RAWDIR` (needs Pillow and numpy).

Clips: `./queue.sh FRAMES_ROOT 32 100 1 c01 c02 ...` renders frame by frame and resumes after a stop; `python3 finish.py --clip FRAMES_ROOT/c01 clips/01.mp4` grades and encodes. Add `night` for 17 and 18, and `lift` for 02 and 05.
