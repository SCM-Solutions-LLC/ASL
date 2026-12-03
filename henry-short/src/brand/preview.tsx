import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import type { CutWord } from "../edit";
import { useLayout } from "../layout";
import { COLOR } from "./tokens";
import { BrandCaptions, HeadlineBox, HighlightTag, Leader, SmallPrint } from "./ui";

// Reference stills for the brand: every piece of frame furniture on one frame, for checking sizes in
// `npx remotion studio` and for comparing a new short against. Not a short and never posted.
//   npx remotion still brand-photo out/brand-photo.png
//   npx remotion still brand-diagram out/brand-diagram.png
// The photo is public/img/kheops-pyramid.jpg, already declared in SOURCES.json (CC BY 2.5, credit on screen).

// A caption page frozen with the key word lit, as BrandCaptions would show it mid-sentence.
const page = (text: string, key: string[]): CutWord[] =>
  text.split(" ").map((t) => ({ text: t, start: 0, end: 1, key: key.includes(t), page: 0 }));

const Scrim: React.FC = () => {
  const { vertical } = useLayout();
  return (
    <AbsoluteFill
      style={{
        background: vertical
          ? "linear-gradient(transparent 66%, rgba(0,0,0,0.72) 80%)"
          : "linear-gradient(transparent 70%, rgba(0,0,0,0.7) 92%)",
      }}
    />
  );
};

export const BrandPhoto: React.FC = () => {
  const L = useLayout();
  const v = L.vertical;
  return (
    <AbsoluteFill style={{ background: COLOR.ink }}>
      <Img src={staticFile("img/kheops-pyramid.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      <Scrim />
      <HeadlineBox line1="The pyramid" line2="used to be smooth." />
      <Leader from={-30} x1={v ? 500 : 900} y1={v ? 640 : 380} x2={v ? 640 : 1080} y2={v ? 520 : 260} label="Rough steps" sub="casing stones gone" />
      <SmallPrint text="Photo: Nina Aldin Thune, Wikimedia Commons, CC BY 2.5" />
      <BrandCaptions words={page("In Cleopatra's day it was white.", ["white."])} />
    </AbsoluteFill>
  );
};

// Stars as fixed dots, so the still is the same on every render.
const STARS = Array.from({ length: 120 }, (_, i) => {
  const s = (i * 9301 + 49297) % 233280;
  return { x: (s % 1000) / 1000, y: ((s * 7) % 1000) / 1000, r: 1 + (s % 3) };
});

export const BrandDiagram: React.FC = () => {
  const L = useLayout();
  const v = L.vertical;
  const [ex, vx, y] = v ? [200, 900, 1000] : [360, 1560, 560];
  return (
    <AbsoluteFill style={{ background: COLOR.night }}>
      <svg width="100%" height="100%" style={{ position: "absolute", inset: 0 }}>
        {STARS.map((s, i) => (
          <circle key={i} cx={`${s.x * 100}%`} cy={`${s.y * 70}%`} r={s.r} fill="#fff" opacity={0.55} />
        ))}
        <circle cx={ex} cy={y} r={v ? 56 : 44} fill="#2f6fb3" stroke="#fff" strokeWidth={3} />
        <line x1={ex + 70} y1={y} x2={vx - 50} y2={y} stroke="#fff" strokeWidth={4} strokeDasharray="12 16" />
        <g transform={`translate(${vx} ${y})`} stroke="#fff" strokeWidth={5} fill="none">
          <line x1={-44} y1={0} x2={44} y2={0} />
          <circle r={22} />
          <line x1={0} y1={-22} x2={0} y2={-60} />
        </g>
      </svg>
      <HeadlineBox line1="Text Voyager 1" line2="right now." />
      <HighlightTag from={-30} x={(ex + vx) / 2} y={y - (v ? 110 : 80)} text="1 light-day" />
      <SmallPrint text="not to scale" />
      <BrandCaptions words={page("The reply comes in 2 days.", ["2", "days."])} />
    </AbsoluteFill>
  );
};

export const BRAND_STILLS = [
  { id: "brand-photo", component: BrandPhoto, width: 1080, height: 1920 },
  { id: "brand-photo-wide", component: BrandPhoto, width: 1920, height: 1080 },
  { id: "brand-diagram", component: BrandDiagram, width: 1080, height: 1920 },
  { id: "brand-diagram-wide", component: BrandDiagram, width: 1920, height: 1080 },
];
