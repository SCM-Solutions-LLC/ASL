import React from "react";
import { AbsoluteFill, Easing, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import { Earth } from "../../geo/earth";
import { COURT, CountScene, Jungle, PYR, RES, WATER_Y, groundY, toScreen, type V3 } from "./three";
import alignment from "../../generated/maya-city-valeriana.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";

// Valeriana, the Maya city found in a forest-monitoring lidar survey (Auld-Thomas et al. 2024,
// Antiquity, CC BY 4.0). The idea (B3): the short is built out of the evidence itself. The paper's own
// lidar figures are the real images; we move a camera over them and point only at what the authors
// labelled (A6). Around them (revision 2, owner's ask for more 3D and a stronger hook): a 3D jungle
// diorama (three.tsx) for the hook, the forest path, the survey aircraft and its pulses, the trees
// stripping away, a tour of a generic Maya city and the dusk close; a globe; a drawn search page behind
// his quote; peak densities as bars; and the survey's 6,764 structures as 3D blocks.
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
  qFirst: at("i"),
  monitoring: at("monitoring"),
  processed: at("processed"),
  thousands: at("thousands"),
  one: at("one", 1),
  scientists: at("scientists"),
  plazas: at("plazas"),
  pyramids: at("pyramids", 1),
  ballcourt: at("ballcourt"),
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
const LIDAR_CREDIT = "Lidar: Auld-Thomas et al. 2024, Antiquity, CC BY 4.0";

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

// A 3D camera that moves between keyed poses (eased), like camAt does for the figures.
type Pose = { pos: V3; look: V3; fov?: number };
const poseAt = (keys: { f: number; p: Pose }[], f: number): Required<Pose> => {
  const fill = (p: Pose): Required<Pose> => ({ pos: p.pos, look: p.look, fov: p.fov ?? 48 });
  if (f <= keys[0].f) return fill(keys[0].p);
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i].f) {
      const t = inOut((f - keys[i - 1].f) / Math.max(1, keys[i].f - keys[i - 1].f));
      const a = fill(keys[i - 1].p);
      const b = fill(keys[i].p);
      const l3 = (u: V3, w: V3): V3 => [lerp(u[0], w[0], t), lerp(u[1], w[1], t), lerp(u[2], w[2], t)];
      return { pos: l3(a.pos, b.pos), look: l3(a.look, b.look), fov: lerp(a.fov, b.fov, t) };
    }
  }
  return fill(keys[keys.length - 1].p);
};
const gy = (x: number, z: number) => groundY(x, z);

// ---------------------------------------------------------------- a drawn search page (behind the quote) and its pager

// A search page drawn for the short: no logo, no real results, just the act of paging on. Its pager
// counts up to 16 as the narrator says "sixteen" (his words: "something like page 16").
const Results: React.FC<{ seed: number; hot?: number; k: number }> = ({ seed, hot = -1, k }) => {
  const { W, v } = useP();
  const rows = 6;
  return (
    <div style={{ display: "flex", flexDirection: "column", gap: v ? 34 : 22 }}>
      {Array.from({ length: rows }, (_, i) => {
        const r = ((seed * 31 + i * 17) % 40) / 100;
        const on = i === hot;
        return (
          <div key={i} style={{ opacity: k, translate: `0px ${(1 - k) * (20 + i * 6)}px`, padding: on ? "14px 18px" : 0, background: on ? "rgba(249,210,60,0.14)" : "transparent", border: on ? `3px solid ${COLOR.highlight}` : "none", borderRadius: 14 }}>
            <div style={{ height: v ? 16 : 11, width: (v ? 0.32 : 0.16) * W * (0.6 + r), background: "#5f8f6b", borderRadius: 8, marginBottom: 12 }} />
            <div style={{ height: v ? 28 : 19, width: (v ? 0.66 : 0.34) * W * (0.75 + r * 0.6), background: on ? COLOR.highlight : "#8ab4ff", borderRadius: 8, marginBottom: 12 }} />
            <div style={{ height: v ? 15 : 10, width: (v ? 0.78 : 0.4) * W * (0.8 + r * 0.4), background: "#3b4150", borderRadius: 8, marginBottom: 9 }} />
            <div style={{ height: v ? 15 : 10, width: (v ? 0.55 : 0.28) * W * (0.8 + r * 0.5), background: "#3b4150", borderRadius: 8 }} />
          </div>
        );
      })}
    </div>
  );
};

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

const SearchPage: React.FC<{ a: number; reach: number; hold?: boolean; hot?: number }> = ({ a, reach, hot = -1 }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // pages flick by, slow at first and faster, landing on 16 exactly at `reach`
  const t = Math.max(0, Math.min(1, (f - a) / Math.max(1, reach - a)));
  const page = Math.max(1, Math.min(16, 1 + Math.floor(15 * Math.pow(t, 1.6))));
  const flick = page < 16 ? (f % 4) / 4 : 0;
  const pop = page === 16 ? Math.max(0, 1 - (f - reach) / 10) : 0;
  const k = 1 - flick * 0.6;
  const tilt = lerp(9, 4, ease(ramp(f, a, reach + 40)));
  const z = lerp(1.0, 1.08, ramp(f, a, reach + 60));
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 70% at 50% 35%, #1c2433, #0b0e15 75%)" }}>
      <AbsoluteFill style={{ perspective: 1800 }}>
        <div
          style={{
            position: "absolute",
            left: v ? W * 0.06 : W * 0.24,
            right: v ? W * 0.06 : W * 0.24,
            top: v ? H * 0.25 : H * 0.2,
            bottom: v ? H * 0.12 : H * 0.06,
            background: "#141a24",
            borderRadius: 34,
            border: "2px solid #2a3344",
            boxShadow: "0 40px 120px rgba(0,0,0,0.6)",
            transform: `rotateX(${tilt}deg) scale(${z})`,
            transformOrigin: "50% 0%",
            padding: v ? "44px 46px" : "30px 34px",
            overflow: "hidden",
          }}
        >
          {/* search bar, no logo */}
          <div style={{ display: "flex", alignItems: "center", gap: 20, height: v ? 92 : 62, borderRadius: 60, background: "#222b3a", padding: "0 34px", marginBottom: v ? 48 : 30 }}>
            <svg width={v ? 44 : 30} height={v ? 44 : 30} viewBox="0 0 24 24">
              <circle cx="10" cy="10" r="7" fill="none" stroke="#9aa4b8" strokeWidth="2.6" />
              <line x1="15" y1="15" x2="21" y2="21" stroke="#9aa4b8" strokeWidth="2.6" strokeLinecap="round" />
            </svg>
            <div style={{ height: v ? 22 : 15, width: "52%", background: "#46526a", borderRadius: 10 }} />
          </div>
          <Results seed={page} hot={page === 16 ? hot : -1} k={k} />
          <div style={{ position: "absolute", left: v ? 46 : 34, bottom: v ? 44 : 28 }}>
            <Pager page={page} pop={pop} />
          </div>
        </div>
      </AbsoluteFill>
      <Light a={a} b={reach + 90} warm={0.12} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 1. hook: a city under the forest

// A misty dawn flyover of the 3D jungle, with the buried pyramid glowing through the trees from frame
// 0 (the hook image: something is under there). On "city" a scan band sweeps across and, for a
// moment, strips the trees inside it. On "sixteen" a page-16 pager pops in.
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = poseAt(
    [
      { f: 0, p: { pos: [58, 66, 86], look: [0, 16, -46], fov: v ? 52 : 40 } },
      { f: F.so, p: { pos: [40, 58, 62], look: [0, 15, -48], fov: v ? 50 : 38 } },
    ],
    f,
  );
  const sweep = ramp(f, F.city - 4, F.city + 46);
  const band = sweep > 0 && sweep < 1 ? { x: lerp(-90, 90, sweep), w: 22, k: Math.sin(Math.PI * sweep) } : undefined;
  const ghost = 0.55 + 0.45 * (0.5 + 0.5 * Math.sin(f / 9));
  const pop = useSpring(F.sixteen - 4, 12);
  const page = Math.max(1, Math.min(16, 1 + Math.floor(15 * ramp(f, F.he, F.sixteen))));
  return (
    <>
      <Jungle W={W} H={H} pos={c.pos} look={c.look} fov={c.fov} ghost={ghost} haze={1} drift={f / 30} bare={band ? { band } : {}} />
      <Light a={0} b={F.so} warm={0.16} />
      {f >= F.he - 6 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: v ? H * 0.52 : H * 0.62,
            display: "flex",
            justifyContent: "center",
            opacity: Math.min(1, pop * 1.5),
            scale: `${0.85 + 0.15 * Math.min(1, pop)}`,
          }}
        >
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
      <SmallPrint text="Map: Natural Earth" />
    </>
  );
};

// ---------------------------------------------------------------- 3. walking past ruins

// Eye level on a forest path. The pyramid is a few steps away and invisible, until "ruins" shows it
// in yellow through the trees; on "see" it fades again.
const Walk: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.forest - X;
  const t = ramp(f, a, F.but);
  const x = lerp(64, 44, t);
  const z = lerp(58, 14, t);
  const eye = gy(x, z) + 6;
  const ghost = ease(ramp(f, F.ruins - 2, F.ruins + 10)) * (1 - ease(ramp(f, F.see + 2, F.see + 18)));
  return (
    <>
      <Jungle W={W} H={H} pos={[x, eye, z]} look={[0, gy(0, -48) + 12, -48]} fov={v ? 60 : 46} mist={1} ghost={ghost * 0.8} />
      <Light a={a} b={F.but} warm={0.1} />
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
  const b = F.years - X;
  const planeX = lerp(150, 300, ramp(f, a, F.shape + 20));
  const beams = 1 - ramp(f, F.shape + 10, F.shape + 24);
  const sweep = lerp(110, 330, ease(ramp(f, F.shape - 2, F.online + 10)));
  const k = ramp(f, a, b);
  const pos: V3 = [lerp(140, 160, k), lerp(95, 125, k), lerp(130, 160, k)];
  const look: V3 = [220, 25, -10];
  return (
    <>
      <Jungle W={W} H={H} pos={pos} look={look} fov={v ? 56 : 42} bare={{ sweep }} survey={beams > 0 ? { planeX, frame: f, beams, cloud: beams } : undefined} />
      <Light a={a} b={b} warm={0.12} />
      <HighlightTag from={F.online} x={W * 0.5} y={H * (v ? 0.6 : 0.72)} text="FREE ONLINE" />
    </>
  );
};

// ---------------------------------------------------------------- 5. his words, on the search page

const qFrom = edit.words.findIndex((w) => w.start === F.qFirst);
const qTo = edit.words.findIndex((w) => w.start === F.monitoring);
const QUOTE = edit.words.slice(qFrom, qTo + 1).map((w) => ({
  text: w.text.replace(/^["“]/, "").replace(/["”.]+$/, ""),
  start: w.start,
  key: /^(16|sixteen|page)$/i.test(w.text.replace(/[^a-z0-9]/gi, "")),
}));

const Quote: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const plate = ramp(f, F.luke, F.luke + 10);
  const sz = v ? 54 : 40;
  return (
    <>
      <AbsoluteFill style={{ filter: "blur(6px) brightness(0.45)" }}>
        <SearchPage a={F.years - 60} reach={F.years - 1} hot={1} />
      </AbsoluteFill>
      <div style={{ position: "absolute", left: v ? 60 : W * 0.12, right: v ? 60 : W * 0.12, top: v ? H * 0.36 : H * 0.3 }}>
        <div style={{ opacity: plate, translate: `0px ${(1 - plate) * 16}px`, marginBottom: v ? 36 : 22 }}>
          <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 46 : 34, color: COLOR.white, textTransform: "uppercase", textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>Luke Auld-Thomas</div>
          <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 32 : 24, color: COLOR.highlight }}>PhD student, Tulane University (2024)</div>
        </div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: sz, lineHeight: 1.22, color: COLOR.white }}>
          <span style={{ color: COLOR.highlight, fontSize: sz * 1.6, lineHeight: 0, marginRight: 6, verticalAlign: "-0.25em" }}>“</span>
          {QUOTE.map((q, i) => {
            const on = ramp(f, q.start - 2, q.start + 3);
            const hot = q.key && on > 0.5;
            return (
              <span key={i}>
                <span style={{ opacity: 0.28 + 0.72 * on, color: hot ? COLOR.ink : COLOR.white, background: hot ? COLOR.highlight : "transparent", padding: hot ? "0 6px" : 0 }}>{q.text}</span>{" "}
              </span>
            );
          })}
          <span style={{ color: COLOR.highlight, fontSize: sz * 1.6, lineHeight: 0, verticalAlign: "-0.55em" }}>”</span>
        </div>
        <div style={{ marginTop: 24, fontFamily: CAPTION, fontWeight: 700, fontSize: v ? 28 : 22, color: "#c9d0dc", opacity: plate }}>to BBC News, 2024</div>
      </div>
    </>
  );
};

// ---------------------------------------------------------------- 6. under the trees: the city appears

// Over the site core: the trees strip away west to east and the buildings show, then the houses glow.
const Reveal: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.processed - X;
  const b = F.one;
  const k = ramp(f, a, b);
  const sweep = lerp(-330, 330, ease(ramp(f, F.processed + 4, F.thousands + 12)));
  const glow = ease(ramp(f, F.thousands, F.thousands + 14)) * (1 - 0.5 * ramp(f, F.thousands + 30, b));
  return (
    <>
      <Jungle W={W} H={H} pos={[lerp(30, 0, k), lerp(230, 190, k), lerp(230, 170, k)]} look={[0, 0, -20]} fov={v ? 56 : 42} bare={{ sweep }} glow={glow} />
      <Light a={a} b={b} warm={0.1} />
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
      <SmallPrint text={LIDAR_CREDIT} />
    </>
  );
};

// ---------------------------------------------------------------- 8. a tour of the city's features

// The stripped city, feature by feature, as the narrator names them. Labels name the kinds of feature
// the paper lists for Valeriana's core; the model itself is generic (see SOURCES).
const Tour: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const fv = v ? 54 : 40;
  const keys = [
    { f: F.plazas - X, p: { pos: [90, 120, 140] as V3, look: [8, 0, 0] as V3, fov: fv } },
    { f: F.pyramids - 4, p: { pos: [52, 60, 56] as V3, look: [0, 12, -40] as V3, fov: fv } },
    { f: F.ballcourt - 4, p: { pos: [-6, 42, 96] as V3, look: [-40, 2, 46] as V3, fov: fv } },
    { f: F.reservoir - 4, p: { pos: [-46, 52, 44] as V3, look: [-100, 0, -6] as V3, fov: fv } },
    { f: F.dense, p: { pos: [-20, 150, 160] as V3, look: [-10, 0, 0] as V3, fov: fv } },
  ];
  const c = poseAt(keys, f);
  const tag = (t: string, from: number, to: number, p: V3) => {
    const [x, y] = toScreen(W, H, c.pos, c.look, c.fov, p);
    return <HighlightTag from={from} to={to} x={Math.max(W * 0.34, Math.min(W * 0.66, x))} y={Math.max(H * 0.24, Math.min(H * 0.6, y))} text={t} />;
  };
  return (
    <>
      <Jungle W={W} H={H} pos={c.pos} look={c.look} fov={c.fov} bare={{ sweep: 2000 }} />
      <Light a={F.plazas - X} b={F.dense} warm={0.14} />
      {tag("PLAZA", F.plazas + 2, F.pyramids - 4, [8, 6, 10])}
      {tag("TEMPLE PYRAMID", F.pyramids, F.ballcourt - 4, [0, PYR.top + 10, -48])}
      {tag("BALLCOURT", F.ballcourt, F.reservoir - 4, [COURT.x, 14, COURT.z])}
      {tag("RESERVOIR", F.reservoir, F.dense - 2, [RES.x, WATER_Y + 14, RES.z])}
    </>
  );
};

// ---------------------------------------------------------------- 8b. the real lidar: dense houses

// PAPER Figure 4, the authors' own lidar of the site core: the houses around it, pointed at with a ring
// (the figure already carries their labels).
const P4 = { houses: { nx: 0.578, ny: 0.555 } };
const SiteCore: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const c = camAt(
    [
      { f: F.dense - X, c: { nx: 0.5, ny: 0.42, w: v ? 2500 : 2100 } },
      { f: F.six, c: { nx: 0.55, ny: 0.52, w: v ? 3300 : 2800 } },
    ],
    f,
  );
  const p = place("fig4", c, W, H);
  const [hx, hy] = p.pt(P4.houses.nx, P4.houses.ny);
  const o = ramp(f, F.houses - 2, F.houses + 6);
  const t = ((f - F.houses) % 36) / 36;
  return (
    <>
      <FigImg fig="fig4" c={c} />
      <Light a={F.dense - X} b={F.six} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <g opacity={o}>
          <circle cx={hx} cy={hy} r={(v ? 70 : 55) + 10 * Math.sin(f / 6)} fill="none" stroke={COLOR.highlight} strokeWidth={6} />
          <circle cx={hx} cy={hy} r={(v ? 70 : 55) + 70 * t} fill="none" stroke={COLOR.highlight} strokeWidth={4} opacity={1 - t} />
        </g>
      </svg>
      <HighlightTag from={F.dense - 4} x={W * 0.5} y={H * (v ? 0.48 : 0.62)} text="THE REAL LIDAR: HOUSES" />
      <SmallPrint text={LIDAR_CREDIT} />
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
      <SmallPrint text={LIDAR_CREDIT} />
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
      <SmallPrint text="Data: Auld-Thomas et al. 2024, Table 1" />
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
      <SmallPrint text={LIDAR_CREDIT} />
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

// The question over the forest at dusk: the camera rises and the canopy runs to the horizon.
const Closing: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = ease(ramp(f, F.ask - X, F.end));
  return (
    <>
      <Jungle W={W} H={H} pos={[lerp(160, 120, k), lerp(70, 150, k), lerp(240, 300, k)]} look={[lerp(-40, -80, k), 10, -200]} fov={v ? 56 : 42} dusk={1} haze={0.8} drift={f / 30} />
      <AskCard />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.so - X}><Hook /></Shot>
    <Shot a={F.so - X} b={F.forest - X}><Globe /></Shot>
    <Shot a={F.forest - X} b={F.but - X}><Walk /></Shot>
    <Shot a={F.but - X} b={F.some - X}><Flight /></Shot>
    <Shot a={F.some - X} b={F.years - X}><Through /></Shot>
    <Shot a={F.years - X} b={F.processed - X}><Quote /></Shot>
    <Shot a={F.processed - X} b={F.one - X}><Reveal /></Shot>
    <Shot a={F.one - X} b={F.plazas - X}><MapShot a={F.one - X} b={F.plazas} /></Shot>
    <Shot a={F.plazas - X} b={F.dense - X}><Tour /></Shot>
    <Shot a={F.dense - X} b={F.six - X}><SiteCore /></Shot>
    <Shot a={F.six - X} b={F.named - X}><Density /></Shot>
    <Shot a={F.named - X} b={F.count - X}><MapShot a={F.named - X} b={F.count} named /></Shot>
    <Shot a={F.count - X} b={F.wilderness - X}><Count /></Shot>
    <Shot a={F.wilderness - X} b={F.ask - X}><Highway /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Closing /></Shot>

    <HeadlineBox line1="A lost Maya city" line2="under this forest" from={0} to={F.as} />
    <HeadlineBox line1="As of 2024, he'd" line2="never been there" from={F.as} to={F.he} />
    <HeadlineBox line1="Around page 16" line2="of a Google search" from={F.he} to={F.so - X} />
    <HeadlineBox line1="How do you find" line2="a lost city?" from={F.so - X} to={F.forest - X} />
    <HeadlineBox line1="Walk right past" line2="large ruins" from={F.forest - X} to={F.but - X} />
    <HeadlineBox line1="2013: an aircraft" line2="firing lasers" from={F.but - X} to={F.wasnt} />
    <HeadlineBox line1="Not looking" line2="for ruins" from={F.wasnt} to={F.some - X} />
    <HeadlineBox line1="Lasers through" line2="the leaves" from={F.some - X} to={F.shape} />
    <HeadlineBox line1="The shape" line2="of the land" from={F.shape} to={F.years - X} />
    <HeadlineBox line1="Years later," line2="a PhD student" from={F.years - X} to={F.processed - X} />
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
    { at: F.city, name: "whoosh", volume: 0.14 },
    { at: F.sixteen, name: "pop", volume: 0.25 },
    { at: F.so - X, name: "whoosh", volume: 0.15 },
    { at: F.ruins, name: "sparkle", volume: 0.18 },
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
