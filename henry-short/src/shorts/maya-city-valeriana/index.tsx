import React from "react";
import { AbsoluteFill, Easing, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import { Earth } from "../../geo/earth";
import alignment from "../../generated/maya-city-valeriana.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";

// Valeriana, the Maya city found in a forest-monitoring lidar survey (Auld-Thomas et al. 2024,
// Antiquity, CC BY 4.0). The idea (B3): the short is built out of the evidence itself. The paper's own
// lidar figures are the real images; we move a camera over them and point only at what the authors
// labelled (A6). Around them: a drawn search page for the hook (the "page 16" account, never a
// screenshot), a cross-section of the aircraft and its laser pulses, a globe, and two flat diagrams of
// the paper's numbers (peak densities, and the survey's 6,764 structures).
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- maya-city-valeriana`), script and
// SOURCES in script/maya-city-valeriana.txt, fact-checked in factcheck/maya-city-valeriana.json.
// No burned-in captions (E5). Every beat hangs off a spoken word.
const edit = makeEdit({ alignment, outro: 96 });
const at = edit.at;

const F = {
  sixteen: at("sixteen"),
  so: at("so"),
  mexico: at("mexico"),
  forest: at("forest"),
  y2013: at("2013"),
  aircraft: at("aircraft"),
  mapping: at("mapping"),
  pulses: at("pulses"),
  ground: at("ground"),
  shape: at("shape"),
  online: at("freely"),
  years: at("years"),
  luke: at("luke"),
  qFirst: at("i"),
  monitoring: at("monitoring"),
  processed: at("processed"),
  thousands: at("thousands"),
  one: at("one"),
  scientists: at("scientists"),
  plazas: at("plazas"),
  pyramids: at("pyramids", 1),
  ballcourt: at("ballcourt"),
  reservoir: at("reservoir"),
  houses: at("houses"),
  six: at("six"),
  calakmul: at("calakmul"),
  named: at("named"),
  lagoon: at("lagoon"),
  across: at("across", 1),
  structures: at("structures"),
  number: at("valeriana's"),
  wilderness: at("wilderness"),
  highway: at("highway"),
  farming: at("farming"),
  ask: at("if"),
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

// ---------------------------------------------------------------- 1. hook: a search page, paging on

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

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const note = ramp(f, F.sixteen + 6, F.sixteen + 14);
  return (
    <>
      <SearchPage a={0} reach={F.sixteen} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: v ? H * 0.84 : H * 0.88,
          textAlign: "center",
          fontFamily: CAPTION,
          fontWeight: 800,
          fontSize: v ? 38 : 28,
          color: "#e9edf5",
          opacity: note,
          textShadow: `0 2px 10px ${COLOR.labelShadow}`,
          width: W,
        }}
      >
        his words: &ldquo;something like page 16&rdquo;
      </div>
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

// ---------------------------------------------------------------- 3. the forest (photo needed)

// The canopy shot wants a real photo of Calakmul rising out of the forest. The cloud runner could not
// download one (Wikimedia rate limit), so this is a labelled placeholder naming the exact file
// (CC BY 2.0, licence read on its Commons page 2026-12-07). Swap: put the file at
// public/img/maya-city-valeriana/calakmul-structure-1.jpg, declare it in SOURCES.json, and set PHOTO.
const PHOTO: string | null = null;

const Canopy: React.FC<{ a: number; b: number }> = ({ a, b }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = ramp(f, a, b);
  if (PHOTO) {
    return (
      <AbsoluteFill style={{ overflow: "hidden" }}>
        <Img src={staticFile(PHOTO)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", scale: `${1.04 + 0.1 * t}`, filter: "brightness(1.08) saturate(1.1)" }} />
        <Light a={a} b={b} />
        <SmallPrint text="Photo: CHeitz, CC BY 2.0" />
      </AbsoluteFill>
    );
  }
  return (
    <AbsoluteFill style={{ overflow: "hidden", background: "#0d1a12" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, scale: `${1.05 + 0.1 * t}` }}>
        <defs>
          <filter id="leaves">
            <feTurbulence type="fractalNoise" baseFrequency="0.012 0.016" numOctaves={5} seed={7} />
            <feColorMatrix values="0 0 0 0 0.10  0 0 0 0 0.30  0 0 0 0 0.12  0 0 0 1.6 -0.35" />
          </filter>
        </defs>
        <rect width={W} height={H} filter="url(#leaves)" />
      </svg>
      <div
        style={{
          position: "absolute",
          left: v ? 60 : W * 0.28,
          right: v ? 60 : W * 0.28,
          top: v ? H * 0.38 : H * 0.34,
          padding: v ? "34px 38px" : "24px 28px",
          border: `4px dashed ${COLOR.highlight}`,
          background: "rgba(10,14,12,0.78)",
          color: COLOR.white,
          fontFamily: CAPTION,
          fontWeight: 800,
          fontSize: v ? 36 : 26,
          lineHeight: 1.3,
        }}
      >
        <div style={{ color: COLOR.highlight, fontWeight: 900, fontSize: v ? 44 : 32, marginBottom: 12 }}>PHOTO NEEDED</div>
        Calakmul pyramid rising out of the forest.
        <br />
        Wikimedia Commons: &ldquo;Estructura I, as seen from Estructura II.jpg&rdquo; by CHeitz, CC BY 2.0
      </div>
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 4. the survey: aircraft, pulses, ground

// A cross-section drawn for the short: the aircraft crossing, its pulses fanning down, three layers of
// canopy in parallax, and the ground with mounds under the trees. On "ground" the pulses that get
// through light up the ground line; on "shape" the trees fade and the mounds stand out.
const TREES = [0, 1, 2].map((l) =>
  Array.from({ length: [9, 12, 15][l] }, (_, i) => {
    const s = ((i + 3) * 7919 + (l + 1) * 104729) % 10007;
    return { x: (i + (s % 100) / 100) / [9, 12, 15][l], r: 0.06 + ((s >> 2) % 30) / 1000 + l * 0.008, l };
  }),
).flat();

const Survey: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.y2013 - X;
  const groundY = H * (v ? 0.8 : 0.82);
  const canopyY = H * (v ? 0.58 : 0.55);
  const fly = ramp(f, a, F.years);
  const ax = lerp(-0.15, 1.15, fly) * W;
  const ay = H * (v ? 0.33 : 0.24);
  const bare = ease(ramp(f, F.shape - 4, F.shape + 18));
  const through = ease(ramp(f, F.ground - 4, F.ground + 10));
  const pulsesOn = ramp(f, F.aircraft, F.aircraft + 10);
  // ground profile with mounds (an illustration, not to scale; noted in SOURCES)
  const mound = (x: number) =>
    groundY -
    [0.18, 0.36, 0.52, 0.71, 0.86].reduce((y, c, i) => y + (i === 2 ? 130 : 60 + i * 8) * Math.max(0, 1 - Math.abs(x / W - c) / (i === 2 ? 0.07 : 0.045)), 0);
  const groundPath = Array.from({ length: 121 }, (_, i) => {
    const x = (i / 120) * W;
    return `${i ? "L" : "M"}${x},${mound(x)}`;
  }).join(" ");
  const pulses = Array.from({ length: 14 }, (_, i) => {
    const ph = ((f * 0.9 + i * 7) % 26) / 26;
    const dx = (i - 6.5) * (v ? 28 : 34);
    const gx = ax + dx * 4.2;
    const hitsGround = i % 3 === 0; // some get through to the ground
    const endY = hitsGround ? mound(gx) : canopyY + ((i * 37) % 60) - 20;
    return { x1: ax, y1: ay + 18, x2: lerp(ax, gx, ph), y2: lerp(ay + 18, endY, ph), hitsGround, gx, endY, ph };
  });
  return (
    <>
      <AbsoluteFill style={{ background: "linear-gradient(180deg, #0e1c33 0%, #1f3b57 55%, #2c4a3a 100%)" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="soil" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#8a6a45" />
            <stop offset="1" stopColor="#3a2a1a" />
          </linearGradient>
          <radialGradient id="leaf" cx="40%" cy="35%" r="70%">
            <stop offset="0" stopColor="#3f8a4a" />
            <stop offset="1" stopColor="#173d22" />
          </radialGradient>
        </defs>
        {/* ground and the mounds under the trees */}
        <path d={`${groundPath} L${W},${H} L0,${H} Z`} fill="url(#soil)" />
        <path d={groundPath} fill="none" stroke={COLOR.highlight} strokeWidth={6} opacity={through} strokeDasharray="10 8" />
        {/* trees: three layers, slow parallax opposite to the aircraft */}
        {TREES.map((t, i) => {
          const par = (t.l + 1) * 0.02 * fly * W;
          const x = ((t.x * W - par) % W + W) % W;
          const y = canopyY + t.l * 42;
          const rr = t.r * W;
          return (
            <g key={i} opacity={1 - bare * (0.88 - t.l * 0.04)}>
              <rect x={x - 6} y={y} width={12} height={mound(x) - y} fill="#3b2a1c" />
              <ellipse cx={x} cy={y} rx={rr} ry={rr * 0.72} fill="url(#leaf)" />
            </g>
          );
        })}
        {/* pulses */}
        {pulses.map((p, i) => (
          <g key={i} opacity={pulsesOn}>
            <line x1={p.x1} y1={p.y1} x2={p.x2} y2={p.y2} stroke={p.hitsGround ? COLOR.highlight : "#ff6a5a"} strokeWidth={3} opacity={0.75} />
            {p.ph > 0.92 ? <circle cx={p.gx} cy={p.endY} r={8} fill={p.hitsGround ? COLOR.highlight : "#ff6a5a"} opacity={(1 - p.ph) * 10} /> : null}
          </g>
        ))}
        {/* the aircraft, side view */}
        <g transform={`translate(${ax},${ay})`}>
          <path d="M-90,0 C-60,-14 50,-14 92,-2 L100,4 C60,12 -60,12 -90,6 Z" fill="#e8edf5" />
          <path d="M-20,0 L-50,-44 L-28,-44 L18,0 Z" fill="#c9d2df" />
          <path d="M-84,-2 L-98,-34 L-84,-34 L-66,-2 Z" fill="#c9d2df" />
          <circle cx={0} cy={12} r={9} fill={COLOR.red} />
        </g>
      </svg>
      <HighlightTag from={F.online} x={W * 0.5} y={H * (v ? 0.46 : 0.42)} text="FREE ONLINE" />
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

// ---------------------------------------------------------------- 6. under the trees: the canopy lifts

// PAPER Figure 3 (Block 2). The block's lidar sits inside a satellite view of the forest. A canopy
// layer lies over the block and peels away from left to right on "processed", showing the buildings.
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
            <feColorMatrix values="0.35 0 0 0 -0.05  0.75 0 0 0 0.0  0.3 0 0 0 -0.02  0 0 0 0 1" />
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
      <HighlightTag from={F.thousands} x={W * 0.5} y={H * (v ? 0.7 : 0.78)} text="THIS BLOCK: 1,732" />
      <SmallPrint text={LIDAR_CREDIT} />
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

// ---------------------------------------------------------------- 8. the site core, feature by feature

// PAPER Figure 4. Points are where the authors' own labels point (pixel positions read off the figure).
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
      { f: F.plazas - X, c: { nx: 0.5, ny: 0.3, w: v ? 2700 : 2200 } },
      { f: F.ballcourt - 4, c: { nx: P4.core.nx, ny: 0.27, w: big } },
      { f: F.reservoir - 4, c: { nx: 0.5, ny: 0.32, w: big } },
      { f: F.houses - 2, c: { nx: 0.47, ny: 0.36, w: big * 0.92 } },
      { f: F.six, c: { nx: 0.52, ny: 0.48, w: v ? 2500 : 2100 } },
    ],
    f,
  );
  const p = place("fig4", c, W, H);
  const pt = (k: keyof typeof P4) => p.pt(P4[k].nx, P4[k].ny);
  const [cx, cy] = pt("core");
  const [bx, by] = pt("ballcourt");
  const [dx, dy] = pt("dam");
  const [hx, hy] = pt("houses");
  return (
    <>
      <FigImg fig="fig4" c={c} />
      <Light a={F.plazas - X} b={F.six} />
      {/* The figure already carries the authors' own labels, so point at them with rings, not second labels. */}
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {([
          [cx, cy, F.plazas, F.ballcourt],
          [bx, by, F.ballcourt, F.reservoir],
          [dx, dy, F.reservoir, F.houses],
          [hx, hy, F.houses, F.six],
        ] as const).map(([x, y, a, b], i) => {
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
      <HighlightTag from={F.plazas} to={F.ballcourt - 2} x={W * 0.5} y={H * (v ? 0.58 : 0.7)} text="SITE CORE" />
      <HighlightTag from={F.ballcourt} to={F.reservoir - 2} x={W * 0.5} y={H * (v ? 0.58 : 0.7)} text="BALLCOURT" />
      <HighlightTag from={F.reservoir} to={F.houses - 2} x={W * 0.5} y={H * (v ? 0.58 : 0.7)} text="DAM: A RESERVOIR" />
      <HighlightTag from={F.houses} x={W * 0.5} y={H * (v ? 0.58 : 0.7)} text="HOUSES" />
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

// One square per 10 structures (PAPER Table 1): 677 squares, 173 of them Valeriana's block (1,732).
const TOTAL = 6764;
const BLOCK2 = 1732;
const Count: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const n = Math.ceil(TOTAL / 10);
  const nb = Math.round(BLOCK2 / 10);
  const cols = v ? 34 : 40;
  const cell = v ? (W - 120) / cols : (W * 0.6) / cols;
  const x0 = v ? 60 : W * 0.2;
  const y0 = v ? H * 0.25 : H * 0.36;
  const fill = ease(ramp(f, F.across, F.structures + 6));
  const split = ease(ramp(f, F.number - 4, F.number + 14));
  const count = Math.round(TOTAL * fill);
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 20% 80%, rgba(95,70,140,0.22), transparent 70%), ${COLOR.night}` }} />
      <div style={{ position: "absolute", left: x0, top: y0 - (v ? 120 : 90), fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 72 : 54, color: COLOR.white }}>
        {count.toLocaleString("en-US")} <span style={{ fontSize: v ? 36 : 28, color: "#c9d0dc" }}>structures, whole survey (122 km²)</span>
      </div>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: n }, (_, i) => {
          const on = i / n < fill;
          const isB = i < nb;
          const x = x0 + (i % cols) * cell;
          const y = y0 + Math.floor(i / cols) * cell;
          const col = isB ? (split > 0 ? COLOR.highlight : "#8ab4ff") : "#8ab4ff";
          return <rect key={i} x={x + 2} y={y + 2} width={cell - 4} height={cell - 4} rx={3} fill={col} opacity={on ? (isB ? 1 : 1 - 0.55 * split) : 0} />;
        })}
      </svg>
      <div style={{ position: "absolute", left: x0, top: y0 + Math.ceil(n / cols) * cell + 30, opacity: split, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 46 : 34, color: COLOR.highlight }}>
        Valeriana&apos;s block: 1,732
      </div>
      <div style={{ position: "absolute", left: x0, top: y0 + Math.ceil(n / cols) * cell + (v ? 96 : 76), opacity: split, fontFamily: CAPTION, fontWeight: 700, fontSize: v ? 30 : 24, color: "#c9d0dc" }}>
        1 square = 10 structures
      </div>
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
      Which forest would you scan first?
    </div>
  );
};

const Closing: React.FC = () => {
  const f = useCurrentFrame();
  const { v } = useP();
  const c = camAt(
    [
      { f: F.ask - X, c: { nx: 0.5, ny: 0.3, w: v ? 2300 : 2000 } },
      { f: F.end, c: { nx: 0.55, ny: 0.28, w: v ? 2900 : 2400 } },
    ],
    f,
  );
  const dim = 0.35 + 0.2 * ramp(f, F.voEnd, F.voEnd + 20);
  return (
    <>
      <FigImg fig="fig4" c={c} dim={dim} />
      <AskCard />
      <SmallPrint text={LIDAR_CREDIT} />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.so - X}><Hook /></Shot>
    <Shot a={F.so - X} b={F.forest - X}><Globe /></Shot>
    <Shot a={F.forest - X} b={F.y2013 - X}><Canopy a={F.forest - X} b={F.y2013} /></Shot>
    <Shot a={F.y2013 - X} b={F.years - X}><Survey /></Shot>
    <Shot a={F.years - X} b={F.processed - X}><Quote /></Shot>
    <Shot a={F.processed - X} b={F.one - X}><Reveal /></Shot>
    <Shot a={F.one - X} b={F.plazas - X}><MapShot a={F.one - X} b={F.plazas} /></Shot>
    <Shot a={F.plazas - X} b={F.six - X}><SiteCore /></Shot>
    <Shot a={F.six - X} b={F.named - X}><Density /></Shot>
    <Shot a={F.named - X} b={F.across - X}><MapShot a={F.named - X} b={F.across} named /></Shot>
    <Shot a={F.across - X} b={F.wilderness - X}><Count /></Shot>
    <Shot a={F.wilderness - X} b={F.ask - X}><Highway /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Closing /></Shot>

    <HeadlineBox line1="A lost Maya city" line2="and a Google search" from={0} to={F.so - X} />
    <HeadlineBox line1="How do you lose" line2="a whole city?" from={F.so - X} to={F.y2013 - X} />
    <HeadlineBox line1="2013: an aircraft" line2="mapping the forest" from={F.y2013 - X} to={F.pulses} />
    <HeadlineBox line1="Lasers through" line2="the leaves" from={F.pulses} to={F.years - X} />
    <HeadlineBox line1="Around page 16" line2="of a Google search" from={F.years - X} to={F.processed - X} />
    <HeadlineBox line1="Under the trees:" line2="buildings" from={F.processed - X} to={F.one - X} />
    <HeadlineBox line1="Unknown to" line2="scientists" from={F.one - X} to={F.plazas - X} />
    <HeadlineBox line1="A Maya capital's" line2="hallmarks" from={F.plazas - X} to={F.six - X} />
    <HeadlineBox line1="2nd densest" line2="of 6 areas compared" from={F.six - X} to={F.named - X} />
    <HeadlineBox line1="Valeriana" line2="named for a lagoon" from={F.named - X} to={F.across - X} />
    <HeadlineBox line1="6,764 structures?" line2="That's the whole survey" from={F.across - X} to={F.wilderness - X} />
    <HeadlineBox line1="Right by" line2="the highway" from={F.wilderness - X} to={F.ask - X} />
    <HeadlineBox line1="Where would you" line2="scan first?" from={F.ask - X} to={F.voEnd + 4} />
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
    { at: F.sixteen, name: "pop", volume: 0.25 },
    { at: F.so - X, name: "whoosh", volume: 0.15 },
    { at: F.aircraft, name: "whoosh", volume: 0.12 },
    { at: F.online, name: "tap", volume: 0.2 },
    { at: F.processed + 6, name: "whoosh", volume: 0.15 },
    { at: F.thousands, name: "sparkle", volume: 0.22 },
    { at: F.ballcourt, name: "tap", volume: 0.18 },
    { at: F.reservoir, name: "tap", volume: 0.18 },
    { at: F.houses, name: "tap", volume: 0.18 },
    { at: F.calakmul, name: "pop", volume: 0.2 },
    { at: F.number, name: "flick", volume: 0.22 },
    { at: F.ask + 6, name: "pop", volume: 0.2 },
  ],
};
