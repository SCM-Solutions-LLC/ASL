# DRAFT: Did the moai walk? (carousel, Sat 2026-12-05)

Draft only. Nothing has been posted or approved.

- **Format:** 8 slides, 1080x1350 (4:5), no voice-over. PNGs in `henry-short/out-carousel/moai-walk/01.png` … `08.png`.
- **Where:** Instagram carousel, TikTok photo post, Facebook (per the calendar). YouTube is not in the plan for this slot.
- **Source script:** `script/moai-walk.txt` (on-slide text + SOURCES block). Slides: `src/carousel/moai-walk.tsx`, rendered with `npx remotion still moai-walk-<n>`.
- **Structure:** 1 hook question on the fallen road statues (answer held back) · 2 oral tradition: "walked" · 3 diagram: road vs platform shape · 4 rope rocking (3D still) · 5 the test in numbers · 6 platform shape and eye sockets · 7 the dispute · 8 open question.

## Fact-check

Independent pass (GUARDRAILS A7, fresh agent each round), `factcheck/moai-walk.json`: **36 of 36 claims confirmed**, 0 fix, 0 unverified, against the script as committed.
It took four rounds. Earlier rounds made these changes: hook headline is a question, not "they never made it"; "dropped on the way" is attributed to "some archaeologists" on slide 1; the reshaping idea is attributed on slide 7 and slide 6's headline only says "a different shape"; "is 7.35 m tall" (the original lies on the road); "other scholars reject the walking idea"; small print on every render that simplifies (no rear rope, no lean, positions illustrative, shape simplified).
Checker's optional notes: slide 6's eye-socket sentence is the authors' own statement with no citation in the paper (could add "reportedly"); the "eye sockets" dot sits just above the hollow.

## Needs Saawan

1. **No real photos yet.** Every picture is a frame of the channel's own Blender render (marked "3D illustration"). Wikimedia refused all downloads from the cloud runner (HTTP 429), so no licensed photo could be fetched. The brand wants real photos first, so consider swapping:
   - Slide 1: a real photo of a road moai lying beside the road, or the quarry heads. Candidate: Wikimedia Commons `File:Moai_Rano_raraku.jpg` (public domain, Aurbina 2004). Avoid CC BY-SA files (not allowed by D1).
   - Slide 6: a real platform row, e.g. Ahu Tongariki, CC BY or public domain only.
   - Ahu Ko Te Riku "eyes" photos show modern restored eyes and the ones found were CC BY-SA, so they were not used.
2. **Oral tradition (slide 2)** is cited only as Lipo & Hunt report it from Métraux 1940; Métraux itself was not read. The small print says so.
3. **Slide 4 picture** shows the side ropes and crews but not the rear restraining rope or the forward lean. The labels are true; a re-render showing the rear rope would be better.
4. **Format reuse (B1/B3):** the carousel reuses the moai-reshaped claims on purpose (the calendar's format test). Slides, structure and question are new.

## Captions

The closing question is the same everywhere: *If the statues could walk, why were dozens left lying by the road?*

**Instagram**

Dozens of Easter Island's statues lie beside its old roads. Two archaeologists think their shape shows how they moved, and a test with a 4.35-tonne copy backs them up. Other scholars disagree. Swipe for the evidence.

If the statues could walk, why were dozens left lying by the road?

#easterisland #moai #rapanui #archaeology #history

**TikTok (photo post)**

Did Easter Island's statues walk? The shape of the ones left by the road, a rope test, and the scholars who disagree. If the statues could walk, why were dozens left lying by the road? #easterisland #moai #rapanui #archaeology #history

**Facebook**

Dozens of Easter Island's statues lie beside its old roads. Two archaeologists say their shape shows the statues were walked upright with ropes; others think many were placed there on purpose. If the statues could walk, why were dozens left lying by the road?

#easterisland #moai #archaeology

**YouTube (only if reused as a Community post; not in the plan)**

Did Easter Island's statues walk? Eight slides on the evidence and the dispute. If the statues could walk, why were dozens left lying by the road?

Sources: Lipo & Hunt, "The walking moai hypothesis", Journal of Archaeological Science 183, 106383 (2025), doi:10.1016/j.jas.2025.106383; corrected data, Zenodo doi:10.5281/zenodo.17329904; oral tradition as reported there from Métraux, Ethnology of Easter Island (1940).

## Images

All own work (Blender render, Poly Haven CC0 textures), declared in `public/SOURCES.json`. `npm run lint` and `npm run publishable` both pass.
