import type { Layout } from "../layout";

// The Huhnestly brand, approved by the owner on 2026-12-02: real images first, bold black type in a
// white headline box, a yellow highlight for the one thing that matters, thin white labelled lines,
// and the honest small print on every frame. Every size here is output px at 30 fps, so a short
// reads its values from `brand(L)` and never hard-codes one. docs/brand.md is the same sheet in prose.

export const COLOR = {
  ink: "#121212",
  white: "#ffffff",
  highlight: "#f9d23c", // the one accent for "this matters": key caption word, tags, leader dots
  red: "#ef4b2f", // second line of the headline box only
  night: "#0f1420", // background for diagrams in space
  labelShadow: "rgba(0,0,0,0.55)",
} as const;

// Frames at 30 fps. The headline box is on screen at full size on frame 0 of a short: no fade, no
// slide, because the hook has to read in the first two seconds even when the feed autoplays muted.
export const MOTION = {
  headlineSwap: 6, // old box out, new box in, when the headline changes mid-short
  leaderDraw: 10, // a label line draws from the dot to the label
  labelFade: 6, // the label fades in as the line finishes
  tagWipe: 6, // a highlight tag wipes in left to right
  dotPop: 5, // the yellow dot on the subject pops in before the line draws
} as const;

export type BrandSizes = {
  headline: { x: number; y: number; padX: number; padY: number; fontSize: number; maxWidth: number };
  label: { fontSize: number; subSize: number; line: number; dot: number };
  tag: { fontSize: number; padX: number; padY: number };
  smallPrint: { right: number; bottom: number; fontSize: number };
  captions: { fontSize: number; y: number; anchor: "top" | "bottom"; maxWidth: number; keyPad: number };
};

// 1080×1920 (posted) and 1920×1080 (the wide cut). The vertical numbers are the mock-ups ×4.
const VERTICAL: BrandSizes = {
  headline: { x: 56, y: 96, padX: 40, padY: 26, fontSize: 84, maxWidth: 900 },
  label: { fontSize: 44, subSize: 36, line: 6, dot: 14 },
  tag: { fontSize: 56, padX: 28, padY: 10 },
  smallPrint: { right: 56, bottom: 640, fontSize: 36 }, // sits just above the caption zone
  captions: { fontSize: 68, y: 1480, anchor: "top", maxWidth: 940, keyPad: 14 },
};

const WIDE: BrandSizes = {
  headline: { x: 64, y: 56, padX: 32, padY: 20, fontSize: 64, maxWidth: 1100 },
  label: { fontSize: 34, subSize: 28, line: 4, dot: 11 },
  tag: { fontSize: 44, padX: 22, padY: 8 },
  smallPrint: { right: 64, bottom: 150, fontSize: 28 },
  captions: { fontSize: 54, y: 24, anchor: "bottom", maxWidth: 1600, keyPad: 10 },
};

export const brand = (L: Layout): BrandSizes => (L.vertical ? VERTICAL : WIDE);
