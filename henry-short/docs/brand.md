# Huhnestly brand

Approved by the owner on 2026-12-02. Real images first, bold black type in a white headline box, one
yellow highlight for the thing that matters, thin white labelled lines, and honest small print on
every frame. No pastel cards, cartoon drawings or stickers.

The values live in `src/brand/tokens.ts` and the pieces in `src/brand/ui.tsx`. Preview them with the
`brand-*` stills in `npx remotion studio`, or `npx remotion still brand-photo out/brand-photo.png`.

## Colour

| Name | Hex | Use |
|---|---|---|
| Ink | `#121212` | Headline text, text on yellow |
| White | `#FFFFFF` | Headline box, labels, leader lines |
| Highlight | `#F9D23C` | Key caption word, tags, leader dots. Nothing else is yellow |
| Red | `#EF4B2F` | Second line of the headline box only |
| Night | `#0F1420` | Background for space diagrams |

## Type

Inter Black (900) for everything set in type, with -0.02em tracking on headlines. Permanent Marker
only for the small print. Both already ship in `public/fonts`. The kit mock-ups use Inter Tight,
which is close; switching to it means adding the font file and its licence to `public/` and
`SOURCES.json` (D1).

## Pieces, at 1080×1920 (1920×1080 in brackets)

| Piece | Component | Where and how big |
|---|---|---|
| Headline box | `HeadlineBox` | Top left at x 56, y 96 (64, 56). 84 px (64 px), padding 26/40. Line 1 ink, line 2 red, two lines at most. On screen at full size on frame 0. |
| Label | `Leader` | Yellow dot 14 px (11) on the subject, white 6 px (4) line, label 44 px caps (34) with a 36 px sub-line (28). |
| Tag | `HighlightTag` | Ink on yellow, 56 px (44), centred on its point. |
| Small print | `SmallPrint` | Permanent Marker 36 px (28), bottom right, 640 px (150) from the bottom, above the caption zone. Credits only (photo, map, CC BY). No "not to scale" or "3D illustration" labels on screen (owner, 2026-12-07); note those in SOURCES and the post description. |
| Captions | `BrandCaptions` | Only when a short sets `captions: true` (off by default, E5). 68 px (54), white caps, key words ink on yellow. |

Keep text inside the middle 4:5 band (y 285 to 1635) on anything that might become a thumbnail.

## Timing, at 30 fps

| Move | Frames |
|---|---|
| Headline box on the hook | 0: already there on the first frame |
| Headline change mid-short | 6, a short slide in from the left |
| Leader: dot pops, then line draws, then label fades | 5 + 10 + 6 |
| Tag wipes in | 6 |

Key every `from` to a spoken word with `edit.at(...)`, as the other shorts do, so re-recording the VO
moves the beats with it.

## Pictures

- About 60% real photos with labels: NASA, ESA, museums, Wikimedia Commons, each declared in
  `public/SOURCES.json` and credited in the caption and description (not on screen; owner, 2026-12-08).
- About 25% 3D scenes, only where no camera can show it (the past, a reconstruction). Not labelled
  on screen; the post description says they are 3D illustrations.
- About 15% flat diagrams on Night or white, thin white lines, yellow for the one thing that matters.

The furniture is shared; the picture, structure and choreography stay unique to each short (B3).
