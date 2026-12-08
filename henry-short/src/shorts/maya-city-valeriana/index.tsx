import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import { Earth } from "../../geo/earth";
import { CountScene, Jungle, type V3 } from "./three";
import alignment from "../../generated/maya-city-valeriana.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";

// Valeriana, the Maya city found in a forest-monitoring lidar survey (Auld-Thomas et al. 2024,
// Antiquity, CC BY 4.0). The idea (B3): the short is built out of the evidence itself. The paper's own
// lidar figures are the real images; we move a camera over them and point only at what the authors
// labelled (A6). Around them (revision 3, owner's choice of real drone footage over low-poly 3D): real
// aerial clips of forest and ruins (public domain / CC BY, each labelled on screen with where it was
// filmed, because none of it is Valeriana) for the opening, the forest line, the river and the close;
// the 3D diorama (three.tsx) only for the survey aircraft and its laser; a globe; peak densities as
// bars; and the survey's 6,764 structures as 3D blocks.
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- maya-city-valeriana`), script and
// SOURCES in script/maya-city-valeriana.txt, fact-checked in factcheck/maya-city-valeriana.json.
// No burned-in captions (E5). Every beat hangs off a spoken word.
const edit = makeEdit({ alignment, outro: 96 });
const at = edit.at;

const F = {
  city: at("city"),
  as: at("as"),
  he: at("he"),
  sixteen: at("sixteen"),
  so: at("so"),
  mexico: at("mexico"),
  forest: at("forest", 1),
  walk: at("walk"),
  ruins: at("ruins"),
  see: at("seeing"),
  but: at("but"),
  y2013: at("2013"),
  laser: at("laser"),
  wasnt: at("wasn't"),
  mapping: at("mapping"),
  some: at("some"),
  ground: at("ground"),
  shape: at("shape"),
  online: at("freely"),
  years: at("years"),
  luke: at("luke"),
  processed: at("processed"),
  thousands: at("thousands"),
  one: at("one", 1),
  scientists: at("scientists"),
  plazas: at("plazas", 1),
  pyramids: at("pyramids", 1),
  ballcourt: at("ballcourt", 1),
  reservoir: at("reservoir"),
  dense: at("dense"),
  houses: at("houses"),
  six: at("six"),
  calakmul: at("calakmul"),
  named: at("named"),
  lagoon: at("lagoon"),
  count: at("count"),
  total: at("sixtyfour"),
  number: at("valeriana's"),
  wilderness: at("wilderness"),
  highway: at("highway"),
  farming: at("farming"),
  ask: at("so", 2),
  voEnd: edit.voEnd,
  end: edit.duration,
};

const X = 8; // shot transition, frames
// No credit lines on screen (owner, 2026-12-08): the lidar (CC BY 4.0) and map credits go in every
// caption and description instead.

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const useSpring = (a: number, damping = 13, mass = 0.8) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f < a ? 0 : spring({ frame: f - a, fps, config: { damping, mass } });
};
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.05 - 0.05 * i) * (1 + 0.06 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

// Soft light falling across the frame: a slow-moving warm glow and a vignette, for depth.
const Light: React.FC<{ a: number; b: number; warm?: number }> = ({ a, b, warm = 0.18 }) => {
  const f = useCurrentFrame();
  const t = ramp(f, a, b);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 60% 45% at ${lerp(20, 70, t)}% ${lerp(18, 30, t)}%, rgba(255,214,150,${warm}), transparent 70%)`,
          mixBlendMode: "screen",
        }}
      />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

// One of the paper's figures, filling the frame, with a camera that moves between framings. A framing
// is the image point (nx, ny, 0..1) to put at the frame centre and the image width in output px.
// The image keeps its aspect ratio; resampled up 2x from the PDF (see SOURCES.json).
type Frame = { nx: number; ny: number; w: number };
const FIGS = {
  fig3: { src: "img/maya-city-valeriana/fig3-block2.jpg", ar: 1583 / 1157 },
  fig4: { src: "img/maya-city-valeriana/fig4-site-core.jpg", ar: 1583 / 1154 },
  fig10: { src: "img/maya-city-valeriana/fig10-sites.jpg", ar: 1583 / 1885 },
} as const;
type Fig = keyof typeof FIGS;

const camAt = (keys: { f: number; c: Frame }[], f: number): Frame => {
  if (f <= keys[0].f) return keys[0].c;
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i].f) {
      const t = inOut((f - keys[i - 1].f) / Math.max(1, keys[i].f - keys[i - 1].f));
      const p = keys[i - 1].c;
      const q = keys[i].c;
      // zoom in log space so pushes feel even
      return { nx: lerp(p.nx, q.nx, t), ny: lerp(p.ny, q.ny, t), w: Math.exp(lerp(Math.log(p.w), Math.log(q.w), t)) };
    }
  }
  return keys[keys.length - 1].c;
};

// Where an image point lands on screen for a framing.
const place = (fig: Fig, c: Frame, W: number, H: number) => {
  const w = c.w;
  const h = w / FIGS[fig].ar;
  const left = W / 2 - c.nx * w;
  const top = H / 2 - c.ny * h;
  return { left, top, w, h, pt: (nx: number, ny: number) => [left + nx * w, top + ny * h] as const };
};

const FigImg: React.FC<{ fig: Fig; c: Frame; dim?: number; blur?: number }> = ({ fig, c, dim = 0, blur = 0 }) => {
  const { W, H } = useP();
  const p = place(fig, c, W, H);
  return (
    <AbsoluteFill style={{ background: "#0d1310", overflow: "hidden" }}>
      <Img
        src={staticFile(FIGS[fig].src)}
        style={{ position: "absolute", left: p.left, top: p.top, width: p.w, height: p.h, filter: `brightness(${1 - dim}) blur(${blur}px)` }}
      />
    </AbsoluteFill>
  );
};

// A real aerial clip filling the frame, with a slow push. The clips are 16:9; in the vertical frame
// `fx` picks which part of the width to keep (0 left .. 1 right) and can drift.
const Clip: React.FC<{ name: string; a: number; b: number; frames: number; fx?: [number, number]; zoom?: [number, number]; bright?: number }> = ({ name, a, b, frames, fx = [0.5, 0.5], zoom = [1, 1.08], bright = 1 }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const t = ramp(f, a, b);
  const z = lerp(zoom[0], zoom[1], t);
  const s = Math.max(W / 1920, H / 1080) * z;
  const vw = 1920 * s;
  const vh = 1080 * s;
  const left = Math.min(0, Math.max(W - vw, W / 2 - lerp(fx[0], fx[1], t) * vw));
  return (
    <AbsoluteFill style={{ background: "#0d1310", overflow: "hidden" }}>
      <Sequence from={a} durationInFrames={frames} layout="none">
        <OffthreadVideo muted src={staticFile(`video/maya-city-valeriana/${name}.mp4`)} style={{ position: "absolute", left, top: (H - vh) / 2, width: vw, height: vh, filter: `brightness(${bright}) saturate(1.08)` }} />
      </Sequence>
    </AbsoluteFill>
  );
};

// Where a clip was filmed, in plain large type: none of the footage is Valeriana itself, so say so.
const Place: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const o = ramp(f, from, from + 8) * (1 - ramp(f, to - 6, to));
  return (
    <div style={{ position: "absolute", left: v ? 60 : W * 0.06, top: v ? H * 0.71 : H * 0.84, opacity: o, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 40 : 30, letterSpacing: "0.02em", color: COLOR.white, textShadow: `0 2px 12px ${COLOR.labelShadow}, 0 0 4px ${COLOR.labelShadow}` }}>
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- a drawn search page (behind the quote) and its pager

// The page pager from a search page, drawn for the short (no logo): it stops on 16.
const Pager: React.FC<{ page: number; pop: number }> = ({ page, pop }) => {
  const { v } = useP();
  const sz = v ? 58 : 40;
  const shown = [page - 3, page - 2, page - 1, page, page + 1].filter((n) => n >= 1);
  return (
    <div style={{ display: "flex", gap: v ? 18 : 12, alignItems: "center", fontFamily: CAPTION, fontWeight: 900 }}>
      <span style={{ color: "#8a93a6", fontSize: sz * 0.6, marginRight: 6 }}>PAGE</span>
      {shown.map((n) => {
        const cur = n === page;
        return (
          <div
            key={n}
            style={{
              minWidth: sz * 1.25,
              height: sz * 1.25,
              borderRadius: sz,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: cur ? sz : sz * 0.72,
              color: cur ? COLOR.ink : "#cfd6e4",
              background: cur ? COLOR.highlight : "rgba(255,255,255,0.06)",
              scale: cur ? `${1 + 0.18 * pop}` : "1",
              boxShadow: cur ? "0 10px 30px rgba(249,210,60,0.35)" : "none",
            }}
          >
            {n}
          </div>
        );
      })}
      <span style={{ color: "#cfd6e4", fontSize: sz * 0.7 }}>›</span>
    </div>
  );
};

// ---------------------------------------------------------------- 1. hook: a city under the forest

// Real forest at dawn (Guatemala, labelled). On "this city" a scan line crosses the frame and leaves
// the authors' real lidar of the city's core (PAPER Figure 4) behind it; the camera moves over it.
const WIPE = [36, 68] as const;
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = camAt(
    [
      { f: 40, c: { nx: 0.5, ny: 0.42, w: v ? 3000 : 2100 } },
      { f: 150, c: { nx: 0.56, ny: 0.33, w: v ? 3800 : 2800 } },
      { f: F.as + X, c: { nx: 0.5, ny: 0.37, w: v ? 3300 : 2400 } },
    ],
    f,
  );
  const wipe = ease(ramp(f, WIPE[0], WIPE[1]));
  const edge = W * wipe;
  return (
    <>
      <FigImg fig="fig4" c={c} />
      <Light a={0} b={F.as} warm={0.12} />
      {wipe < 1 ? (
        <AbsoluteFill style={{ clipPath: `inset(0 0 0 ${edge}px)` }}>
          <Clip name="dawn-forest" a={0} b={WIPE[1]} frames={72} fx={[0.8, 0.8]} zoom={[1, 1.05]} />
        </AbsoluteFill>
      ) : null}
      {wipe > 0 && wipe < 1 ? (
        <div style={{ position: "absolute", left: edge - 70, top: 0, width: 76, height: H, background: `linear-gradient(90deg, rgba(249,210,60,0), rgba(249,210,60,0.85) 85%, #fff)`, boxShadow: "0 0 60px rgba(249,210,60,0.6)" }} />
      ) : null}
      <Place from={0} to={WIPE[0] + 6} text="FOREST FOOTAGE: GUATEMALA" />
      <HighlightTag from={WIPE[1] + 2} to={F.as - 8} x={W * 0.5} y={H * (v ? 0.66 : 0.8)} text="THE REAL LASER SCAN" />
    </>
  );
};

// He had never been there: a drone glides up a forest river (Belize, labelled). On "sixteen" a page-16
// pager pops in.
const River: React.FC = () => {
  const f = useCurrentFrame();
  const { H, v } = useP();
  const pop = useSpring(F.sixteen - 4, 12);
  const page = Math.max(1, Math.min(16, 1 + Math.floor(15 * ramp(f, F.he, F.sixteen))));
  return (
    <>
      <Clip name="river-forest" a={F.as} b={F.so} frames={282} zoom={[1, 1.1]} bright={1.12} />
      <Light a={F.as} b={F.so} warm={0.1} />
      <Place from={F.as + 6} to={F.he - 4} text="DRONE FOOTAGE: BELIZE" />
      {f >= F.he - 6 ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: v ? H * 0.52 : H * 0.62, display: "flex", justifyContent: "center", opacity: Math.min(1, pop * 1.5), scale: `${0.85 + 0.15 * Math.min(1, pop)}` }}>
          <div style={{ background: "rgba(14,18,28,0.88)", borderRadius: 999, padding: v ? "20px 34px" : "14px 26px", boxShadow: "0 20px 60px rgba(0,0,0,0.45)" }}>
            <Pager page={page} pop={page === 16 ? Math.max(0, 1 - (f - F.sixteen) / 10) : 0} />
          </div>
        </div>
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- 2. where: a globe turning to Mexico

const Globe: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, F.so - X, F.forest - 6));
  const lon = lerp(-30, -90, t);
  const lat = lerp(8, 19, t);
  const r = (v ? W * 0.62 : H * 0.42) * lerp(0.9, 1.55, t);
  const cx = W / 2;
  const cy = v ? H * 0.56 : H * 0.55;
  const hi = ramp(f, F.mexico - 4, F.mexico + 8);
  // Campeche, Valeriana's state, about 18.9 N, 89.4 W (PAPER Figure 1)
  const lo = -89.4;
  const la = 18.9;
  const rad = Math.PI / 180;
  const cosc = Math.sin(la * rad) * Math.sin(lat * rad) + Math.cos(la * rad) * Math.cos(lat * rad) * Math.cos((lo - lon) * rad);
  const px = cx + r * Math.cos(la * rad) * Math.sin((lo - lon) * rad);
  const py = cy - r * (Math.cos(lat * rad) * Math.sin(la * rad) - Math.sin(lat * rad) * Math.cos(la * rad) * Math.cos((lo - lon) * rad));
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 70% 20%, rgba(70,95,160,0.25), transparent 70%), ${COLOR.night}` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Earth id="vgl" cx={cx} cy={cy} r={r} lon={lon} lat={lat} hi="Mexico" hiO={hi} />
      </svg>
      {cosc > 0 ? <Leader from={F.mexico + 4} x1={px} y1={py} x2={px + (v ? W * 0.22 : W * 0.12)} y2={py + (v ? H * 0.12 : H * 0.14)} label="Campeche" sub="Mexico" /> : null}
    </>
  );
};

// ---------------------------------------------------------------- 3. walking past ruins

// Real ruins in real forest: a temple top showing through the canopy, then a cleared plaza. It is a
// known, excavated site in Guatemala, not Valeriana, and the tag says so.
const Ruins: React.FC = () => {
  const { W, H, v } = useP();
  const a = F.forest - X;
  return (
    <>
      <Clip name="ruins-aerial" a={a} b={F.but} frames={210} fx={[0.66, 0.56]} zoom={[1, 1.08]} bright={1.06} />
      <Light a={a} b={F.but} warm={0.1} />
      <HighlightTag from={F.forest + 8} to={F.but - X - 4} x={W * 0.5} y={H * (v ? 0.68 : 0.82)} text="KNOWN RUINS, GUATEMALA" />
    </>
  );
};

// ---------------------------------------------------------------- 4. the survey: aircraft, pulses

// The aircraft crosses the forest; its pulses fan down, red where they hit leaves, yellow where they
// reach the ground. The hits stay behind it as a point cloud.
const Flight: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.but - X;
  const b = F.some - X;
  const planeX = lerp(-250, 160, ramp(f, a, b));
  const beams = ramp(f, F.laser - 4, F.laser + 6);
  const wide = ease(ramp(f, F.mapping - 10, F.mapping + 20));
  const pos: V3 = [planeX - lerp(70, 120, wide), lerp(150, 230, wide), lerp(190, 260, wide)];
  const look: V3 = [planeX + 25, lerp(70, 30, wide), -10];
  return (
    <>
      <Jungle W={W} H={H} pos={pos} look={look} fov={v ? 52 : 40} haze={0.6} drift={f / 30} survey={{ planeX, frame: f, beams, cloud: beams }} />
      <Light a={a} b={b} warm={0.14} />
    </>
  );
};

// Closer, from the side: pulses slipping through gaps to the ground, then the trees peel away
// (the "shape of the land" in the data) in a relief-map look.
const Through: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.some - X;
  const b = F.processed - X;
  const planeX = lerp(150, 300, ramp(f, a, F.shape + 20));
  const beams = 1 - ramp(f, F.shape + 10, F.shape + 24);
  const sweep = lerp(110, 330, ease(ramp(f, F.shape - 2, F.online + 10)));
  const k = ramp(f, a, b);
  const pos: V3 = [lerp(140, 160, k), lerp(95, 125, k), lerp(130, 160, k)];
  const look: V3 = [220, 25, -10];
  const plate = ramp(f, F.luke - 2, F.luke + 8);
  return (
    <>
      <Jungle W={W} H={H} pos={pos} look={look} fov={v ? 56 : 42} bare={{ sweep }} survey={beams > 0 ? { planeX, frame: f, beams, cloud: beams } : undefined} />
      <Light a={a} b={b} warm={0.12} />
      <HighlightTag from={F.online} to={F.years - 4} x={W * 0.5} y={H * (v ? 0.6 : 0.72)} text="FREE ONLINE" />
      <div style={{ position: "absolute", left: v ? 60 : W * 0.12, top: v ? H * 0.52 : H * 0.6, opacity: plate, translate: `0px ${(1 - plate) * 16}px` }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 62 : 44, color: COLOR.white, textTransform: "uppercase", textShadow: `0 3px 14px ${COLOR.labelShadow}` }}>Luke Auld-Thomas</div>
        <div style={{ display: "inline-block", marginTop: 10, padding: "6px 16px", background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 36 : 26 }}>PhD student, Tulane University (2024)</div>
      </div>
    </>
  );
};

// ---------------------------------------------------------------- 6. under the trees: the city appears

// PAPER Figure 3 (Block 2). The block's lidar sits inside a satellite view of the forest. A canopy
// layer lies over the block and peels away from left to right on "processed", showing the buildings
// the authors outlined.
const Reveal: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = camAt(
    [
      { f: F.processed - X, c: { nx: 0.55, ny: 0.5, w: v ? 2300 : 2000 } },
      { f: F.one, c: { nx: 0.6, ny: 0.45, w: v ? 3100 : 2600 } },
    ],
    f,
  );
  const p = place("fig3", c, W, H);
  const wipe = ease(ramp(f, F.processed + 6, F.thousands + 4));
  const [bx0, by0] = p.pt(0.205, 0.045);
  const [bx1, by1] = p.pt(0.92, 0.955);
  const edge = bx0 + (bx1 - bx0) * wipe;
  return (
    <>
      <FigImg fig="fig3" c={c} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <filter id="canopy3">
            <feTurbulence type="fractalNoise" baseFrequency="0.02 0.024" numOctaves={4} seed={3} />
            <feColorMatrix values="0.16 0 0 0 -0.03  0.34 0 0 0 0.02  0.14 0 0 0 -0.01  0 0 0 0 1" />
          </filter>
          <clipPath id="unwiped">
            <rect x={edge} y={by0} width={Math.max(0, bx1 - edge)} height={by1 - by0} />
          </clipPath>
          <linearGradient id="scan" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor={COLOR.highlight} stopOpacity="0" />
            <stop offset="1" stopColor={COLOR.highlight} stopOpacity="0.8" />
          </linearGradient>
        </defs>
        <g clipPath="url(#unwiped)">
          <rect x={bx0} y={by0} width={bx1 - bx0} height={by1 - by0} filter="url(#canopy3)" />
        </g>
        {wipe > 0 && wipe < 1 ? <rect x={edge - 60} y={by0} width={60} height={by1 - by0} fill="url(#scan)" /> : null}
      </svg>
      <Light a={F.processed - X} b={F.one} warm={0.1} />
    </>
  );
};

// ---------------------------------------------------------------- 7. the map: one block lands on a city

// PAPER Figure 10. From the whole survey map to the star the authors put on Valeriana.
const VAL10 = { nx: 0.666, ny: 0.578 };
const MapShot: React.FC<{ a: number; b: number; named?: boolean }> = ({ a, b, named }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = camAt(
    named
      ? [
          { f: a, c: { nx: VAL10.nx, ny: VAL10.ny, w: v ? 2600 : 2400 } },
          { f: b, c: { nx: VAL10.nx, ny: VAL10.ny, w: v ? 3400 : 3000 } },
        ]
      : [
          { f: a, c: { nx: 0.5, ny: 0.55, w: v ? 1700 : 1000 } },
          { f: a + 30, c: { nx: 0.55, ny: 0.58, w: v ? 1900 : 1150 } },
          { f: b, c: { nx: VAL10.nx, ny: VAL10.ny, w: v ? 2600 : 2400 } },
        ],
    f,
  );
  const p = place("fig10", c, W, H);
  const [sx, sy] = p.pt(VAL10.nx, VAL10.ny);
  const ring = ramp(f, a + 20, a + 40);
  return (
    <>
      <FigImg fig="fig10" c={c} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={sx} cy={sy} r={30 + 50 * ((f % 40) / 40)} fill="none" stroke={COLOR.highlight} strokeWidth={5} opacity={ring * (1 - (f % 40) / 40)} />
      </svg>
      {named ? (
        <HighlightTag from={F.named + 4} x={sx} y={sy - (v ? 190 : 150)} text="VALERIANA" />
      ) : (
        <Leader from={F.scientists - 6} x1={sx} y1={sy} x2={sx - (v ? 280 : 300)} y2={sy + (v ? 260 : 200)} label="Block 2" sub="a city unknown to scientists" />
      )}
      <Light a={a} b={b} warm={0.08} />
    </>
  );
};

// ---------------------------------------------------------------- 8. the real lidar: the city's features

// PAPER Figure 4, the authors' own lidar of the site core. The camera goes to each feature as the
// narrator names it; the figure already carries the authors' labels, so a ring points at each one.
const P4 = {
  core: { nx: 0.5, ny: 0.22 },
  ballcourt: { nx: 0.562, ny: 0.325 },
  dam: { nx: 0.407, ny: 0.311 },
  houses: { nx: 0.578, ny: 0.555 },
};
const SiteCore: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const big = v ? 3600 : 3000;
  const c = camAt(
    [
      { f: F.plazas - X, c: { nx: 0.5, ny: 0.32, w: v ? 3000 : 2200 } },
      { f: F.ballcourt - 4, c: { nx: P4.core.nx, ny: 0.27, w: big } },
      { f: F.reservoir - 4, c: { nx: 0.5, ny: 0.32, w: big } },
      { f: F.houses - 2, c: { nx: 0.47, ny: 0.36, w: big * 0.92 } },
      { f: F.six, c: { nx: 0.52, ny: 0.48, w: v ? 2800 : 2100 } },
    ],
    f,
  );
  const p = place("fig4", c, W, H);
  const pt = (k: keyof typeof P4) => p.pt(P4[k].nx, P4[k].ny);
  const ty = H * (v ? 0.62 : 0.74);
  return (
    <>
      <FigImg fig="fig4" c={c} />
      <Light a={F.plazas - X} b={F.six} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {([
          [pt("core"), F.plazas, F.ballcourt],
          [pt("ballcourt"), F.ballcourt, F.reservoir],
          [pt("dam"), F.reservoir, F.houses],
          [pt("houses"), F.houses, F.six],
        ] as const).map(([[x, y], a, b], i) => {
          const o = ramp(f, a, a + 8) * (1 - ramp(f, b - 4, b + 4));
          const t = ((f - a) % 36) / 36;
          return (
            <g key={i} opacity={o}>
              <circle cx={x} cy={y} r={(v ? 70 : 55) + 10 * Math.sin(f / 6)} fill="none" stroke={COLOR.highlight} strokeWidth={6} />
              <circle cx={x} cy={y} r={(v ? 70 : 55) + 70 * t} fill="none" stroke={COLOR.highlight} strokeWidth={4} opacity={1 - t} />
            </g>
          );
        })}
      </svg>
      <HighlightTag from={F.plazas} to={F.ballcourt - 2} x={W * 0.5} y={ty} text="SITE CORE" />
      <HighlightTag from={F.ballcourt} to={F.reservoir - 2} x={W * 0.5} y={ty} text="BALLCOURT" />
      <HighlightTag from={F.reservoir} to={F.houses - 2} x={W * 0.5} y={ty} text="DAM: A RESERVOIR" />
      <HighlightTag from={F.houses} x={W * 0.5} y={ty} text="HOUSES" />
    </>
  );
};

// ---------------------------------------------------------------- 9. peak density, six areas (PAPER Fig. 7)

const DENSITY = [
  { name: "Calakmul", v: 770 },
  { name: "Valeriana's block", v: 426, us: true },
  { name: "Becan", v: 264 },
  { name: "Block 1", v: 195 },
  { name: "Oxpemul", v: 149 },
  { name: "Block 3", v: 84 },
];
const Density: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const top = v ? H * 0.27 : H * 0.26;
  const rowH = v ? 118 : 104;
  const left = v ? 70 : W * 0.2;
  const maxW = v ? W - 180 : W * 0.55;
  const sz = v ? 40 : 30;
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 80% 20%, rgba(70,95,160,0.25), transparent 70%), ${COLOR.night}` }} />
      <div style={{ position: "absolute", left, top: top - (v ? 80 : 60), fontFamily: CAPTION, fontWeight: 800, fontSize: v ? 34 : 26, color: "#c9d0dc" }}>Peak density, structures per km²</div>
      {DENSITY.map((d, i) => {
        const k = ease(ramp(f, F.six + i * 4, F.six + 26 + i * 4));
        const glow = d.us ? ramp(f, F.calakmul - 6, F.calakmul + 6) : 0;
        return (
          <div key={d.name} style={{ position: "absolute", left, top: top + i * rowH, width: maxW }}>
            <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: sz, color: d.us ? COLOR.highlight : COLOR.white, marginBottom: 8 }}>
              {d.name} <span style={{ opacity: k }}>{Math.round(d.v * k)}</span>
            </div>
            <div style={{ height: v ? 44 : 32, width: (d.v / 770) * maxW * k, background: d.us ? COLOR.highlight : i === 0 ? "#e8edf5" : "#5d6a84", borderRadius: 6, boxShadow: d.us ? `0 0 ${30 * glow}px rgba(249,210,60,0.7)` : "none" }} />
          </div>
        );
      })}
    </>
  );
};

// ---------------------------------------------------------------- 10. 6,764: the whole survey, not the city

// One block per structure the team mapped (PAPER Table 1), in six groups, one per survey area. They
// rise as the counter runs; then Valeriana's block (Block 2, 1,732) lights up and the rest dim.
const TOTAL = 6764;
const Count: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.count - X;
  const b = F.wilderness;
  const fill = ease(ramp(f, F.count, F.total + 4));
  const split = ease(ramp(f, F.number - 4, F.number + 14));
  const k = ramp(f, a, b);
  const pos: V3 = v ? [lerp(-30, 30, k), lerp(660, 620, k), lerp(340, 315, k)] : [lerp(-40, 40, k), lerp(230, 210, k), lerp(170, 150, k)];
  const look: V3 = v ? [0, 0, -10] : [0, 0, -6];
  const fov = v ? 40 : 46;
  const count = Math.round(TOTAL * fill);
  const top = v ? 380 : H * 0.24;
  return (
    <>
      <CountScene W={W} H={H} pos={pos} look={look} fov={fov} fill={fill} split={split} />
      <div style={{ position: "absolute", left: 0, right: 0, top, textAlign: "center", fontFamily: CAPTION, color: COLOR.white, opacity: ramp(f, F.count - 2, F.count + 6) }}>
        <div style={{ fontWeight: 900, fontSize: v ? 96 : 72, lineHeight: 1, textShadow: `0 4px 20px ${COLOR.labelShadow}` }}>{count.toLocaleString("en-US")}</div>
        <div style={{ fontWeight: 800, fontSize: v ? 34 : 26, color: "#c9d0dc", marginTop: 8 }}>structures in the whole survey</div>
      </div>
      <HighlightTag from={F.number} x={W * 0.5} y={top + (v ? 186 : 140)} text="VALERIANA'S BLOCK: 1,732" />
    </>
  );
};

// ---------------------------------------------------------------- 11. right by the highway (PAPER Fig. 3)

const Highway: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = camAt(
    [
      { f: F.wilderness - X, c: { nx: 0.5, ny: 0.5, w: v ? 1300 : 1500 } },
      { f: F.highway - 6, c: { nx: 0.5, ny: 0.36, w: v ? 1150 : 1600 } },
      { f: F.ask, c: { nx: 0.52, ny: 0.32, w: v ? 1200 : 1700 } },
    ],
    f,
  );
  const p = place("fig3", c, W, H);
  const [hx, hy] = p.pt(0.17, 0.33);
  const [vx, vy] = p.pt(0.83, 0.08);
  return (
    <>
      <FigImg fig="fig3" c={c} />
      <Light a={F.wilderness - X} b={F.ask} />
      <Leader from={F.highway} x1={hx} y1={hy} x2={hx + (v ? 160 : 200)} y2={hy - (v ? 260 : 200)} label="Highway" sub="CAM-269" />
      <HighlightTag from={F.highway + 10} x={v ? W * 0.6 : Math.min(vx, W - 300)} y={vy + (v ? 120 : 90)} text="VALERIANA'S CORE" />
    </>
  );
};

// ---------------------------------------------------------------- 12. the question, then follow

const AskCard: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = useSpring(F.ask + 6, 12);
  if (f < F.ask + 6) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: v ? W * 0.08 : W * 0.25,
        right: v ? W * 0.08 : W * 0.25,
        top: v ? H * 0.44 : H * 0.5,
        padding: v ? "30px 36px" : "22px 28px",
        background: COLOR.highlight,
        color: COLOR.ink,
        borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: v ? 58 : 44,
        lineHeight: 1.1,
        textAlign: "center",
        scale: `${0.85 + 0.15 * Math.min(1, k)}`,
        opacity: Math.min(1, k * 1.5),
        boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
      }}
    >
      How many more cities are still hiding?
    </div>
  );
};

// The question over real, unbroken canopy (Amazon, labelled), drifting slowly.
const Closing: React.FC = () => (
  <>
    <Clip name="canopy" a={F.ask - X} b={F.end} frames={300} zoom={[1, 1.12]} bright={1.05} />
    <Light a={F.ask - X} b={F.end} warm={0.14} />
    <Place from={F.ask} to={F.voEnd + 4} text="FOREST FOOTAGE: AMAZON" />
    <AskCard />
  </>
);

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.as}><Hook /></Shot>
    <Shot a={F.as} b={F.so - X}><River /></Shot>
    <Shot a={F.so - X} b={F.forest - X}><Globe /></Shot>
    <Shot a={F.forest - X} b={F.but - X}><Ruins /></Shot>
    <Shot a={F.but - X} b={F.some - X}><Flight /></Shot>
    <Shot a={F.some - X} b={F.processed - X}><Through /></Shot>
    <Shot a={F.processed - X} b={F.one - X}><Reveal /></Shot>
    <Shot a={F.one - X} b={F.plazas - X}><MapShot a={F.one - X} b={F.plazas} /></Shot>
    <Shot a={F.plazas - X} b={F.six - X}><SiteCore /></Shot>
    <Shot a={F.six - X} b={F.named - X}><Density /></Shot>
    <Shot a={F.named - X} b={F.count - X}><MapShot a={F.named - X} b={F.count} named /></Shot>
    <Shot a={F.count - X} b={F.wilderness - X}><Count /></Shot>
    <Shot a={F.wilderness - X} b={F.ask - X}><Highway /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Closing /></Shot>

    <HeadlineBox line1="A Maya city" line2="no scientist knew" from={0} to={F.as} />
    <HeadlineBox line1="As of 2024, he'd" line2="never been there" from={F.as} to={F.he} />
    <HeadlineBox line1="Around page 16" line2="of a Google search" from={F.he} to={F.so - X} />
    <HeadlineBox line1="How do you find" line2="a lost city?" from={F.so - X} to={F.forest - X} />
    <HeadlineBox line1="Walk right past" line2="large ruins" from={F.forest - X} to={F.but - X} />
    <HeadlineBox line1="2013: an aircraft" line2="firing a laser" from={F.but - X} to={F.wasnt} />
    <HeadlineBox line1="Not looking" line2="for ruins" from={F.wasnt} to={F.some - X} />
    <HeadlineBox line1="Through gaps" line2="in the leaves" from={F.some - X} to={F.shape} />
    <HeadlineBox line1="The shape" line2="of the land" from={F.shape} to={F.years - 4} />
    <HeadlineBox line1="Years later," line2="a PhD student" from={F.years - 4} to={F.processed - X} />
    <HeadlineBox line1="Under the trees:" line2="buildings" from={F.processed - X} to={F.one - X} />
    <HeadlineBox line1="Unknown to" line2="scientists" from={F.one - X} to={F.plazas - X} />
    <HeadlineBox line1="A Maya capital's" line2="hallmarks" from={F.plazas - X} to={F.six - X} />
    <HeadlineBox line1="2nd densest" line2="of 6 areas compared" from={F.six - X} to={F.named - X} />
    <HeadlineBox line1="Valeriana" line2="named for a lagoon" from={F.named - X} to={F.count - X} />
    <HeadlineBox line1="6,764 in all?" line2="The whole survey" from={F.count - X} to={F.wilderness - X} />
    <HeadlineBox line1="Right by" line2="the highway" from={F.wilderness - X} to={F.ask - X} />
    <HeadlineBox line1="How many more" line2="are hiding?" from={F.ask - X} to={F.voEnd + 4} />
    <FollowCard from={F.voEnd + 8} />
  </AbsoluteFill>
);

export const mayaCityValeriana: Short = {
  slug: "maya-city-valeriana",
  title: "A lost Maya city, found around page 16 of a Google search",
  edit,
  looks: [{ id: "Lidar", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: WIPE[0], name: "whoosh", volume: 0.16 },
    { at: F.sixteen, name: "pop", volume: 0.25 },
    { at: F.so - X, name: "whoosh", volume: 0.15 },
    { at: F.laser, name: "whoosh", volume: 0.12 },
    { at: F.shape, name: "whoosh", volume: 0.15 },
    { at: F.online, name: "tap", volume: 0.2 },
    { at: F.processed + 4, name: "whoosh", volume: 0.15 },
    { at: F.thousands, name: "sparkle", volume: 0.22 },
    { at: F.ballcourt, name: "tap", volume: 0.18 },
    { at: F.reservoir, name: "tap", volume: 0.18 },
    { at: F.houses, name: "tap", volume: 0.18 },
    { at: F.calakmul, name: "pop", volume: 0.2 },
    { at: F.number, name: "flick", volume: 0.22 },
    { at: F.ask + 6, name: "pop", volume: 0.2 },
  ],
};
