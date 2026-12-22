# Why a ball drops at New Year: sources, licences, period details

Test-still stage. No animation has been rendered. Script lines 02b, 04d and 10a carry corrections proposed by the project's assistant; Saawan has not yet approved their wording.

## 1. Original sources for the script

**The wreck, sworn by a survivor.** *Asiatic Journal*, vol. II, July 1816, pp. 32-34, "Loss of the Arniston. Cape Lagullas": narrative of Charles Stewart Scott, carpenter's mate, sworn at Cape Town, 27 June 1815. Public domain. https://archive.org/details/in.ernet.dli.2015.530479 (second scan: https://archive.org/details/in.ernet.dli.2015.20795). OCR spelling corrected.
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

### Where the script is looser than the sources
- "wounded" (02b): the 1820 text says "invalids".
- "a different cape" (04b): the survivors thought the land was near Table Bay; the journal's editor says the captain believed he had passed the Cape of Good Hope.
- "north" (04c): the ship bore up north-west.
- "close to shore" (04d): about a mile and a half.
- "More than three hundred" (05a): Scott gives about 350 aboard; Hall's later book says about 500.
- **Wauchope's pronunciation: weak.** No authoritative source was found. The voice says "WAW-kup". Wikipedia ("Don-Wauchope baronets") gives a "ch" as in "loch" and quotes an 1892 press report: "the proper pronunciation appears to be Woke-up".

## 2. Narration
`narration.wav` (24 kHz mono), `transcript.txt`, `timings.json`. Huhnestly narrator clone, `public/vo/voice/huhnestly-narrator.wav`, through Qwen3-TTS 1.7B Base (Apache-2.0), one sentence per request, 0.42 s gaps, no time-stretching. Checked by re-transcription, pitch at line ends, and level at line ends. The installed VoiceStudio refused to clone with its 1.7B Base model, so the repo's `qwen_tts` route made it with the same reference. No take of the closing question (10b) rose in pitch; the one used ends almost level.

## 3. Licences
| Item | Source | Licence |
|---|---|---|
| Textures, skies and models listed in `fetch_assets.py` | https://polyhaven.com | CC0 |
| Bodies, clothes, hair, skins | MakeHuman / MPFB core assets, fetched by `tools/blender/fetch_assets.sh` | CC0 |
| Ships, ball, buildings, clock, uniform, potato, hats | Modelled in code here | Own work |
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
| i. Greenwich | Flamsteed House, octagon room, ball and vane on the north-eastern turret, Hospital domes, Thames shipping | The first ball's colour is unconfirmed; the river is drawn nearer |
| j. 1907 | 5 ft iron and wood ball, 100 bulbs, flagpole, men lowering it by rope | Tower drawn at about 70 m, not its real 110 m, so the crowd reads on a phone |
| k. Potato | Giant russet lowered by crane at night, small Idaho downtown, no Boise Capitol | Street is generic, not a copy of Caldwell |

## 5. Rebuild
`tools/blender/fetch_assets.sh`, `python3 fetch_assets.py`, `blender -b --factory-startup --python scenes.py -- --scene bake`, `./render.sh RAWDIR 24 100 a b c d e f g h i j k`, then `python3 finish.py RAWDIR` (needs Pillow and numpy).
