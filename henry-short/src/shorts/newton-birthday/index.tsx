import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HighlightTag } from "../../brand/ui";
import { makeEdit } from "../../edit";
import alignment from "../../generated/newton-birthday.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";
import { EuropeMap, mapProj } from "./map";

// Newton's Christmas birthday. The idea (B3) is a story with a turn: a newborn nobody expects to
// live, told by his own family; the reveal that he is Isaac Newton; the odd fact that his birthday
// has two dates; and the payoff, that the Christmas baby later drafted a calendar that moved
// Christmas. Clay scenes (tools/blender/newton_birthday.py, own work) carry the people and the
// calendars; the real pictures are the 1689 portrait and the 1582 Siena panel of Pope Gregory's
// calendar commission; the map is Natural Earth.
//
// VO: Qwen3-TTS channel voice (`npm run tts:qwen -- newton-birthday`), script/newton-birthday.txt,
// fact-checked in factcheck/newton-birthday.json. No burned-in captions (E5), no headline boxes and
// no on-screen credits (owner, December 2026): credits are in the description.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

export const F = {
  but: at("but", 0),
  way: at("the", 0), // "The way he told it"
  sat: at("on", 1), // "On the way, they simply sat down"
  down: at("down"),
  need: at("no"),
  wrong: at("they", 3), // "They were wrong"
  isaac: at("isaac"),
  birthday: at("but", 1),
  england: at("england", 0),
  dec: at("december", 0),
  france: at("france", 0),
  jan: at("january", 0),
  two: at("two", 1),
  old: at("the", 5),
  eleven: at("eleven", 0),
  long: at("long"),
  doesnt: at("doesn't"),
  spring: at("spring"),
  earlier: at("earlier"),
  so: at("so", 0),
  pope: at("pope"),
  rome: at("rome"),
  oct4: at("october", 0),
  followed: at("followed"),
  oct15: at("october", 1),
  protestant: at("protestant"),
  kept: at("kept"),
  years: at("years", 0),
  around: at("around"),
  worked: at("worked"),
  draft: at("and", 5),
  moved: at("moved"),
  jan1: at("january", 1),
  jan2: at("january", 2),
  never: at("never"),
  papers: at("papers"),
  y1752: at("in", 5),
  eleven2: at("eleven", 1),
  gone: at("newton", 2),
  today: at("today"),
  d25: at("december", 2),
  j4: at("january", 3),
  if: at("if"),
  end: edit.duration,
};

const X = 8; // shot transition, frames
const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const s = 1.05 - 0.05 * i;
  return <AbsoluteFill style={{ opacity: i, scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.45 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 78% 62% at 50% 46%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />
);

// A clay clip, rendered to the exact length of its shot (see CLIPS).
const Clay: React.FC<{ name: string; a: number }> = ({ name, a }) => {
  const { W, H, v } = useP();
  const src = staticFile(`3d/newton-birthday/${name}.mp4`);
  return (
    <Sequence from={a} layout="none">
      <AbsoluteFill style={{ background: "#120d0a" }}>
        {v ? null : <OffthreadVideo muted src={src} style={{ position: "absolute", inset: -80, width: W + 160, height: H + 160, objectFit: "cover", filter: "blur(40px) brightness(0.5)" }} />}
        <OffthreadVideo muted src={src} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: v ? "cover" : "contain" }} />
      </AbsoluteFill>
    </Sequence>
  );
};

// A painting in depth: the picture pushes in over a blurred, darker copy of itself that moves the
// other way, with a slow sweep of candle-coloured light across the canvas.
const Painting: React.FC<{ src: string; aspect: number; a: number; b: number; from: [number, number, number]; to: [number, number, number] }> = ({ src, aspect, a, b, from, to }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const k = inOut(ramp(f, a, b));
  const [cx, cy, w] = [0, 1, 2].map((i) => lerp(from[i], to[i], k)); // centre (fractions) and visible width fraction
  const iw = W / w;
  const ih = iw / aspect;
  const left = Math.min(0, Math.max(W - iw, W / 2 - cx * iw));
  const top = H * 0.44 - cy * ih;
  return (
    <AbsoluteFill style={{ background: "#0c0908" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -140, width: W + 280, height: H + 280, objectFit: "cover", filter: "blur(38px) brightness(0.34)", translate: `${(0.5 - k) * 70}px 0px` }} />
      <Img src={staticFile(src)} style={{ position: "absolute", left, top, width: iw, height: ih, maxWidth: "none", filter: "contrast(1.05) brightness(1.08)", boxShadow: "0 0 120px 30px rgba(0,0,0,0.7)" }} />
      <AbsoluteFill style={{ background: `radial-gradient(circle at ${lerp(20, 78, k)}% ${lerp(30, 42, k)}%, rgba(255,190,110,0.20), transparent 46%)`, mixBlendMode: "screen" }} />
      <Vignette k={0.55} />
    </AbsoluteFill>
  );
};

const NEWTON = "img/newton-birthday/newton-kneller-1689.jpg";
const REFORM = "img/newton-birthday/calendar-reform-siena-1582.jpg";

const Reveal: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Painting src={NEWTON} aspect={2218 / 2671} a={F.wrong - X} b={F.birthday} from={v ? [0.565, 0.25, 0.36] : [0.5, 0.35, 0.9]} to={v ? [0.54, 0.41, 0.62] : [0.5, 0.42, 1]} />
      <HighlightTag from={F.isaac - 2} x={W / 2} y={H * (v ? 0.70 : 0.84)} text="ISAAC NEWTON" />
    </>
  );
};

// Pan from the Pope on his throne to the astronomer showing him the drift on a chart.
const Gregory: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Painting src={REFORM} aspect={980 / 691} a={F.so - X} b={F.rome + X} from={v ? [0.17, 0.385, 0.34] : [0.35, 0.3, 0.7]} to={v ? [0.47, 0.475, 0.42] : [0.6, 0.32, 0.8]} />
      <HighlightTag from={F.pope + 4} to={F.pope + 52} x={W / 2} y={H * (v ? 0.69 : 0.84)} text="POPE GREGORY XIII" />
    </>
  );
};

// ---------------------------------------------------------------- map
const LAND = "#8d8a6c";
const OLD = "#c9793f"; // still on the old calendar
const NEW = "#5f9fb0"; // on the new calendar since the 1580s
const WOOLSTHORPE: [number, number] = [-0.63, 52.81];
const PARIS: [number, number] = [2.35, 48.86];
const mix = (a: string, b: string, k: number) => {
  const p = (s: string, i: number) => parseInt(s.slice(i, i + 2), 16);
  return `rgb(${[1, 3, 5].map((i) => Math.round(lerp(p(a, i), p(b, i), k))).join(",")})`;
};

const Pin: React.FC<{ x: number; y: number; from: number }> = ({ x, y, from }) => {
  const f = useCurrentFrame();
  if (f < from) return null;
  const k = interpolate(f, [from, from + 7], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2.2)) });
  const p = ((f - from) % 34) / 34;
  return (
    <svg style={{ position: "absolute", inset: 0, width: "100%", height: "100%" }}>
      <circle cx={x} cy={y} r={16 + 46 * p} fill="none" stroke={COLOR.highlight} strokeWidth={5} opacity={0.8 * (1 - p)} />
      <circle cx={x} cy={y} r={17 * k} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={5} />
    </svg>
  );
};

const TwoDates: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const u = v ? W / 1080 : W / 1500;
  const a = F.birthday - X;
  const k1 = inOut(ramp(f, a, F.dec));
  const k2 = inOut(ramp(f, F.france - 22, F.jan - 4));
  const k3 = inOut(ramp(f, F.two - 24, F.old));
  const drift = ramp(f, a, F.old); // a slow push the whole way, so the map never stands still
  const lon = lerp(lerp(-1.0, -0.8, k1), 0.9, k2) + k3 * 1.6;
  const lat = lerp(lerp(52.2, 52.4, k1), 50.4, k2) - k3 * 0.7;
  const scale = lerp(lerp(3400, 5000, k1), 4200, k2) * u * (1 - 0.28 * k3) * (1 + 0.16 * drift);
  const P = mapProj(W, H, lon, lat, scale);
  const [ex, ey] = P(WOOLSTHORPE) ?? [0, 0];
  const [px, py] = P(PARIS) ?? [0, 0];
  const e = ease(ramp(f, F.england, F.england + 12));
  const g = ease(ramp(f, F.france - 6, F.france + 8));
  const others = ease(ramp(f, F.two - 6, F.two + 12));
  const fill = (n: string) => (n === "United Kingdom" ? mix(LAND, OLD, e) : n === "France" ? mix(LAND, NEW, g) : ["Spain", "Portugal", "Italy"].includes(n) ? mix(LAND, NEW, others) : LAND);
  return (
    <AbsoluteFill>
      <EuropeMap W={W} H={H} lon={lon} lat={lat} scale={scale} fill={fill} />
      <Pin x={ex} y={ey} from={F.england} />
      <HighlightTag from={F.dec - 2} x={Math.max(W * 0.36, Math.min(ex, W * 0.64))} y={ey - 92 * u} text="DEC 25, 1642" />
      <Pin x={px} y={py} from={F.france} />
      <HighlightTag from={F.jan - 2} x={Math.max(W * 0.36, Math.min(px, W * 0.64))} y={py + 96 * u} text="JAN 4, 1643" />
      <Vignette k={0.5} />
    </AbsoluteFill>
  );
};

// England holds out: the countries that switched in the 1580s are blue, and the years run by.
const HoldOut: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const u = v ? W / 1080 : W / 1500;
  const k = inOut(ramp(f, F.protestant - X, F.around));
  const scale = lerp(2350, 3700, k) * u;
  const lon = lerp(1.5, -1.2, k);
  const lat = lerp(48.2, 52.6, k);
  const n = ease(ramp(f, F.protestant - X, F.protestant + 14));
  const year = Math.round(lerp(1582, 1752, ease(ramp(f, F.kept, F.years + 8))));
  const P = mapProj(W, H, lon, lat, scale);
  const [ex, ey] = P(WOOLSTHORPE) ?? [0, 0];
  const glow = 0.12 * Math.sin(f / 5);
  const fill = (c: string) => (c === "United Kingdom" ? mix(OLD, "#f2b071", 0.25 + glow) : ["France", "Spain", "Portugal", "Italy"].includes(c) ? mix(LAND, NEW, n) : LAND);
  return (
    <AbsoluteFill>
      <EuropeMap W={W} H={H} lon={lon} lat={lat} scale={scale} fill={fill} />
      <Pin x={ex} y={ey} from={F.protestant} />
      <HighlightTag from={F.kept - 2} x={W / 2} y={H * (v ? 0.68 : 0.84)} text={`${year}`} />
      <Vignette k={0.5} />
    </AbsoluteFill>
  );
};

const CaesarClock: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Clay name="caesar" a={F.old - X} />
      <HighlightTag from={F.eleven - 2} x={W / 2} y={H * (v ? 0.74 : 0.86)} text="11 MINUTES TOO LONG" />
    </>
  );
};

// ---------------------------------------------------------------- the cut
// [clip name, first frame, last frame]. A clay shot starts X frames early, under the one before it.
export const CLIPS: Record<string, [number, number]> = {
  cradle: [0, F.way - X],
  walk: [F.way - X, F.sat - X],
  stile: [F.sat - X, F.wrong - X],
  caesar: [F.old - X, F.doesnt - 4 - X],
  spring: [F.doesnt - 4 - X, F.so - X],
  oct: [F.rome - 4 - X, F.protestant - X],
  study: [F.around - X, F.draft - X],
  move: [F.draft - X, F.never - 10 - X],
  chest: [F.never - 10 - X, F.y1752 - X],
  sept: [F.y1752 - X, F.gone - X],
  birthday: [F.today - 4 - X, F.end],
};
const plain = ["cradle", "walk", "stile", "spring", "oct", "study", "move", "chest", "sept", "birthday"];

const Ui: React.FC = () => (
  <AbsoluteFill style={{ background: "#120d0a" }}>
    {/* later shots are drawn over earlier ones, so each fades in on top of the last */}
    {[
      ...plain.map((n) => ({ a: CLIPS[n][0], b: CLIPS[n][1], el: <Clay name={n} a={CLIPS[n][0]} /> })),
      { a: F.wrong - X, b: F.birthday - X, el: <Reveal /> },
      { a: F.birthday - X, b: F.old - X, el: <TwoDates /> },
      { a: CLIPS.caesar[0], b: CLIPS.caesar[1], el: <CaesarClock /> },
      { a: F.so - X, b: F.rome - 4 - X, el: <Gregory /> },
      { a: F.protestant - X, b: F.around - X, el: <HoldOut /> },
      { a: F.gone - X, b: F.today - 4 - X, el: <Painting src={NEWTON} aspect={2218 / 2671} a={F.gone - X} b={F.today} from={[0.54, 0.41, 0.62]} to={[0.565, 0.26, 0.38]} /> },
    ]
      .sort((p, q) => p.a - q.a)
      .map((s) => <Shot key={s.a} a={s.a} b={s.b}>{s.el}</Shot>)}
    <FollowCard from={edit.voEnd - 6} />
  </AbsoluteFill>
);

export const newtonBirthday: Short = {
  slug: "newton-birthday",
  title: "The baby born on Christmas who planned to move it",
  edit,
  looks: [{ id: "Clay", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "history",
  musicLevel: 0.25,
  sfx: [
    { at: F.down, name: "thud", volume: 0.14 },
    { at: F.isaac, name: "whoosh", volume: 0.2 },
    { at: F.dec, name: "pop", volume: 0.2 },
    { at: F.jan, name: "pop", volume: 0.2 },
    { at: F.eleven, name: "tap", volume: 0.25 },
    { at: F.followed, name: "flick", volume: 0.3 },
    { at: F.followed + 12, name: "flick", volume: 0.25 },
    { at: F.oct15, name: "thud", volume: 0.2 },
    { at: F.jan1 + 6, name: "tap", volume: 0.35 },
    { at: F.jan2 + 6, name: "tap", volume: 0.35 },
    { at: F.papers, name: "thud", volume: 0.25 },
    { at: F.eleven2, name: "flick", volume: 0.3 },
    { at: F.eleven2 + 12, name: "flick", volume: 0.25 },
    { at: F.d25, name: "pop", volume: 0.18 },
    { at: F.j4, name: "pop", volume: 0.18 },
  ],
};
