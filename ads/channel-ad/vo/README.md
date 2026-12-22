# Channel ad voiceover

Eleven lines, one WAV each: 24 kHz, mono, 24-bit, -18 LUFS integrated.
Total 30.95 s back to back, before any gaps between lines.

Voice: VoiceStudio profile "Huhnestly Narrator (A1 synthetic)" (`7cb6c114`), cloned with
`mlx-community/Qwen3-TTS-12Hz-1.7B-Base-8bit` at natural pace (no speed change).
Each file keeps the full generated tail, plus 150 ms of added silence.

| File | Line | Seed | Duration | Whisper medium | Whisper small.en |
|---|---|---|---|---|---|
| 01.wav | How many "facts" in your feed today were actually true? | 3 | 2.97 s | How many facts in your feed today were actually true? | How many facts in your feed today were actually true? |
| 02.wav | If you follow us, you'll get the real story. | 5 | 2.71 s | If you follow us, you'll get the real story. | If you follow us, you'll get the real story. |
| 03.wav | Why a giant star suddenly dimmed. | 2 | 2.76 s | Why a giant star suddenly dimmed. | why a giant star suddenly dimmed. |
| 04.wav | What flattened a Siberian forest. | 3 | 2.26 s | What flattened a Siberian forest? | What flattened a Siberian forest? |
| 05.wav | Every claim, checked against the sources. | 3 | 2.80 s | every claim checked against the sources. | every claim, checked against the sources. |
| 06.wav | Every week, you'll learn something most people don't. | 3 | 3.16 s | Every week, you'll learn something most people don't. | Every week, you'll learn something most people don't. |
| 07.wav | A colour almost no one has seen. | 4 | 2.31 s | a color almost no one has seen. | a color almost no one has seen. |
| 08.wav | A lost city beside a highway. | 4 | 2.27 s | a lost city beside a highway. | a lost city beside a highway. |
| 09.wav | Three explorers on the Arctic ice. | 6 | 2.77 s | Three explorers on the Arctic ice. | Three explorers on the Arctic ice. |
| 10.wav | Science and history, honestly. | 2 | 3.13 s | Science and history, honestly. | Science and history, honestly. |
| 11.wav | Follow us on Instagram, TikTok, YouTube and Facebook. | 2 | 3.81 s | Follow us on Instagram, TikTok, YouTube, and Facebook. | Follow us on Instagram, TikTok, YouTube, and Facebook. |

## Notes

- Seed 1 was not used. Its takes stopped very close to the last sound or were weaker on
  the checks below, so each line uses the best of several seeds.
- The narrator does not say "Huhnestly" in any line, and no line claims a video length.
- Whisper writes "color" for "colour", and ends line 04 with a question mark. The pitch on line 04 falls.
- Pitch (librosa pyin): line 01 rises at the end; lines 10 and 11 fall.
- These checks were done by software, not by ear.
