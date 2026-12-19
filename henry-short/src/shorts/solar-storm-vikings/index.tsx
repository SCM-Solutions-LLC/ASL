import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER } from "../../fonts";
import alignment from "../../generated/solar-storm-vikings.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";
import { EARTH_R, Globe, RING_993, WoodScene, logPoint, ringRadii, surf, toScreen, type LogSpec, type V3 } from "./three";

// The solar storm that dated the Vikings. The idea (B3): open on the famous storm everyone has heard
// of (Carrington, 1859: telegraph paper on fire), then turn it round: trees did not record that one,
// but they did record a far bigger blast in 993, and that one ring is the time stamp that dated the
// Norse camp at L'Anse aux Meadows to 1021 (Kuitems et al. 2021, Nature, CC BY 4.0).
// Real pictures carry the proof beats (NASA's SDO flare footage, the ASTER image of the site with
// NASA's own arrow, the paper's photos of the cut wood); 3D carries what no camera shows (the storm
// reaching Earth, the aurora spreading south, the rings, the count out to the bark).
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- solar-storm-vikings`), script and
// SOURCES in script/solar-storm-vikings.txt, fact-checked in factcheck/solar-storm-vikings.json.
// No burned-in captions (E5), no credit lines on screen (credits go in every caption).
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  start: 0,
  // hook
  telegraph: at("telegraph", 0),
  fire: at("fire"),
  but: at("in", 1), // "In 993, ..."
  bigger: at("bigger", 0),
  and: at("that", 0), // "That tree-ring mark ..."
  exact: at("exact", 0),
  vikingsHook: at("vikings", 0),
  connQ: at("so", 0), // "So how are all three connected?"
  // the storm: no clear trace
  less: at("here's"), // "Here's the catch: the 1859 storm left no clear trace in tree rings."
  startStorm: at("here's"),
  yet: at("left"),
  sparks: at("left"),
  haywire: at("left"),
  september: at("left"),
  carrington: at("left"),
  brilliant: at("left"),
  auroras: at("left"),
  cuba: at("left"),
  hawaii: at("left"),
  cedar: at("trace"),
  trace: at("trace"),
  // what trees do record
  takes: at("takes"),
  burst: at("burst"),
  high: at("make"),
  extra: at("jump", 0), // "a clear jump in carbon-14"
  lock: at("lock"),
  ring1: at("ring", 0),
  y2013: at("that", 2), // "That happened in 993, ..."
  y993: at("993", 1),
  trees2: at("trees", 2),
  hemispheres: at("world"),
  same: at("once"),
  most: at("so", 1),
  link1: at("so", 1), // "So the 993 ring works like a date stamp ..."
  stamp1: at("date", 0),
  // the Vikings
  now: at("now"),
  greenland: at("norse"),
  lanse: at("newfoundland"),
  newfoundland: at("newfoundland"),
  decades: at("nobody"),
  older: at("nobody"),
  so1: at("so", 2), // "So scientists found the 993 date stamp ..."
  three: at("three", 1),
  viking: at("viking"),
  metal: at("wood"),
  each: at("then"),
  jump2: at("then"),
  counted: at("counted"),
  bark: at("bark"),
  cut: at("bark"),
  all: at("all", 2),
  y1021: at("1021", 0),
  connect: at("1021", 0),
  noMark: at("1021", 0),
  markDid: at("1021", 0),
  dated: at("1021", 0),
  thats: at("that's", 0),
  earliest: at("earliest"),
  four: at("four"),
  columbus: at("columbus"),
  ask: at("if"),
  past: at("past"),
  end: edit.duration,
};
const FOLLOW = F.past + 18; // the card comes up as the closing question ends; nothing is spoken over it

const HEADLINES = false; // Saawan, 14 Dec: no white headline boxes (platform captions instead)
const X = 8; // shot transition, frames

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mix3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.06 - 0.06 * i) * (1 + 0.08 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.7 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />;

// A real photograph: full frame in 9:16 with a slow push and drift; in 16:9 a large print over a
// blurred copy of itself.
const Photo: React.FC<{ src: string; aspect: number; a: number; b: number; z0?: number; z1?: number; x0?: number; x1?: number; y0?: number; y1?: number; filter?: string; fit?: "cover" | "contain"; boxW?: number }> = ({
  src,
  aspect,
  a,
  b,
  z0 = 1,
  z1 = 1.14,
  x0 = 0.5,
  x1 = 0.5,
  y0 = 0.5,
  y1 = 0.5,
  filter = "contrast(1.08) brightness(1.08)",
  fit = "cover",
  boxW,
}) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, a, b));
  const z = z0 + (z1 - z0) * t;
  const w = boxW ?? (v ? W : W * 0.66);
  const h = boxW ? w / aspect : v ? H : w / aspect;
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${filter} blur(34px) brightness(0.45)` }} />
      <div style={{ position: "absolute", left: (W - w) / 2, top: (H - h) / 2, width: w, height: h, overflow: "hidden", boxShadow: boxW || !v ? "0 30px 90px rgba(0,0,0,0.6)" : undefined }}>
        <Img
          src={staticFile(src)}
          style={{ width: "100%", height: "100%", objectFit: fit, objectPosition: `${(x0 + (x1 - x0) * t) * 100}% ${(y0 + (y1 - y0) * t) * 100}%`, filter, scale: `${z}`, transformOrigin: `${(x0 + (x1 - x0) * t) * 100}% ${(y0 + (y1 - y0) * t) * 100}%` }}
        />
      </div>
      <Vignette k={0.45} />
    </AbsoluteFill>
  );
};

// Real footage, cropped to fill the frame, with a slow push. `focus` is the horizontal centre of the
// crop (0..1 of the clip's width).
const Clip: React.FC<{ src: string; a: number; skip?: number; focus?: number; z0?: number; z1?: number; dur: number; filter?: string }> = ({ src, a, skip = 0, focus = 0.5, z0 = 1.0, z1 = 1.12, dur, filter = "contrast(1.08) saturate(1.1)" }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = z0 + (z1 - z0) * inOut(ramp(f, a, a + dur));
  const w = v ? H * (16 / 9) : W;
  const h = v ? H : W * (9 / 16);
  const left = v ? W / 2 - focus * w : 0;
  return (
    <Sequence from={a} layout="none">
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        <OffthreadVideo muted src={staticFile(src)} trimBefore={skip} style={{ position: "absolute", left, top: (H - h) / 2, width: w, height: h, objectFit: "cover", filter, scale: `${z}`, transformOrigin: `${focus * 100}% 50%` }} />
        <Vignette k={0.4} />
      </AbsoluteFill>
    </Sequence>
  );
};

// A big centred caption card used for the year beats (white plate, ink text, one word yellow).
const Big: React.FC<{ from: number; text: string; sub?: string; y?: number; to?: number }> = ({ from, text, sub, y, to = Infinity }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  if (f < from) return null;
  const k = spring({ frame: f - from, fps, config: { damping: 13, mass: 0.7 } });
  const o = Number.isFinite(to) ? 1 - ramp(f, to, to + 8) : 1;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: y ?? H * (v ? 0.7 : 0.72), display: "flex", flexDirection: "column", alignItems: "center", opacity: Math.min(1, k * 1.4) * o, scale: `${0.8 + 0.2 * Math.min(1, k)}` }}>
      <div style={{ background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 150 : 110, lineHeight: 1, padding: v ? "14px 40px" : "10px 30px", letterSpacing: "-0.03em", boxShadow: "0 20px 60px rgba(0,0,0,0.55)" }}>{text}</div>
      {sub ? <div style={{ marginTop: 18, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 50 : 38, color: COLOR.white, textShadow: "0 3px 14px rgba(0,0,0,0.9)", maxWidth: W * 0.86, textAlign: "center" }}>{sub}</div> : null}
    </div>
  );
};

// ---------------------------------------------------------------- sparks and a burning paper tape

// Sparks jump from a point (x, y) on screen; a strip of paper tape below it curls, scorches and catches.
// Drawn over a picture of a telegraph; an illustration of NASA's "set their telegraph paper on fire".
const SPARKS = Array.from({ length: 90 }, (_, i) => ({
  t0: random(`sp-t-${i}`) * 3.2,
  a: -Math.PI / 2 + (random(`sp-a-${i}`) - 0.5) * 2.6,
  v: 260 + 600 * random(`sp-v-${i}`),
  life: 0.25 + 0.45 * random(`sp-l-${i}`),
  s: 2 + 4 * random(`sp-s-${i}`),
}));
const Sparks: React.FC<{ a: number; x: number; y: number; k?: number }> = ({ a, x, y, k = 1 }) => {
  const f = useCurrentFrame();
  const { fps, W, H } = useP();
  const t = (f - a) / fps;
  if (t < 0) return null;
  const arc = Math.sin(t * 37) * Math.sin(t * 11.3) > 0.2;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, mixBlendMode: "screen" }}>
      <defs>
        <radialGradient id="sp-g">
          <stop offset="0" stopColor="#ffffff" />
          <stop offset="0.3" stopColor="#bfe4ff" stopOpacity="0.9" />
          <stop offset="1" stopColor="#5aa0ff" stopOpacity="0" />
        </radialGradient>
      </defs>
      {arc ? <circle cx={x} cy={y} r={70 * k} fill="url(#sp-g)" opacity={0.9} /> : <circle cx={x} cy={y} r={34 * k} fill="url(#sp-g)" opacity={0.6} />}
      {arc
        ? Array.from({ length: 3 }, (_, j) => {
            const pts = Array.from({ length: 7 }, (_, q) => `${x + (random(`ar-${Math.floor(t * 20)}-${j}-${q}x`) - 0.5) * 70 * (q / 6) + (j - 1) * 40 * (q / 6)},${y - q * 22 + (random(`ar-${Math.floor(t * 20)}-${j}-${q}y`) - 0.5) * 12}`).join(" ");
            return <polyline key={j} points={pts} fill="none" stroke="#e8f6ff" strokeWidth={3} opacity={0.9} />;
          })
        : null}
      {SPARKS.map((s, i) => {
        const tt = (((t - s.t0) % 3.2) + 3.2) % 3.2;
        if (tt > s.life) return null;
        const px = x + Math.cos(s.a) * s.v * tt;
        const py = y + Math.sin(s.a) * s.v * tt + 900 * tt * tt;
        return <circle key={i} cx={px} cy={py} r={s.s * k * (1 - tt / s.life)} fill="#fff4c8" opacity={1 - tt / s.life} />;
      })}
    </svg>
  );
};

const Flames: React.FC<{ a: number; x: number; y: number; w: number; k?: number }> = ({ a, x, y, w, k = 1 }) => {
  const f = useCurrentFrame();
  const { fps, W, H } = useP();
  const t = (f - a) / fps;
  if (t < 0) return null;
  const grow = Math.min(1, t / 0.8) * k;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, mixBlendMode: "screen" }}>
      <defs>
        <radialGradient id="fl-g" cx="0.5" cy="0.8" r="0.7">
          <stop offset="0" stopColor="#fff6c0" />
          <stop offset="0.35" stopColor="#ffb02e" stopOpacity="0.95" />
          <stop offset="0.75" stopColor="#ff4a10" stopOpacity="0.5" />
          <stop offset="1" stopColor="#ff2a00" stopOpacity="0" />
        </radialGradient>
      </defs>
      {Array.from({ length: 14 }, (_, i) => {
        const u = i / 13;
        const fl = 0.6 + 0.4 * Math.sin(t * (9 + i) + i * 1.7) * Math.sin(t * 4.3 + i);
        const hh = (60 + 110 * random(`fl-h-${i}`)) * fl * grow;
        const cx = x + (u - 0.5) * w + Math.sin(t * 6 + i) * 6;
        return <ellipse key={i} cx={cx} cy={y - hh * 0.45} rx={18 + 16 * random(`fl-w-${i}`)} ry={hh * 0.6} fill="url(#fl-g)" opacity={0.85} />;
      })}
    </svg>
  );
};

// ---------------------------------------------------------------- shots

// 1. The Sun: NASA SDO footage of the 29 March 2014 X-class flare, pushing in as it flashes.
const Flare: React.FC = () => <Clip src="video/solar-storm-vikings/sdo-flare-2014-a.mp4" a={0} skip={30} focus={0.27} z0={1.0} z1={1.2} dur={F.telegraph} />;

// 2. The telegraph: a drawn 1850s telegraph key and register (in the SVG below), sparking, its paper
// tape catching fire. Illustration of NSUN's wording.
const TelegraphDesk: React.FC<{ a: number; burn?: boolean }> = ({ a, burn = true }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, a, a + 90));
  const cx = W / 2;
  const cy = H * (v ? 0.58 : 0.56);
  const s = (v ? W / 1080 : H / 1080) * (1.0 + 0.12 * t);
  const keyX = cx + 120 * s,
    keyY = cy - 60 * s;
  const tapeY = cy + 180 * s;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 55%, #3a2a1c 0%, #120c08 75%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="td-wood" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#6b4426" />
            <stop offset="1" stopColor="#3a2414" />
          </linearGradient>
          <linearGradient id="td-brass" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0" stopColor="#f3d68a" />
            <stop offset="0.5" stopColor="#b88a3a" />
            <stop offset="1" stopColor="#6e4f1e" />
          </linearGradient>
          <linearGradient id="td-paper" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#efe3c4" />
            <stop offset="1" stopColor="#d9c9a2" />
          </linearGradient>
        </defs>
        <g transform={`translate(${cx},${cy}) scale(${s}) translate(${-cx},${-cy})`}>
          {/* desk */}
          <rect x={cx - 700} y={cy + 120} width={1400} height={600} fill="url(#td-wood)" />
          {Array.from({ length: 14 }, (_, i) => (
            <path key={i} d={`M${cx - 700},${cy + 150 + i * 40} C${cx - 200},${cy + 140 + i * 40 + 12 * Math.sin(i)} ${cx + 200},${cy + 160 + i * 40} ${cx + 700},${cy + 148 + i * 40}`} stroke="#2a180c" strokeOpacity={0.35} strokeWidth={3} fill="none" />
          ))}
          {/* the register: a wooden base, brass clockwork drum, paper reel */}
          <rect x={cx - 420} y={cy - 40} width={360} height={170} rx={12} fill="#4a2e18" stroke="#1d120a" strokeWidth={4} />
          <circle cx={cx - 330} cy={cy - 90} r={80} fill="#efe3c4" stroke="#8a7650" strokeWidth={5} />
          <circle cx={cx - 330} cy={cy - 90} r={22} fill="#6e4f1e" />
          <rect x={cx - 250} y={cy - 70} width={150} height={60} rx={8} fill="url(#td-brass)" />
          <circle cx={cx - 175} cy={cy - 40} r={38} fill="url(#td-brass)" stroke="#5a3f14" strokeWidth={3} />
          {/* paper tape running from the reel over the drum and off the desk edge */}
          <path d={`M${cx - 330},${cy - 170} L${cx - 175},${cy - 78} L${cx - 60},${cy + 60} L${cx + 40},${tapeY}`} stroke="url(#td-paper)" strokeWidth={26} fill="none" />
          {Array.from({ length: 8 }, (_, i) => (
            <rect key={i} x={cx - 140 + i * 22} y={cy + 4 + i * 26} width={i % 3 === 0 ? 14 : 5} height={4} fill="#2b2b2b" transform={`rotate(52 ${cx - 140 + i * 22} ${cy + 4 + i * 26})`} />
          ))}
          {/* the key: brass lever on a wooden block */}
          <rect x={keyX - 40} y={keyY + 40} width={360} height={70} rx={10} fill="#4a2e18" stroke="#1d120a" strokeWidth={4} />
          <rect x={keyX} y={keyY + 10} width={290} height={22} rx={8} fill="url(#td-brass)" transform={`rotate(-6 ${keyX} ${keyY + 20})`} />
          <circle cx={keyX + 270} cy={keyY - 8} r={30} fill="#1d1d1d" stroke="#5a5a5a" strokeWidth={4} />
          <circle cx={keyX + 30} cy={keyY + 28} r={16} fill="url(#td-brass)" />
          {/* wires */}
          <path d={`M${keyX - 40},${keyY + 80} C${keyX - 200},${keyY + 200} ${cx - 120},${cy + 40} ${cx - 120},${cy + 40}`} stroke="#1a1a1a" strokeWidth={6} fill="none" />
          <path d={`M${keyX + 320},${keyY + 80} C${keyX + 420},${keyY + 120} ${keyX + 460},${keyY - 300} ${W + 200},${keyY - 380}`} stroke="#1a1a1a" strokeWidth={6} fill="none" />
        </g>
      </svg>
      <Sparks a={a + 6} x={keyX + 30 * s} y={keyY + 26 * s} k={s} />
      <Sparks a={a + 14} x={cx - 175 * s} y={cy - 40 * s} k={s * 0.8} />
      {burn ? <Flames a={a + 24} x={cx - 20 * s} y={cy + 120 * s} w={90 * s} k={s} /> : null}
      <Vignette k={0.55} />
    </AbsoluteFill>
  );
};

// 3. Trees: a log end, the ring of 993 glowing. (Which year is not said yet.)
const LOG_A: LogSpec = { seed: "log-a", at: [0, 0, 0], tilt: 0.0, scale: 1 };
const TreesHook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps, v } = useP();
  const t = (f - F.but) / fps;
  const k = inOut(ramp(f, F.but - X, F.and));
  const pos = mix3([0.4, 3.6, 3.6], [0.1, 2.9, 1.9], k);
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={pos} look={[0, 0, 0.1]} fov={v ? 48 : 34} logs={[{ ...LOG_A, rot: 0.3 + t * 0.05, glow: ramp(f, F.bigger - 6, F.bigger + 10) }]} />
      <HighlightTag from={F.bigger} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="AN EVEN BIGGER BLAST" />
    </>
  );
};

// 4. The Viking site from orbit: NASA's ASTER image of L'Anse aux Meadows (Aug 2021). NASA's own
// white arrow marks the site, at about (0.315, 0.32) of the picture.
const SITE = "img/solar-storm-vikings/lanse-aux-meadows-aster-2021.jpg"; // 975×1043
const SITE_AT: [number, number] = [0.33, 0.32];
const VikingTease: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Photo src={SITE} aspect={975 / 1043} a={F.and - X} b={F.september} z0={1.0} z1={1.5} x0={0.5} x1={SITE_AT[0]} y0={0.5} y1={SITE_AT[1]} filter="contrast(1.1) brightness(1.05) saturate(0.85)" />
      <HighlightTag from={F.exact} x={W / 2} y={H * (v ? 0.76 : 0.84)} text="VIKINGS WERE HERE IN: ????" />
    </>
  );
};

// 5. Carrington's flare, 1 Sept 1859: his own drawing of sunspot group 520 (public domain). C22 Fig. 1
// caption: "The initial (A and B) and final (C and D) positions of the white-light emission are
// indicated." The two glows sit on his A and B as "brilliant white light" is spoken.
const CAR = "img/solar-storm-vikings/carrington-1859-drawing.jpg"; // 2400×1557
const CAR_A: [number, number] = [0.623, 0.65];
const CAR_B: [number, number] = [0.673, 0.595];
const Carrington: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const aspect = 2400 / 1557;
  const ih = v ? H : H * 1.0;
  const iw = ih * aspect;
  const fx = 0.64,
    fy = 0.6;
  const left = Math.min(0, Math.max(W - iw, W / 2 - fx * iw));
  const z = 1 + (v ? 0.45 : 0.7) * inOut(ramp(f, F.september - X, F.less));
  const g = ramp(f, F.brilliant - 4, F.brilliant + 8) * (0.85 + 0.15 * Math.sin(f / 3));
  return (
    <AbsoluteFill style={{ background: "#f4f1ea", overflow: "hidden" }}>
      <div style={{ position: "absolute", left, top: (H - ih) / 2, width: iw, height: ih, scale: `${z}`, transformOrigin: `${fx * iw}px ${fy * ih}px` }}>
        <Img src={staticFile(CAR)} style={{ width: "100%", height: "100%", filter: "contrast(1.12)" }} />
        {[CAR_A, CAR_B].map(([u, w], k) => (
          <div key={k} style={{ position: "absolute", left: u * iw, top: w * ih, width: 70, height: 70, translate: "-50% -50%", borderRadius: "50%", opacity: g, background: "radial-gradient(circle, #fff 0%, #fffbe0 30%, rgba(255,235,150,0.6) 55%, rgba(255,220,120,0) 75%)", boxShadow: `0 0 ${60 * g}px ${30 * g}px rgba(255,230,140,0.55)` }} />
        ))}
      </div>
      <Vignette k={0.35} />
      <HighlightTag from={F.carrington - 2} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="CARRINGTON'S DRAWING, 1859" />
    </AbsoluteFill>
  );
};

// Globe cameras. Sun direction is fixed in world space; the Earth turns under it via `spin`.
const SUN_DIR: V3 = [0.95, 0.18, 0.25];

// 6. Less than a day later: the blast reaches Earth. Particles stream in from the Sun's side.
const Arrival: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.less) / fps;
  const k = inOut(ramp(f, F.less - X, F.sparks));
  const pos = mix3([110, 120, 300], [150, 80, 240], k);
  return (
    <>
      <Globe W={W} H={H} t={t} pos={pos} look={[10, 20, 0]} fov={v ? 46 : 32} sun={SUN_DIR} particles={ramp(f, F.less, F.less + 20)} pulse={0.6 * ramp(f, F.less + 18, F.haywire)} spin={0.5} />
    </>
  );
};

// 7a. Sparks: the telegraph again.
const SparksShot: React.FC = () => <TelegraphDesk a={F.sparks - X} burn={false} />;

// 7b. Auroras spreading south over the Americas, on the night side. The band is an illustration; the
// two leaders mark NSUN's southernmost sightings named in the VO.
const CUBA: [number, number] = [-79.5, 22.0];
const HAWAII: [number, number] = [-155.5, 19.8];
const Aurora: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.auroras) / fps;
  const k = inOut(ramp(f, F.auroras - X, F.yet));
  const look = surf(-105, 32, 0);
  const pos = mix3(surf(-95, 48, 330), surf(-110, 40, 300), k);
  const sun: V3 = surf(70, 10, 1); // the Sun over the far side: the Americas in darkness
  const fov = v ? 50 : 34;
  const c = toScreen(W, H, pos, look, fov, surf(CUBA[0], CUBA[1], EARTH_R * 1.01));
  const h = toScreen(W, H, pos, look, fov, surf(HAWAII[0], HAWAII[1], EARTH_R * 1.01));
  const edge = interpolate(f, [F.auroras - 4, F.cuba + 10], [62, 24], { ...clamp, easing: Easing.out(Easing.cubic) });
  return (
    <>
      <Globe W={W} H={H} t={t} pos={pos} look={look} fov={fov} sun={sun} night={1.6} aurora={ramp(f, F.auroras - 6, F.auroras + 10)} auroraEdge={edge} markers={[{ lon: CUBA[0], lat: CUBA[1], o: ramp(f, F.cuba - 4, F.cuba) }, { lon: HAWAII[0], lat: HAWAII[1], o: ramp(f, F.hawaii - 4, F.hawaii) }]} />
      <Leader from={F.cuba - 2} x1={c[0]} y1={c[1]} x2={c[0] + W * 0.12} y2={c[1] + H * 0.12} label="Cuba" />
      <Leader from={F.hawaii - 2} x1={h[0]} y1={h[1]} x2={h[0] + W * 0.1} y2={h[1] + H * 0.14} label="Hawaii" />
    </>
  );
};

// 8. No clear trace in a cedar: a log, one faint ring that does not stand out.
const LOG_C: LogSpec = { seed: "log-cedar", at: [0, 0, 0], scale: 1 };
const Cedar: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.yet) / fps;
  const k = inOut(ramp(f, F.yet - X, F.takes));
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={mix3([0.8, 3.2, 3.0], [0.4, 2.6, 2.0], k)} look={[0, 0, 0.1]} fov={v ? 48 : 34} warm={0.8} logs={[{ ...LOG_C, rot: -0.4 + t * 0.04, faint: ramp(f, F.cedar, F.cedar + 12) * (0.5 + 0.2 * Math.sin(t * 3)), faintAt: 10 }]} />
      <HighlightTag from={F.trace - 4} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="1859: NO CLEAR TRACE" />
    </>
  );
};

// 9. A far bigger burst: dense particles light up the upper air; carbon-14 forms.
const C14 = Array.from({ length: 70 }, (_, i) => ({ x: random(`c-x-${i}`), y: random(`c-y-${i}`), d: random(`c-d-${i}`) }));
const Burst: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.takes) / fps;
  const k = inOut(ramp(f, F.takes - X, F.lock));
  const pos = mix3([150, 70, 260], [115, 50, 195], k);
  const dots = ramp(f, F.extra - 4, F.extra + 20);
  return (
    <>
      <Globe W={W} H={H} t={t} pos={pos} look={[10, 30, 0]} fov={v ? 46 : 32} sun={SUN_DIR} particles={1} pulse={0.4 + 0.6 * ramp(f, F.burst, F.high)} spin={0.9} />
      {dots > 0 ? (
        <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
          {C14.map((d, i) => {
            const fall = ((t * 0.08 + d.d) % 1) * H * 0.2;
            return <circle key={i} cx={W * (0.15 + 0.7 * d.x)} cy={H * (0.32 + 0.18 * d.y) + fall} r={5 + 4 * d.d} fill="#9ff7c8" opacity={dots * (0.6 + 0.4 * Math.sin(t * 4 + i))} />;
          })}
        </svg>
      ) : null}
      <HighlightTag from={F.extra} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="+ EXTRA CARBON-14" />
    </>
  );
};

// 10. Into the ring: a log, one ring lighting up.
const LOG_B: LogSpec = { seed: "log-b", at: [0, 0, 0], scale: 1 };
const Lock: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.lock) / fps;
  const k = inOut(ramp(f, F.lock - X, F.y2013));
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={mix3([0.2, 2.2, 2.4], [0.05, 1.6, 1.3], k)} look={[0, 0, 0.2]} fov={v ? 48 : 34} logs={[{ ...LOG_B, rot: 0.8 + t * 0.05, glow: ramp(f, F.ring1 - 8, F.ring1 + 6) }]} />
      <HighlightTag from={F.ring1 - 2} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="THAT YEAR'S RING" />
    </>
  );
};

// 11. The 993 jump: a clean chart of carbon-14 in tree rings by year, flat, then a step up in 993.
// Shape after K21/M13: about 9 per mil in one year (drawn as a step of that size against a gentle
// wobble of under 2 per mil a year; K21: "usually fluctuates by less than 2 per mil per year").
const Jump: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const draw = ramp(f, F.y2013 - 4, F.y993 + 14);
  const x0 = W * 0.1,
    x1 = W * 0.9;
  const yBase = H * (v ? 0.62 : 0.68);
  const step = H * (v ? 0.2 : 0.26);
  const years = Array.from({ length: 21 }, (_, i) => 983 + i);
  const pts = years.map((y, i) => {
    const wob = (random(`j-${i}`) - 0.5) * step * 0.12;
    const up = y >= 993 ? step * (y === 993 ? 0.85 : 1) - (y - 994) * step * 0.012 : 0;
    return [x0 + ((x1 - x0) * i) / (years.length - 1), yBase - up + wob] as const;
  });
  const n = Math.max(2, Math.ceil(draw * pts.length));
  const xj = pts[10][0];
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1d2430 0%, #07090d 75%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={x0} y1={yBase + H * 0.08} x2={x1} y2={yBase + H * 0.08} stroke="#ffffff" strokeOpacity={0.5} strokeWidth={3} />
        {[985, 990, 995, 1000].map((y) => {
          const x = x0 + ((x1 - x0) * (y - 983)) / 20;
          return (
            <g key={y}>
              <line x1={x} y1={yBase + H * 0.08} x2={x} y2={yBase + H * 0.08 + 16} stroke="#fff" strokeOpacity={0.6} strokeWidth={3} />
              <text x={x} y={yBase + H * 0.08 + 62} fill="#fff" fillOpacity={0.8} fontFamily={CAPTION} fontWeight={800} fontSize={v ? 40 : 30} textAnchor="middle">
                {y}
              </text>
            </g>
          );
        })}
        <text x={x0} y={yBase - step - H * 0.07} fill="#9ff7c8" fontFamily={CAPTION} fontWeight={900} fontSize={v ? 44 : 32}>
          CARBON-14 IN TREE RINGS
        </text>
        <polyline points={pts.slice(0, n).map((p) => `${p[0]},${p[1]}`).join(" ")} fill="none" stroke="#9ff7c8" strokeWidth={v ? 9 : 7} strokeLinejoin="round" strokeLinecap="round" />
        {pts.slice(0, n).map((p, i) => <circle key={i} cx={p[0]} cy={p[1]} r={v ? 9 : 7} fill="#9ff7c8" />)}
        {f > F.y993 - 4 ? <line x1={xj} y1={yBase + H * 0.08} x2={xj} y2={yBase - step - H * 0.03} stroke={COLOR.highlight} strokeWidth={5} strokeDasharray="14 10" /> : null}
      </svg>
      <HighlightTag from={F.y993 - 2} x={xj} y={yBase - step - H * 0.115} text="993" />
    </AbsoluteFill>
  );
};

// 12. Both hemispheres: two logs side by side, the same ring lit in each.
const Hemis: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.trees2) / fps;
  const k = inOut(ramp(f, F.trees2 - X, F.most));
  const logs: LogSpec[] = [
    { seed: "log-n", at: [-1.15, 0, 0], scale: 0.95, rot: 0.2 + t * 0.04, glow: ramp(f, F.same - 6, F.same + 8) },
    { seed: "log-s", at: [1.15, 0, 0], scale: 0.95, rot: -0.6 - t * 0.04, glow: ramp(f, F.same - 6, F.same + 8) },
  ];
  const pos = mix3([0, 5.6, 4.8], [0, 4.8, 3.6], k);
  const fov = v ? 50 : 34;
  const pn = toScreen(W, H, pos, [0, 0, 0.3], fov, [-1.15, 0, -1.0]);
  const ps = toScreen(W, H, pos, [0, 0, 0.3], fov, [1.15, 0, -1.0]);
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={pos} look={[0, 0, 0.3]} fov={fov} logs={logs} />
      <HighlightTag from={F.hemispheres - 6} x={pn[0]} y={pn[1] - H * 0.05} text="NORTH" />
      <HighlightTag from={F.hemispheres} x={ps[0]} y={ps[1] - H * 0.05} text="SOUTH" />
    </>
  );
};

// 13. From the Sun: the SDO flare again.
const FromSun: React.FC = () => <Clip src="video/solar-storm-vikings/sdo-flare-2014-a.mp4" a={F.most - X} skip={170} focus={0.62} z0={1.15} z1={1.3} dur={F.link1 - F.most} />;

// 14. The Vikings: a flight from the Norse settlements in Greenland to Newfoundland.
const GREENLAND: [number, number] = [-45.5, 61.2]; // the Eastern Settlement area (Brattahlíð)
const LAM: [number, number] = [-55.53, 51.6]; // L'Anse aux Meadows
const Voyage: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.now) / fps;
  const k = inOut(ramp(f, F.now - X, F.lanse));
  const look = mix3(surf(-47, 57, 0), surf(-52, 55, 0), k);
  const pos = mix3(surf(-40, 58, 360), surf(-50, 55, 270), k);
  const fov = v ? 50 : 34;
  const g = toScreen(W, H, pos, look, fov, surf(GREENLAND[0], GREENLAND[1], EARTH_R * 1.01));
  const n = toScreen(W, H, pos, look, fov, surf(LAM[0], LAM[1], EARTH_R * 1.01));
  return (
    <>
      <Globe W={W} H={H} t={t} pos={pos} look={look} fov={fov} sun={surf(-40, 45, 1)} route={{ from: GREENLAND, to: LAM, draw: ramp(f, F.greenland - 6, F.lanse - 4) }} markers={[{ lon: GREENLAND[0], lat: GREENLAND[1], o: ramp(f, F.greenland - 8, F.greenland) }, { lon: LAM[0], lat: LAM[1], o: ramp(f, F.lanse - 10, F.lanse - 2) }]} />
      <Leader from={F.greenland - 2} to={F.lanse - 6} x1={g[0]} y1={g[1]} x2={g[0] + W * 0.14} y2={g[1] - H * 0.1} label="Greenland" sub="Norse settlements" />
      <Leader from={F.lanse - 8} x1={n[0]} y1={n[1]} x2={n[0] - W * 0.12} y2={n[1] + H * 0.12} label="Newfoundland" />
    </>
  );
};

// 15. The site: ASTER image with NASA's arrow, then today's reconstructed sod houses (photo 2003).
const SOD = "img/solar-storm-vikings/lanse-aux-meadows-sod-houses-2003.jpg"; // 2254×983
const Site: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const bw = v ? W * 0.9 : H * 0.8;
  const bh = bw * (1043 / 975);
  const l = (W - bw) / 2;
  const tp = v ? H * 0.24 : (H - bh) / 2;
  const swap = F.so1 + 60; // v5: the sod-house photo is no longer shown
  return (
    <>
      {f < swap + X ? (
        <>
          <Photo src={SITE} aspect={975 / 1043} a={F.lanse - X} b={swap} boxW={bw} z0={1} z1={1.06} x0={SITE_AT[0]} x1={SITE_AT[0]} y0={SITE_AT[1]} y1={SITE_AT[1]} filter="contrast(1.1) brightness(1.05) saturate(0.85)" />
          <Leader from={F.lanse + 2} x1={l + bw * 0.335} y1={tp + bh * 0.32} x2={l + bw * 0.55} y2={tp + bh * 0.62} label="L'Anse aux Meadows" sub="from orbit, 2021" />
        </>
      ) : null}
      {f >= swap ? (
        <AbsoluteFill style={{ opacity: interpolate(f, [swap, swap + X], [0, 1], clamp) }}>
          <Photo src={SOD} aspect={2254 / 983} a={swap} b={F.decades} z0={1.05} z1={1.18} x0={0.42} x1={0.55} y0={0.55} y1={0.55} filter="contrast(1.06) brightness(1.04)" />
          <HighlightTag from={swap + 6} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="RECREATED SOD HOUSES (PHOTO 2003)" />
        </AbsoluteFill>
      ) : null}
    </>
  );
};

// 16. Older radiocarbon dates: the paper's own chart of the 55 older dates (K21 Extended Data
// Fig. 3, CC BY 4.0); the grey band is the Viking Age, 793-1066.
const SPREAD = "img/solar-storm-vikings/legacy-dates-k21-edfig3.jpg"; // 2031×2517
const Spread: React.FC = () => {
  const { W, H, v } = useP();
  const bw = v ? W * 0.94 : H * 0.62;
  return (
    <>
      <Photo src={SPREAD} aspect={2031 / 2517} a={F.decades - X} b={F.so1} boxW={bw} z0={1.0} z1={1.1} x0={0.55} x1={0.55} y0={0.45} y1={0.45} filter="none" />
      <HighlightTag from={F.older - 2} x={W / 2} y={H * (v ? 0.86 : 0.9)} text="55 OLDER DATES" />
      <HighlightTag from={F.viking - 2} x={W / 2} y={H * (v ? 0.92 : 0.96)} text="GREY: THE VIKING AGE" />
    </>
  );
};

// 17. The wood: the three dated items as photographed for the paper (K21 Extended Data Fig. 5,
// photos M. Kuitems, CC BY 4.0, cropped). White X = where samples were taken; bars = 5 cm.
const WOODS = [
  { src: "img/solar-storm-vikings/wood-4a59-e3-1.jpg", w: 1213, h: 381 },
  { src: "img/solar-storm-vikings/wood-4a68-e2-2.jpg", w: 786, h: 993 },
  { src: "img/solar-storm-vikings/wood-4a68-j4-6.jpg", w: 1213, h: 798 },
];
const Wood: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  // 9:16: one wide card on top, two below. 16:9: three in a row.
  const boxes = v
    ? [
        { x: 70, y: 430, w: 940 },
        { x: 60, y: 820, w: 440 },
        { x: 530, y: 880, w: 490 },
      ]
    : [
        { x: 60, y: 330, w: 640 },
        { x: 760, y: 220, w: 380 },
        { x: 1200, y: 300, w: 640 },
      ];
  const starts = [F.so1 - X + 4, F.three, F.three + 10];
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #2a2622 0%, #0b0a09 78%)" }}>
      {WOODS.map((p, i) => {
        const b = boxes[i];
        const h = (b.w * p.h) / p.w;
        const k = spring({ frame: f - starts[i], fps, config: { damping: 18 } });
        const drift = 1 + 0.03 * ramp(f, starts[i], F.each);
        return (
          <div key={i} style={{ position: "absolute", left: b.x, top: b.y + (1 - k) * 80, width: b.w, height: h, opacity: k, background: "#fff", borderRadius: 14, overflow: "hidden", boxShadow: "0 24px 70px rgba(0,0,0,0.65)" }}>
            <Img src={staticFile(p.src)} style={{ width: "100%", height: "100%", objectFit: "cover", scale: `${drift}` }} />
          </div>
        );
      })}
      <HighlightTag from={F.metal - 4} x={W / 2} y={H * (v ? 0.8 : 0.88)} text="CUT WITH METAL TOOLS" />
    </AbsoluteFill>
  );
};

// 18-19. One log: find 993, then count the rings out to the bark, year by year.
const LOG_V: LogSpec = { seed: "log-v1", at: [0, 0, 0], scale: 1 };
const Count: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.each) / fps;
  const k = inOut(ramp(f, F.each - X, F.all));
  const count = 28 * ramp(f, F.counted - 2, F.cut + 6);
  const bark = ramp(f, F.cut + 2, F.cut + 10);
  const rot = 0.6;
  const spec: LogSpec = { ...LOG_V, rot, glow: ramp(f, F.jump2 - 8, F.jump2 + 4), count, bark };
  // the camera slides from the 993 ring towards the bark
  const R = ringRadii(LOG_V.seed);
  const r993 = R[RING_993];
  const ang = Math.PI * 0.25;
  const p993 = logPoint(spec, r993, ang);
  const pBark = logPoint(spec, 1.0, ang);
  const focus = mix3(p993, pBark, inOut(ramp(f, F.counted - 2, F.cut + 6)));
  const pos: V3 = [focus[0] + 0.2 - 0.4 * k, 1.35 - 0.2 * k, focus[2] + 1.2];
  const fov = v ? 44 : 30;
  const year = Math.min(1021, 993 + Math.floor(count));
  const tag = toScreen(W, H, pos, focus, fov, focus);
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={pos} look={focus} fov={fov} logs={[spec]} />
      {f >= F.jump2 - 4 ? (
        <div style={{ position: "absolute", left: tag[0], top: tag[1] - H * 0.16, translate: "-50% 0", fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 110 : 84, color: COLOR.ink, background: COLOR.highlight, padding: "6px 26px", boxShadow: "0 18px 50px rgba(0,0,0,0.6)" }}>{year}</div>
      ) : null}
      <HighlightTag from={F.bark - 2} to={F.all - 8} x={W / 2} y={H * (v ? 0.82 : 0.86)} text="BARK EDGE = YEAR CUT" />
    </>
  );
};

// 20. All three: 1021.
const All: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.all) / fps;
  const logs: LogSpec[] = [-1.6, 0, 1.6].map((x, i) => ({ seed: `log-v${i}`, at: [x, 0, 0], scale: 0.75, rot: i + t * 0.04, glow: 1, count: 28, bark: ramp(f, F.all, F.all + 10) }));
  const k = inOut(ramp(f, F.all - X, F.connect));
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={mix3([0, 6.0, 5.0], [0, 6.6, 5.6], k)} look={[0, 0, 0.3]} fov={v ? 52 : 34} logs={logs} />
      <Big from={F.y1021 - 2} text="1021" sub="all three trees" />
    </>
  );
};

// 21. 1021 to 1492: a timeline bar.
const Gap: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const x0 = W * 0.1,
    x1 = W * 0.9;
  const y = H * (v ? 0.55 : 0.58);
  const grow = inOut(ramp(f, F.four - 6, F.columbus + 6));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1d2430 0%, #07090d 75%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={x0} y1={y} x2={x0 + (x1 - x0) * grow} y2={y} stroke={COLOR.highlight} strokeWidth={14} strokeLinecap="round" />
        <circle cx={x0} cy={y} r={22} fill={COLOR.highlight} />
        {grow > 0.98 ? <circle cx={x1} cy={y} r={22} fill="#fff" /> : null}
        <text x={x0} y={y + 100} fill="#fff" fontFamily={CAPTION} fontWeight={900} fontSize={v ? 70 : 52}>
          1021
        </text>
        <text x={x0} y={y + 150} fill="#fff" fillOpacity={0.8} fontFamily={CAPTION} fontWeight={800} fontSize={v ? 36 : 28}>
          VIKINGS IN NEWFOUNDLAND
        </text>
        {grow > 0.98 ? (
          <>
            <text x={x1} y={y + 100} fill="#fff" fontFamily={CAPTION} fontWeight={900} fontSize={v ? 70 : 52} textAnchor="end">
              1492
            </text>
            <text x={x1} y={y + 150} fill="#fff" fillOpacity={0.8} fontFamily={CAPTION} fontWeight={800} fontSize={v ? 36 : 28} textAnchor="end">
              COLUMBUS
            </text>
          </>
        ) : null}
      </svg>
      <HighlightTag from={F.four} x={W / 2} y={y - H * 0.08} text="471 YEARS" />
      <div style={{ position: "absolute", left: 0, right: 0, top: H * (v ? 0.32 : 0.3), textAlign: "center", fontFamily: MARKER, fontSize: v ? 52 : 40, color: COLOR.white, opacity: ramp(f, F.earliest, F.earliest + 10) }}>the earliest exact year we know</div>
    </AbsoluteFill>
  );
};

// 22. The question, over the site from orbit.
const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.ask) / fps;
  const k = spring({ frame: f - F.ask, fps, config: { damping: 12, mass: 0.8 } });
  const orbit = ramp(f, F.ask - X, F.end);
  const look = surf(-50, 56, 0);
  const pos = surf(-40 - 20 * orbit, 58, 240 - 30 * orbit);
  return (
    <>
      <Globe W={W} H={H} t={t} pos={pos} look={look} fov={v ? 50 : 34} sun={surf(-40, 45, 1)} route={{ from: GREENLAND, to: LAM, draw: 1 }} markers={[{ lon: LAM[0], lat: LAM[1] }]} />
      {f >= F.ask ? (
        <div
          style={{
            position: "absolute",
            left: v ? W * 0.08 : W * 0.25,
            right: v ? W * 0.08 : W * 0.25,
            top: H * 0.68,
            padding: v ? "30px 36px" : "22px 28px",
            background: COLOR.highlight,
            color: COLOR.ink,
            borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
            fontFamily: CAPTION,
            fontWeight: 900,
            fontSize: v ? 62 : 46,
            lineHeight: 1.1,
            textAlign: "center",
            scale: `${0.85 + 0.15 * Math.min(1, k)}`,
            opacity: Math.min(1, k * 1.5),
            boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
          }}
        >
          What else will we learn about our past?
        </div>
      ) : null}
    </>
  );
};


// The three stories side by side: the 1859 storm (SDO flare footage as stand-in), a tree ring, the
// Viking site from orbit. Used for "So how are all three connected?" (with a "?" between them) and
// again for the payoff "So that's how they connect" (arrows and one tag per card).
const TRIO_LABELS = ["1859 STORM", "993 TREE RING", "THE VIKINGS"];
const Trio: React.FC<{ a: number; focus?: number; arrows?: number; tags?: { from: number; text: string }[] }> = ({ a, focus, arrows, tags }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const cw = Math.round(v ? W * 0.74 : W * 0.27);
  const ch = Math.round(v ? H * 0.205 : H * 0.42);
  const gap = v ? H * 0.05 : W * 0.06;
  const boxes = [0, 1, 2].map((i) => (v ? { x: (W - cw) / 2, y: H * 0.235 + i * (ch + gap) } : { x: (W - 3 * cw - 2 * gap) / 2 + i * (cw + gap), y: H * 0.33 }));
  const t = (f - a) / fps;
  const fk = focus === undefined ? 0 : inOut(ramp(f, focus - 4, focus + 10));
  const card = (i: number, child: React.ReactNode) => {
    const k = spring({ frame: f - (a + 4 + i * 7), fps, config: { damping: 16 } });
    const dim = i === 0 ? 1 : 1 - 0.65 * fk;
    const grow = i === 0 ? 1 + 0.06 * fk : 1;
    const b = boxes[i];
    const tag = tags?.[i];
    return (
      <div key={i} style={{ position: "absolute", left: b.x, top: b.y + (1 - k) * 60, width: cw, height: ch, opacity: Math.min(1, k * 1.3) * dim, scale: `${grow}`, borderRadius: 22, overflow: "hidden", background: "#000", boxShadow: "0 24px 70px rgba(0,0,0,0.65)", outline: i === 0 && fk > 0.5 ? `6px solid ${COLOR.highlight}` : "none" }}>
        {child}
        <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, padding: v ? "10px 0" : "8px 0", background: "rgba(0,0,0,0.62)", textAlign: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 44 : 30, color: COLOR.white, letterSpacing: "0.02em" }}>{TRIO_LABELS[i]}</div>
        {tag && f >= tag.from ? (
          <div style={{ position: "absolute", left: 0, right: 0, top: v ? 18 : 14, display: "flex", justifyContent: "center" }}>
            <div style={{ background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 46 : 32, padding: "4px 18px", opacity: ramp(f, tag.from, tag.from + 6), boxShadow: "0 10px 30px rgba(0,0,0,0.5)" }}>{tag.text}</div>
          </div>
        ) : null}
      </div>
    );
  };
  // links between the cards: dashed while asking, solid arrows once they connect
  const links = [0, 1].map((i) => {
    const p0 = v ? [W / 2, boxes[i].y + ch] : [boxes[i].x + cw, boxes[i].y + ch / 2];
    const p1 = v ? [W / 2, boxes[i + 1].y] : [boxes[i + 1].x, boxes[i + 1].y + ch / 2];
    return { p0, p1 };
  });
  const q = ramp(f, a + 18, a + 30);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1d2430 0%, #07090d 75%)" }}>
      {card(0, <Sequence from={a} layout="none"><OffthreadVideo muted src={staticFile("video/solar-storm-vikings/sdo-flare-2014-a.mp4")} trimBefore={30} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: "27% 50%", scale: "1.25" }} /></Sequence>)}
      {card(1, <WoodScene W={cw} H={ch} t={t} pos={[0.2, 2.6, 2.2]} look={[0, 0, 0.1]} fov={v ? 40 : 46} logs={[{ ...LOG_A, rot: 0.3 + t * 0.05, glow: 1 }]} />)}
      {card(2, <Img src={staticFile(SITE)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${SITE_AT[0] * 100}% ${SITE_AT[1] * 100}%`, scale: "1.6", transformOrigin: `${SITE_AT[0] * 100}% ${SITE_AT[1] * 100}%` }} />)}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {links.map(({ p0, p1 }, i) => {
          const d = arrows === undefined ? 0 : inOut(ramp(f, arrows + i * 10, arrows + i * 10 + 12));
          const mx = (p0[0] + p1[0]) / 2,
            my = (p0[1] + p1[1]) / 2;
          return (
            <g key={i}>
              {arrows === undefined ? (
                <text x={mx} y={my + (v ? 26 : 24)} fill={COLOR.highlight} fontFamily={CAPTION} fontWeight={900} fontSize={v ? 76 : 64} textAnchor="middle" opacity={q * (1 - fk)}>?</text>
              ) : (
                <line x1={p0[0]} y1={p0[1] + (v ? 6 : 0)} x2={p0[0] + (p1[0] - p0[0]) * d} y2={p0[1] + (p1[1] - p0[1]) * d - (v ? 6 : 0)} stroke={COLOR.highlight} strokeWidth={10} strokeLinecap="round" />
              )}
            </g>
          );
        })}
      </svg>
    </AbsoluteFill>
  );
};
const Connected: React.FC = () => <Trio a={F.connQ - X} />;
const Connect: React.FC = () => <Trio a={F.connect - X} arrows={F.noMark} tags={[{ from: F.noMark - 2, text: "NO CLEAR MARK" }, { from: F.markDid - 2, text: "THE MARK" }, { from: F.dated - 2, text: "DATED 1021" }]} />;

// The first link: the 993 ring as a date stamp in old wood.
const Stamp: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.link1) / fps;
  const k = inOut(ramp(f, F.link1 - X, F.now));
  return (
    <>
      <WoodScene W={W} H={H} t={t} pos={mix3([0.3, 3.0, 2.8], [0.1, 2.3, 1.9], k)} look={[0, 0, 0.15]} fov={v ? 48 : 34} logs={[{ ...LOG_B, rot: 1.4 + t * 0.05, glow: ramp(f, F.link1 + 4, F.stamp1) }]} />
      <HighlightTag from={F.stamp1 - 2} x={W / 2} y={H * (v ? 0.8 : 0.85)} text="THE 993 DATE STAMP" />
    </>
  );
};


// v5: a year chip, top left, so the viewer always knows which year the story is in.
const YEARS: [number, number, string][] = [
  [0, F.but - X, "1859"],
  [F.but - X, F.and - X, "993"],
  [F.less - X, F.takes - X, "1859"],
  [F.y2013 - X, F.now - X, "993"],
  [F.y1021 - 2, F.ask - X, "1021"],
];
const YearChip: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const seg = YEARS.find(([a, b]) => f >= a && f < b);
  if (!seg) return null;
  const [a, b, txt] = seg;
  const k = spring({ frame: f - a, fps, config: { damping: 11, mass: 0.6 } });
  const o = 1 - ramp(f, b - 6, b);
  return (
    <div style={{ position: "absolute", left: v ? W * 0.06 : W * 0.04, top: v ? H * 0.05 : H * 0.06, background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 96 : 72, lineHeight: 1, padding: v ? "10px 26px" : "8px 20px", letterSpacing: "-0.02em", boxShadow: "0 16px 44px rgba(0,0,0,0.55)", opacity: Math.min(1, k * 1.5) * o, scale: `${0.6 + 0.4 * Math.min(1.1, k)}`, transformOrigin: "0% 0%" }}>{txt}</div>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.telegraph - X}><Flare /></Shot>
    <Shot a={F.telegraph - X} b={F.but - X}><TelegraphDesk a={F.telegraph - X} /></Shot>
    <Shot a={F.but - X} b={F.and - X}><TreesHook /></Shot>
    <Shot a={F.and - X} b={F.connQ - X}><VikingTease /></Shot>
    <Shot a={F.connQ - X} b={F.less - X}><Connected /></Shot>
    <Shot a={F.less - X} b={F.yet - X}><Arrival /></Shot>
    <Shot a={F.yet - X} b={F.takes - X}><Cedar /></Shot>
    <Shot a={F.takes - X} b={F.lock - X}><Burst /></Shot>
    <Shot a={F.lock - X} b={F.y2013 - X}><Lock /></Shot>
    <Shot a={F.y2013 - X} b={F.trees2 - X}><Jump /></Shot>
    <Shot a={F.trees2 - X} b={F.link1 - X}><Hemis /></Shot>
    <Shot a={F.link1 - X} b={F.now - X}><Stamp /></Shot>
    <Shot a={F.now - X} b={F.decades - X}><Voyage /></Shot>
    <Shot a={F.decades - X} b={F.so1 - X}><Site /></Shot>
    <Shot a={F.so1 - X} b={F.counted - X}><Wood /></Shot>
    <Shot a={F.counted - X} b={F.all - X}><Count /></Shot>
    <Shot a={F.all - X} b={F.thats - X}><All /></Shot>
    <Shot a={F.thats - X} b={F.ask - X}><Gap /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Ask /></Shot>

    <YearChip />
    <FollowCard from={FOLLOW} />
    {HEADLINES ? (<>
    <HeadlineBox line1="1859: a storm" line2="from the Sun" from={0} to={F.but - X} />
    <HeadlineBox line1="993: an even" line2="bigger blast" from={F.but - X} to={F.and - X} />
    <HeadlineBox line1="An exact year" line2="Vikings were here" from={F.and - X} to={F.connQ - X} />
    <HeadlineBox line1="How are these" line2="connected?" from={F.connQ - X} to={F.startStorm - X} />
    <HeadlineBox line1="First:" line2="the storm" from={F.startStorm - X} to={F.september - X} />
    <HeadlineBox line1="1 Sept 1859" line2="a flash on the Sun" from={F.september - X} to={F.less - X} />
    <HeadlineBox line1="The storm" line2="hits Earth" from={F.less - X} to={F.auroras - X} />
    <HeadlineBox line1="Auroras" line2="far to the south" from={F.auroras - X} to={F.yet - X} />
    <HeadlineBox line1="In tree rings:" line2="no clear trace" from={F.yet - X} to={F.takes - X} />
    <HeadlineBox line1="What trees" line2="do record" from={F.takes - X} to={F.y2013 - X} />
    <HeadlineBox line1="2013: a jump" line2="around 993" from={F.y2013 - X} to={F.trees2 - X} />
    <HeadlineBox line1="Around the" line2="whole world" from={F.trees2 - X} to={F.most - X} />
    <HeadlineBox line1="Most likely" line2="from the Sun" from={F.most - X} to={F.link1 - X} />
    <HeadlineBox line1="Link 1:" line2="a date stamp" from={F.link1 - X} to={F.now - X} />
    <HeadlineBox line1="Norse sailors" line2="from Greenland" from={F.now - X} to={F.decades - X} />
    <HeadlineBox line1="But when," line2="exactly?" from={F.decades - X} to={F.so1 - X} />
    <HeadlineBox line1="Three pieces" line2="of Viking wood" from={F.so1 - X} to={F.each - X} />
    <HeadlineBox line1="Find 993," line2="count to the bark" from={F.each - X} to={F.all - X} />
    <HeadlineBox line1="All three" line2="cut in 1021" from={F.all - X} to={F.connect - X} />
    <HeadlineBox line1="How they" line2="connect" from={F.connect - X} to={F.thats - X} />
    <HeadlineBox line1="Before" line2="Columbus" from={F.thats - X} to={F.ask - X} />
    </>) : null}
  </AbsoluteFill>
);

export const solarStormVikings: Short = {
  slug: "solar-storm-vikings",
  title: "The solar storm that dated the Vikings",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "space",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.2 },
    { at: F.telegraph, name: "rumble", volume: 0.22 },
    { at: F.bigger, name: "thud", volume: 0.22 },
    { at: F.exact, name: "pop", volume: 0.18 },
    { at: F.less, name: "whoosh", volume: 0.22 },
    { at: F.trace, name: "thud", volume: 0.18 },
    { at: F.burst, name: "rumble", volume: 0.26 },
    { at: F.y993, name: "pop", volume: 0.2 },
    { at: F.greenland, name: "whoosh", volume: 0.18 },
    { at: F.connQ, name: "pop", volume: 0.16 },
    { at: F.stamp1, name: "pop", volume: 0.18 },
    { at: F.y1021, name: "thud", volume: 0.26 },
    { at: F.ask, name: "pop", volume: 0.2 },
  ],
};

// Shots kept for later cuts of this short but not in the current edit; referenced so `tsc` (noUnusedLocals) passes.
void [Carrington, SparksShot, Aurora, FromSun, Spread, Connect];
