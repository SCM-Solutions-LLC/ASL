import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, OffthreadVideo, random, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER } from "../../fonts";
import alignment from "../../generated/geminids.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";
import { AU, CROSS_E, NightEarth, earthSurf, COMET_CROSS, EARTH_CROSS, RockScene, SpaceScene, eccentric, phaethonAt, planetAt, toScreen, type V3 } from "./three";

// Geminids 2026: the meteor shower nobody can fully explain. The idea (B3) is a cold case told
// forwards: the shower you can watch this weekend, the suspect found in 1983 (an asteroid, not a
// comet), the theory that the Sun's heat cracks it, the 2023 twist (its "dust" tail is sodium gas),
// the Parker Solar Probe trail that holds far too much dust, and the open verdict.
// Real pictures carry the proof beats (NASA's all-sky Geminid composite, comet NEOWISE, Arecibo's
// radar images of Phaethon, Parker's WISPR trail); 3D carries what no camera can show (the orbit
// past Mercury, the hot rock, the tail turning to sodium, a breakup). The night sky scenes are
// drawn: the meteors are an illustration of a shower radiating from Gemini, not a recording.
//
// VO: Qwen3-TTS channel voice (`npm run tts:qwen -- geminids`), script/geminids.txt, fact-checked in
// factcheck/geminids.json. No burned-in captions (E5). No on-screen "3D illustration" labels (A6).
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  start: 0,
  nobody: at("nobody", 0),
  under: at("under"),
  hundred: at("under"), // the count runs up as "That's under perfect skies" is said
  called: at("called"),
  yet: at("yet"),
  why: at("growing") - 14, // "And they have been growing ever since"
  drifting: at("drifting"),
  stronger: at("stronger"),
  then: at("then", 0),
  anywhere: at("anywhere"),
  streak: at("streak"),
  burning: at("burning"),
  c1800: at("mid1800s"),
  most: at("most"),
  comets: at("comets"),
  when: at("when", 0),
  shooting: at("shooting", 1),
  y1983: at("1983"),
  rock: at("rock", 0),
  matched: at("matched"),
  wasnt: at("didn't"), // "and it didn't look like a comet"
  small: at("small"),
  five: at("five"),
  named: at("named"),
  myth: at("myth"),
  chariot: at("chariot"),
  lives: at("lives"),
  every: at("every"),
  dives: at("dives"),
  mercury: at("mercury's"),
  surface: at("surface"),
  seven: at("seven"),
  suspected: at("suspected"),
  cracking: at("cracking", 0),
  shedding: at("shedding"),
  spacecraft: at("spacecraft", 0),
  tail: at("tail", 0),
  y2023: at("2023"),
  sodium: at("sodium"),
  parker: at("parker"),
  photographed: at("photographed"),
  far: at("far"),
  where: at("where"),
  some: at("some"),
  breakup: at("breakup"),
  thousand: at("six"),
  night: at("night"),
  broke: at("broke"),
  knows: at("knows"),
  japanese: at("japanese"),
  destiny: at("destiny"),
  closer: at("closer"),
  until: at("until", 0),
  thirteenth: at("thirteenth"),
  ten2: at("ten", 1),
  thin: at("thin"),
  dawn: at("dawn"),
  city: at("city"),
  lie: at("lie"),
  half: at("half", 2),
  end: edit.duration,
};
const FOLLOW = F.burning + 26; // the card comes up as the last line ends; nothing is spoken over it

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

// Credits: bottom left in 9:16 (above the platforms' own caption area), the brand spot in 16:9.
// Owner, 2026-12-08 (Maya review): no on-screen credit lines, they cut into the picture; every
// credit goes in the captions/description instead. Kept as a no-op so the credit text stays next
// to each picture in the code for the upload kit.
const Fine: React.FC<{ text: string }> = ({ text }) => {
  const { v } = useP();
  if (text) return null;
  if (!v) return <SmallPrint text={text} />;
  return <div style={{ position: "absolute", left: 56, right: 200, bottom: 330, fontFamily: MARKER, fontSize: 30, lineHeight: 1.15, color: COLOR.white, opacity: 0.9, textShadow: `0 1px 6px ${COLOR.labelShadow}, 0 0 2px ${COLOR.labelShadow}` }}>{text}</div>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.7 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />;

// A real photograph, full frame in 9:16 with a slow push and drift; in 16:9 a large print over a
// blurred copy of itself.
const Photo: React.FC<{ src: string; aspect: number; a: number; b: number; z0?: number; z1?: number; x0?: number; x1?: number; y0?: number; y1?: number; filter?: string; fit?: "cover" | "contain" }> = ({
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
}) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, a, b));
  const z = z0 + (z1 - z0) * t;
  const w = v ? W : W * 0.66;
  const h = v ? H : w / aspect;
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${filter} blur(34px) brightness(0.45)` }} />
      <div style={{ position: "absolute", left: (W - w) / 2, top: (H - h) / 2, width: w, height: h, overflow: "hidden", boxShadow: v ? undefined : "0 30px 90px rgba(0,0,0,0.6)" }}>
        <Img
          src={staticFile(src)}
          style={{ width: "100%", height: "100%", objectFit: fit, objectPosition: `${(x0 + (x1 - x0) * t) * 100}% ${(y0 + (y1 - y0) * t) * 100}%`, filter, scale: `${z}` }}
        />
      </div>
      <Vignette k={0.45} />
    </AbsoluteFill>
  );
};

// A crop of a photo placed in a box on screen, with a slow push-in about a focus point that stays put.
// `pt` maps a point of the picture (fractions of its width and height) to the screen, so leaders and
// traces land exactly on what they point at.
type Crop = { x0: number; y0: number; x1: number; y1: number };
const cropLayout = (aspect: number, c: Crop, box: { l: number; t: number; w: number }, focus: [number, number], z: number) => {
  const iw = (box.w / (c.x1 - c.x0)) * z;
  const ih = iw / aspect;
  const h = (box.w * ((c.y1 - c.y0) / aspect)) / (c.x1 - c.x0);
  const sx = box.l + ((focus[0] - c.x0) / (c.x1 - c.x0)) * box.w;
  const sy = box.t + ((focus[1] - c.y0) / (c.y1 - c.y0)) * h;
  const left = sx - focus[0] * iw;
  const top = sy - focus[1] * ih;
  return { iw, ih, h, left, top, pt: (x: number, y: number): [number, number] => [left + x * iw, top + y * ih] };
};
const CropPhoto: React.FC<{ src: string; L: ReturnType<typeof cropLayout>; box: { l: number; t: number; w: number }; filter?: string; frame?: boolean }> = ({ src, L, box, filter = "contrast(1.08) brightness(1.08)", frame }) => {
  const { W, H } = useP();
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${filter} blur(34px) brightness(0.35)` }} />
      <div style={{ position: "absolute", left: box.l, top: box.t, width: box.w, height: L.h, overflow: "hidden", boxShadow: frame ? "0 30px 90px rgba(0,0,0,0.6)" : undefined }}>
        <Img src={staticFile(src)} style={{ position: "absolute", left: L.left - box.l, top: L.top - box.t, width: L.iw, height: L.ih, maxWidth: "none", filter }} />
      </div>
      <Vignette k={0.35} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the night sky (drawn)

// Stars in three depths (parallax), a faint Milky Way band, hills in silhouette, and meteors that
// radiate from one point in Gemini. Meteors are drawn: an illustration of a shower, not a record.
const STARS = Array.from({ length: 260 }, (_, i) => ({
  x: random(`gs-x-${i}`),
  y: random(`gs-y-${i}`) * 0.85,
  r: 0.8 + 2.2 * Math.pow(random(`gs-r-${i}`), 4),
  o: 0.35 + 0.65 * random(`gs-o-${i}`),
  d: 0.3 + random(`gs-d-${i}`),
  ph: random(`gs-p-${i}`) * 6.28,
}));
// A shower: one meteor every 1/rate seconds, each a streak away from the radiant.
const meteorList = (seed: string, rate: number, seconds: number) =>
  Array.from({ length: Math.ceil(rate * seconds) }, (_, i) => ({
    t0: rate >= 3 && i < 5 ? 0.03 + i * 0.32 : (i + random(`${seed}-t-${i}`) * 0.8) / rate,
    ang: random(`${seed}-a-${i}`) * Math.PI * 2,
    d0: 0.04 + 0.22 * random(`${seed}-d-${i}`),
    len: 0.1 + 0.14 * random(`${seed}-l-${i}`),
    dur: 0.5 + 0.6 * random(`${seed}-u-${i}`),
    b: 0.6 + 0.4 * random(`${seed}-b-${i}`),
  }));

const TREES = Array.from({ length: 46 }, (_, i) => ({ x: random(`gm-tr-${i}`), h: 0.5 + random(`gm-th-${i}`) }));

const Sky: React.FC<{ a: number; rate: number; seed: string; pan?: [number, number]; moon?: number; radiantLabel?: number }> = ({ a, rate, seed, pan = [0, 0], moon = -1, radiantLabel = -1 }) => {
  const f = useCurrentFrame();
  const { W, H, fps, v } = useP();
  const sec = (f - a) / fps;
  const meteors = React.useMemo(() => meteorList(seed, rate, 40), [seed, rate]);
  const px = pan[0] * sec;
  const py = pan[1] * sec;
  const R: [number, number] = [W * 0.62 + px * 0.6, H * (v ? 0.27 : 0.25) + py * 0.6];
  const diag = Math.hypot(W, H);
  const hill = (k: number, amp: number, base: number, shift: number) => {
    const pts = Array.from({ length: 161 }, (_, i) => {
      const u = i / 160;
      const x = u * (W + 400) - 200 + shift;
      const y = H * base - amp * (0.55 + 0.3 * Math.sin(u * 7 * k + k) + 0.12 * Math.sin(u * 23 * k + 2 * k) + 0.04 * Math.sin(u * 71 + k * 5));
      return `${x},${y}`;
    });
    return `M-400,${H + 10} L${pts.join(" L")} L${W + 400},${H + 10} Z`;
  };
  const moonT = moon >= 0 ? (f - moon) / fps : 0;
  return (
    <AbsoluteFill style={{ background: "linear-gradient(to bottom, #04060f 0%, #0b1330 52%, #1b2a4f 78%, #2c3b5d 100%)" }}>
      <AbsoluteFill style={{ background: "linear-gradient(120deg, transparent 30%, rgba(170,180,230,0.10) 45%, rgba(200,190,230,0.14) 52%, rgba(170,180,230,0.08) 60%, transparent 72%)", translate: `${px * 0.3}px ${py * 0.3}px` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id={`m-${seed}`} x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#ffffff" stopOpacity="0" />
            <stop offset="0.85" stopColor="#fff6d0" stopOpacity="0.85" />
            <stop offset="1" stopColor="#ffffff" stopOpacity="1" />
          </linearGradient>
        </defs>
        {STARS.map((s, i) => (
          <circle key={i} cx={(((s.x * W + px * s.d) % W) + W) % W} cy={s.y * H + py * s.d} r={s.r} fill="#fff" opacity={s.o * (0.75 + 0.25 * Math.sin(f * 0.15 + s.ph))} />
        ))}
        {meteors.map((m, i) => {
          const u = (sec - m.t0) / m.dur;
          if (u < 0 || u > 1) return null;
          const head = m.d0 + m.len * ease(u);
          const tailL = m.len * 0.6 * Math.min(1, u * 3);
          const x2 = R[0] + Math.cos(m.ang) * head * diag;
          const y2 = R[1] + Math.sin(m.ang) * head * diag;
          const x1 = R[0] + Math.cos(m.ang) * (head - tailL) * diag;
          const y1 = R[1] + Math.sin(m.ang) * (head - tailL) * diag;
          const o = m.b * Math.sin(Math.PI * Math.min(1, u * 1.1));
          const deg = (Math.atan2(y2 - y1, x2 - x1) * 180) / Math.PI;
          const len = Math.hypot(x2 - x1, y2 - y1);
          return (
            <g key={i} transform={`translate(${x1},${y1}) rotate(${deg})`} opacity={o}>
              <rect x={0} y={-3.5 * m.b} width={len} height={7 * m.b} rx={3.5} fill={`url(#m-${seed})`} />
              <circle cx={len} cy={0} r={6 * m.b} fill="#fffbe8" />
              <circle cx={len} cy={0} r={26 * m.b} fill="#fff1b8" opacity={0.22} />
            </g>
          );
        })}
        {moon >= 0 ? (
          <g transform={`translate(${W * 0.16 + px * 0.5}, ${H * 0.62 + moonT * 18})`} opacity={interpolate(moonT, [0, 0.4], [0, 1], clamp)}>
            <circle r={46} fill="#fff7dc" />
            <circle r={46} cx={14} cy={-6} fill="#0b1330" />
            <circle r={90} fill="#fff3c8" opacity={0.08} />
          </g>
        ) : null}
        <path d={hill(1.3, H * 0.06, v ? 0.82 : 0.84, px * 1.2)} fill="#0c1324" />
        <path d={hill(2.1, H * 0.045, v ? 0.88 : 0.9, px * 1.8)} fill="#070b16" />
        {/* a ragged line of conifers on the near ridge, in silhouette */}
        {TREES.map((tr, i) => {
          const x = ((tr.x * (W + 300) + px * 1.8) % (W + 300)) - 150;
          const base = H * (v ? 0.885 : 0.905) - H * 0.02 * Math.sin(tr.x * 9);
          const h = H * (v ? 0.05 : 0.08) * tr.h;
          const w = h * 0.32;
          const tiers = 6;
          const d = Array.from({ length: tiers }, (_, k) => {
            const y0 = base - (h * k) / tiers;
            const ww = w * (1 - k / tiers) + w * 0.12;
            return `M${x - ww},${y0} L${x},${y0 - h / tiers * 1.9} L${x + ww},${y0} Z`;
          }).join(" ");
          return <path key={i} d={`${d} M${x - 2},${base} h4 v${H * 0.03} h-4 Z`} fill="#05080f" />;
        })}
      </svg>
      {radiantLabel >= 0 ? <Leader from={radiantLabel} x1={R[0]} y1={R[1]} x2={R[0] - W * 0.22} y2={R[1] + H * 0.12} label="Gemini" sub="where they seem to come from" /> : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- shots

// Hook: Earth's night side from orbit, city lights below, Geminids streaking into the air.
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, 0, F.under));
  const target = earthSurf(-82, 36, 100);
  const pos = mix3(earthSurf(-70, 6, 232).toArray() as V3, earthSurf(-76, 14, 168).toArray() as V3, k);
  const look = mix3(earthSurf(-84, 44, 100).toArray() as V3, target.toArray() as V3, k);
  return (
    <>
      <NightEarth W={W} H={H} t={t + 3} pos={pos} look={look} fov={v ? 52 : 38} rate={1.4} />
      <Vignette k={0.3} />
    </>
  );
};

const ALLSKY = "img/geminids/allsky-geminids-nasa-msfc.jpg"; // 1536×1152
const AllSky: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const n = Math.round(interpolate(f, [F.hundred - 6, F.hundred + 16], [0, 150], { ...clamp, easing: Easing.out(Easing.cubic) }));
  return (
    <>
      <Photo src={ALLSKY} aspect={4 / 3} a={F.under - X} b={F.called} z0={v ? 1.0 : 1.0} z1={1.12} x0={0.45} x1={0.52} filter="contrast(1.15) brightness(1.15)" />
      <HighlightTag from={F.hundred - 4} x={W / 2} y={H * (v ? 0.73 : 0.82)} text={`UP TO ${n} AN HOUR`} />
      <Fine text="Geminid meteors in one night, NASA all-sky camera. Photo: NASA/MSFC Meteoroid Environment Office" />
    </>
  );
};

const Early: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Sky a={F.yet - X} rate={0.8} seed="early" pan={[-8, 0]} />
      <HighlightTag from={at("ten", 0) - 3} x={W / 2} y={H * (v ? 0.62 : 0.7)} text="10–20 AN HOUR" />
    </>
  );
};

// "They're called Geminids": the drawn sky with the meteors fanning out of one point, Gemini.
const Name: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Sky a={F.called - X} rate={2.2} seed="name" pan={[6, 0]} radiantLabel={F.called + 20} />
      <HighlightTag from={at("gemini") - 2} x={W / 2} y={H * (v ? 0.66 : 0.74)} text="GEMINI = THE TWINS" />
    </>
  );
};
// "Still growing": a schematic, seen from above. The dust trail slides outward toward
// Earth's orbit (Ryabova & Rendtel 2018, section 2.2); Earth then starts to plough through it.
const DRIFT_DOTS = Array.from({ length: 420 }, (_, i) => ({ t: random(`gd-t-${i}`), o: (random(`gd-o-${i}`) + random(`gd-p-${i}`) + random(`gd-q-${i}`) - 1.5) * 0.9, r: 1.5 + random(`gd-r-${i}`) * 2.6, a: 0.35 + random(`gd-a-${i}`) * 0.6 }));
const Drift: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const k = inOut(ramp(f, F.why + 10, F.stronger + 6));
  const cx = W * 0.5;
  const RE = W * 1.25; // Earth's orbit, a wide arc through the middle of the frame
  const cy = H * (v ? 0.5 : 0.55) + RE;
  const gap = W * (0.16 * (1 - k) + 0.03); // how far inside Earth's orbit the trail's core runs
  const band = W * 0.07;
  const ea = -Math.PI / 2 - 0.42 + 0.84 * ramp(f, F.why - X, F.then + X);
  const ex = cx + RE * Math.cos(ea);
  const ey = cy + RE * Math.sin(ea);
  const hits = 0.25 + 0.75 * ramp(f, F.drifting, F.stronger + 10); // meteors from the start, more as the trail closes in
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 120%, #1a2038 0%, #070912 60%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {STARS.slice(0, 140).map((st, i) => <circle key={i} cx={st.x * W} cy={st.y * H} r={st.r * 0.8} fill="#fff" opacity={0.6 * st.o} />)}
        <polyline points={Array.from({ length: 81 }, (_, i) => { const an = -Math.PI / 2 - 0.6 + (1.2 * i) / 80; return `${cx + RE * Math.cos(an)},${cy + RE * Math.sin(an)}`; }).join(" ")} fill="none" stroke="#6fa8ff" strokeWidth={5} opacity={0.9} />
        {DRIFT_DOTS.map((d, i) => {
          const ang = -Math.PI / 2 - 0.62 + 1.24 * d.t + 0.1;
          const rr = RE - gap + d.o * band + (d.t - 0.5) * W * 0.5; // the trail crosses the orbit at an angle
          return <circle key={i} cx={cx + rr * Math.cos(ang)} cy={cy + rr * Math.sin(ang)} r={d.r * 1.9} fill="#ffd9a0" opacity={Math.min(1, d.a + 0.25)} />;
        })}
        {Array.from({ length: 7 }, (_, i) => {
          const ph = ((f + i * 9) % 30) / 30;
          const ang = (i / 7) * Math.PI * 2;
          return <line key={i} x1={ex + Math.cos(ang) * 26} y1={ey + Math.sin(ang) * 26} x2={ex + Math.cos(ang) * (26 + 34 * ph)} y2={ey + Math.sin(ang) * (26 + 34 * ph)} stroke="#fff3c4" strokeWidth={4} strokeLinecap="round" opacity={hits * (1 - ph)} />;
        })}
        <circle cx={ex} cy={ey} r={20} fill="#3f8cff" stroke="#bfe0ff" strokeWidth={3} />
      </svg>
      <Leader from={F.why + 6} x1={ex} y1={ey} x2={ex + (ex < W / 2 ? 1 : -1) * W * 0.1} y2={ey - H * 0.1} label="Earth" sub="on its orbit" />
      <Leader from={F.why + 16} x1={cx + W * 0.22} y1={cy - RE + gap + W * 0.02} x2={cx + W * 0.2} y2={H * (v ? 0.68 : 0.78)} label="Geminid dust trail" sub="drifting outward" />
      <HighlightTag from={F.stronger - 8} x={W / 2} y={H * (v ? 0.78 : 0.86)} text="STILL GETTING STRONGER" />
    </AbsoluteFill>
  );
};
// The last line plays over NASA's all-sky photo again: every streak in it is one grain burning up.
const Streaks: React.FC = () => <Photo src={ALLSKY} aspect={4 / 3} a={F.streak - X} b={F.end + 40} z0={1.25} z1={1.05} x0={0.55} x1={0.48} filter="contrast(1.2) brightness(1.2)" />;
const NEOWISE = "img/geminids/neowise-lone-pine-2020.jpg"; // 3356×2237; comet near x 0.37, y 0.12
// The comet's head sits at about (0.366, 0.145) of the photo, its tail running up and to the left.
// The shot opens on the whole sky and treeline, then pushes in about 2.6x onto the comet.
const COMET_AT: [number, number] = [0.366, 0.145]; // the head
const Comet: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const z = 1 + 1.6 * inOut(ramp(f, F.most - X, F.comets + 10));
  // 9:16: a crop 0.2025 x 0.54 of the photo fills the screen at the start.
  const c: Crop = v ? { x0: 0.257, y0: 0, x1: 0.4595, y1: 0.54 } : { x0: 0.12, y0: 0, x1: 0.84, y1: 0.72 };
  const box = { l: 0, t: 0, w: W };
  const L = cropLayout(3356 / 2237, c, box, COMET_AT, z);
  const [cx, cy] = L.pt(COMET_AT[0] - 0.0035, COMET_AT[1] - 0.006); // on the tail, so the head stays visible
  return (
    <>
      <CropPhoto src={NEOWISE} L={L} box={box} filter="contrast(1.3) brightness(1.45) saturate(1.2)" />
      <Leader from={F.comets} x1={cx} y1={cy} x2={cx + W * 0.14} y2={cy + H * 0.14} label="A comet" sub="NEOWISE, July 2020" />
      <Fine text="Photo: NASA/Lauren Hughes" />
    </>
  );
};

// Space shots: one camera path per shot, fed to SpaceScene.
const Trail: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const k = inOut(ramp(f, F.when - X, F.yet));
  const pos = mix3([0, 520, 260], [COMET_CROSS[0] * 1.9, 70, COMET_CROSS[2] * 1.9 + 60], k);
  const look = mix3([0, 0, 40], COMET_CROSS, k);
  const ea = Math.atan2(COMET_CROSS[2], COMET_CROSS[0]);
  const yrs = (f - F.shooting) / fps / 365; // Earth creeps along its orbit
  const earth: V3 = [Math.cos(ea + yrs * 40) * AU, 0, Math.sin(ea + yrs * 40) * AU];
  const hit = interpolate(f, [F.shooting - 4, F.shooting + 6, F.shooting + 40], [0, 1, 0.4], clamp);
  const fov = v ? 52 : 38;
  const [ex, ey] = toScreen(W, H, pos, look, fov, earth);
  return (
    <>
      <SpaceScene W={W} H={H} pos={pos} look={look} fov={fov} inner={0} comet={1} cometM={0.05 + 0.03 * ramp(f, F.when, F.yet)} earth={earth} hit={hit} />
      <Leader from={F.when + 6} x1={ex} y1={ey} x2={ex - W * 0.2} y2={ey + H * 0.12} label="Earth" />
      <Leader from={F.when + 14} x1={ex + W * 0.06} y1={ey - H * 0.02} x2={ex + W * 0.2} y2={ey - H * 0.14} label="Comet dust trail" />
    </>
  );
};

const Found: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const k = inOut(ramp(f, F.then - X, F.small));
  const pos = mix3([-90, 330, 330], [60, 360, 180], k);
  const look: V3 = [20, 0, 20];
  const draw = ramp(f, F.rock, F.matched + 6);
  const stream = ramp(f, F.matched - 2, F.matched + 18);
  const M = 0.04 + ((f - F.y1983) / fps) * 0.01;
  const ph = phaethonAt(eccentric(M));
  const fov = v ? 50 : 36;
  const [px, py] = toScreen(W, H, pos, look, fov, ph);
  return (
    <>
      <SpaceScene W={W} H={H} pos={pos} look={look} fov={fov} phOrbit={draw} phE={eccentric(M)} stream={stream} earth={EARTH_CROSS} />
      <Leader from={F.rock} x1={px} y1={py} x2={px + W * 0.18} y2={py - H * 0.1} label="A rock" sub="found 1983" />
      <HighlightTag from={F.matched} x={W / 2} y={H * (v ? 0.74 : 0.84)} text="ITS ORBIT = THE GEMINIDS" />
    </>
  );
};

const ARECIBO = "img/geminids/phaethon-arecibo-2017.jpg"; // 1440×960, 2 panels of radar frames
// Nine of Arecibo's radar frames (3 x 3, top left of the published grid): the same rock as it turns.
const Radar: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const z = 1 + 0.06 * inOut(ramp(f, F.small - X, F.named));
  const c: Crop = { x0: 0.033, y0: 0.05, x1: 0.5, y1: 0.75 };
  const bw = v ? W * 0.94 : H * 0.62;
  const box = { l: (W - bw) / 2, t: v ? H * 0.22 : H * 0.2, w: bw };
  const L = cropLayout(1.5, c, box, [0.27, 0.4], z);
  return (
    <>
      <CropPhoto src={ARECIBO} L={L} box={box} frame filter="contrast(1.35) brightness(1.2) blur(0.6px)" />
      <HighlightTag from={F.five - 3} x={W / 2} y={box.t + L.h + H * 0.05} text="ABOUT 5 KM WIDE" />
      <Fine text="Phaethon by radar, 17 Dec 2017. Image: Arecibo Observatory/NASA/NSF" />
    </>
  );
};

// Blender (Cycles) renders of Phaethon, made by tools/blender/phaethon.py on the Mac: 9.5 s clips,
// 1080x1920. Each plays from the start of its shot; `rate` slows a clip that must cover a longer shot.
const BLENDER: boolean = false; // true once public/3d/geminids-*.mp4 are in the repo
const Blend: React.FC<{ id: string; from: number; rate?: number }> = ({ id, from, rate = 1 }) => {
  const { W, H, v } = useP();
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence from={from} layout="none">
        <OffthreadVideo src={staticFile(`3d/geminids-${id}.mp4`)} muted playbackRate={rate} style={{ position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: v ? "cover" : "contain" }} />
      </Sequence>
    </AbsoluteFill>
  );
};
const BlendShots: React.FC = () => {
  const { W, H, v } = useP();
  const y = H * (v ? 0.74 : 0.84);
  return (
    <>
      <Shot a={F.named - X} b={F.lives - X}><Blend id="A" from={F.named - X} /></Shot>
      <Shot a={F.surface - X} b={F.suspected - X}><Blend id="B" from={F.surface - X} /></Shot>
      <Shot a={F.suspected - X} b={F.spacecraft - X}><Blend id="C" from={F.suspected - X} /></Shot>
      <Shot a={F.spacecraft - X} b={F.y2023 - X}><Blend id="D1" from={F.spacecraft - X} /></Shot>
      <Shot a={F.y2023 - X} b={F.parker - X}><Blend id="D2" from={F.y2023 - X} /></Shot>
      <Shot a={F.some - X} b={F.japanese - X}><Blend id="E" from={F.some - X} rate={0.9} /></Shot>
      <Shot a={F.japanese - X} b={F.until - X}><Blend id="F" from={F.japanese - X} /></Shot>
      <HighlightTag from={F.seven - 2} to={F.suspected - X} x={W / 2} y={y} text="ABOUT 700 °C" />
      <HighlightTag from={F.sodium} to={F.parker - X} x={W / 2} y={y} text="NOT DUST: SODIUM GAS" />
      <HighlightTag from={F.thousand - 2} to={F.broke - X} x={W / 2} y={y} text="600–2,000 YEARS AGO?" />
      <HighlightTag from={F.destiny} to={F.until - X} x={W / 2} y={y} text="DESTINY+: JAXA, PLANNED" />
    </>
  );
};
const Myth: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const t = (f - F.named) / fps;
  const k = inOut(ramp(f, F.named - X, F.lives));
  return <RockScene W={W} H={H} t={t} pos={mix3([0.8, 0.6, 7.2], [0.3, 0.4, 5.6], k)} look={mix3([-0.3, 0, 0], [-0.2, 0.1, 0], k)} fov={46} heat={0.15 * k} sunAt={[55, 12, -8]} />;
};

const Orbit: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const k = inOut(ramp(f, F.lives - X, F.surface));
  const pos = mix3([0, 560, 40], [0, 175, 40], k);
  const look: V3 = mix3([30, 0, 0], [0, 0, 0], k);
  // Phaethon falls in from near Earth's orbit and whips around the Sun.
  const M = interpolate(f, [F.every, F.surface], [0.9, 1.02], clamp);
  const E = eccentric(((M % 1) + 1) % 1);
  const yrs = (f - F.lives) / fps / 30;
  const mer = planetAt("mercury", yrs, 1.2);
  const fov = v ? 58 : 40;
  const [mx, my] = toScreen(W, H, pos, look, fov, mer);
  const [qx, qy] = toScreen(W, H, pos, look, fov, phaethonAt(0));
  return (
    <>
      <SpaceScene W={W} H={H} pos={pos} look={look} fov={fov} phOrbit={1} phE={E} stream={0.4} mercury={mer} venus={planetAt("venus", yrs, 2.4)} earth={planetAt("earth", yrs, 0.4)} />
      <Leader from={F.mercury - 4} x1={mx} y1={my} x2={mx - W * 0.18} y2={my - H * 0.1} label="Mercury" sub="0.4 AU from the Sun" />
      <Leader from={F.mercury + 10} x1={qx} y1={qy} x2={qx + W * 0.16} y2={qy + H * 0.12} label="Phaethon" sub="0.14 AU" />
      <HighlightTag from={F.every} x={W / 2} y={H * (v ? 0.76 : 0.86)} text="EVERY 1.4 YEARS" />
    </>
  );
};

const Heat: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.named) / fps;
  const heat = inOut(ramp(f, F.surface, F.seven + 10));
  return (
    <>
      <RockScene W={W} H={H} t={t} pos={[-0.6, 0.4, 8.6 - 0.8 * heat]} look={[0.2, 0, 0]} fov={40} heat={heat} sunAt={[55, 10, -4]} />
      <HighlightTag from={F.seven - 2} x={W / 2} y={H * (v ? 0.74 : 0.84)} text="ABOUT 700 °C" />
    </>
  );
};

const Cracks: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const t = (f - F.named) / fps;
  const c = inOut(ramp(f, F.cracking - 4, F.cracking + 14));
  const d = ramp(f, F.shedding - 4, F.shedding + 20);
  return <RockScene W={W} H={H} t={t} pos={[-1.6, 1, 7.6]} look={[-0.4, 0, 0]} fov={42} heat={0.75} cracks={c} dust={d * 0.6} sunAt={[55, 12, -6]} />;
};

const TailShot: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const t = (f - F.named) / fps;
  const k = inOut(ramp(f, F.spacecraft - X, F.y2023));
  return <RockScene W={W} H={H} t={t} pos={mix3([1, 1.6, 8], [-0.5, 2.2, 11], k)} look={[-2, 0, 0]} fov={46} heat={0.6} cracks={0.4} dust={1} />;
};

const Sodium: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.named) / fps;
  const s = inOut(ramp(f, F.sodium - 10, F.sodium + 12));
  return (
    <>
      <RockScene W={W} H={H} t={t} pos={[-0.5, 2.2, 11]} look={[-2, 0, 0]} fov={46} heat={0.6} dust={1 - s} sodium={s} />
      <HighlightTag from={F.sodium} x={W / 2} y={H * (v ? 0.74 : 0.84)} text="NOT DUST: SODIUM GAS" />
    </>
  );
};

const WISPR = "img/geminids/parker-wispr-phaethon-trail-2018.jpg"; // 1392×729
// NASA's two red arrows point to the two ends of the faint trail (NASA's own image description), at
// about (0.413, 0.482) and (0.581, 0.793) of the picture. The trail itself is too faint to see at
// phone size, so a dashed yellow line traces it between the arrow tips.
const TRAIL_A: [number, number] = [0.413, 0.482];
const TRAIL_B: [number, number] = [0.581, 0.793];
const Parker: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const z = 1 + 0.08 * inOut(ramp(f, F.parker - X, F.where));
  const c: Crop = v ? { x0: 0.3, y0: 0.3, x1: 0.7, y1: 0.86 } : { x0: 0.0, y0: 0.0, x1: 1, y1: 1 };
  const bw = v ? W : H * 1.5;
  const box = { l: (W - bw) / 2, t: v ? H * 0.23 : H * 0.12, w: bw };
  const L = cropLayout(1392 / 729, c, box, [0.5, 0.62], z);
  const [ax, ay] = L.pt(...TRAIL_A);
  const [bx, by] = L.pt(...TRAIL_B);
  const draw = interpolate(f, [F.photographed, F.photographed + 24], [0, 1], { ...clamp, easing: Easing.inOut(Easing.cubic) });
  const len = Math.hypot(bx - ax, by - ay);
  const mx = ax + (bx - ax) * 0.55;
  const my = ay + (by - ay) * 0.55;
  return (
    <>
      <CropPhoto src={WISPR} L={L} box={box} frame={!v} filter="contrast(1.4) brightness(1.15)" />
      <svg width={W} height={H} style={{ position: "absolute", left: 0, top: 0 }}>
        <line x1={ax} y1={ay} x2={ax + (bx - ax) * draw} y2={ay + (by - ay) * draw} stroke={COLOR.highlight} strokeWidth={v ? 9 : 7} strokeDasharray={`${len / 9} ${len / 18}`} strokeLinecap="round" style={{ filter: "drop-shadow(0 0 10px rgba(0,0,0,0.9))" }} />
      </svg>
      <Leader from={F.photographed + 20} x1={mx} y1={my} x2={mx - W * 0.2} y2={box.t + L.h + H * 0.07} label="Geminid dust trail" sub="Parker Solar Probe, Nov 2018" />
      <HighlightTag from={F.far - 2} x={W / 2} y={box.t + L.h + H * 0.17} text="MORE THAN PHAETHON SHEDS" />
      <Fine text="Image: NASA/NRL/Parker Solar Probe (B. Gallagher, K. Battams)" />
    </>
  );
};

const Where: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.where - X, F.some));
  const pos = mix3([EARTH_CROSS[0] * 1.6, 40, EARTH_CROSS[2] * 1.6], [-200, 260, 300], k);
  return <SpaceScene W={W} H={H} pos={pos} look={[0, 0, 0]} fov={v ? 56 : 40} phOrbit={1} phE={eccentric(0.3)} stream={1} earth={EARTH_CROSS} />;
};

const Breakup: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.named) / fps;
  const b = inOut(ramp(f, F.breakup - 4, F.broke - 4)) * 0.75;
  const k = inOut(ramp(f, F.some - X, F.japanese));
  return (
    <>
      <RockScene W={W} H={H} t={t} pos={mix3([0, 1, 6.5], [1.5, 2.5, 11], k)} look={[0, 0, 0]} fov={44} heat={0.2} breakup={b} />
      <HighlightTag from={F.thousand - 2} to={F.broke - X} x={W / 2} y={H * (v ? 0.74 : 0.84)} text="600–2,000 YEARS AGO?" />
    </>
  );
};

const Unknown: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const t = (f - F.named) / fps;
  const b = 0.75 + 0.1 * ramp(f, F.broke, F.japanese);
  return <RockScene W={W} H={H} t={t} pos={[1.5, 2.5, 11]} look={[0, 0, 0]} fov={44} heat={0.1} breakup={b} />;
};

const Flyby: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const t = (f - F.named) / fps;
  const k = ramp(f, F.japanese - X, F.until + X);
  const probe: V3 = [-6 + 10 * k, 1.4, 2.4 - 0.6 * k];
  return (
    <>
      <RockScene W={W} H={H} t={t} pos={[-1.5, 0.8, 7]} look={mix3([-2, 0.6, 1], [2, 0.6, 1], k)} fov={44} heat={0.3} probe={probe} />
      <Leader from={F.destiny} x1={toScreen(W, H, [-1.5, 0.8, 7], mix3([-2, 0.6, 1], [2, 0.6, 1], k), 44, probe)[0]} y1={toScreen(W, H, [-1.5, 0.8, 7], mix3([-2, 0.6, 1], [2, 0.6, 1], k), 44, probe)[1]} x2={W * 0.5} y2={H * 0.66} label="DESTINY+" sub="JAXA, planned" />
    </>
  );
};

// How to watch, one tip per tag, over real footage of the Geminids: ESO's time-lapse of the 2012
// shower over the Paranal Observatory domes in Chile (ESO/G. Lombardi, CC BY 4.0), at its own speed.
// The 1280x720 clip is shown about 1.5x in a band under the headline, with a blurred copy behind it,
// so the stars stay sharp instead of being blown up to fill a 9:16 screen.
const ESO = "video/geminids/eso-geminids-paranal-2012.mp4";
const Tips: React.FC = () => {
  const { W, H, v } = useP();
  const f = useCurrentFrame();
  const a = F.until - X;
  const bh = v ? H * 0.56 : H;
  const bw = (bh * 1280) / 720;
  const top = v ? H * 0.2 : 0;
  const push = 1 + 0.06 * ramp(f, a, F.streak);
  const y = v ? top + bh + H * 0.06 : H * 0.8;
  const place = interpolate(f, [a + 6, a + 14, F.anywhere - 14, F.anywhere - 6], [0, 1, 1, 0], clamp);
  return (
    <AbsoluteFill style={{ background: "#05070d" }}>
      <Sequence from={a} layout="none">
        <OffthreadVideo src={staticFile(ESO)} muted style={{ position: "absolute", inset: -80, width: W + 160, height: H + 160, objectFit: "cover", filter: "blur(40px) brightness(0.4)" }} />
        <div style={{ position: "absolute", left: (W - bw) / 2, top, width: bw, height: bh, overflow: "hidden" }}>
          <OffthreadVideo src={staticFile(ESO)} muted style={{ width: "100%", height: "100%", scale: `${push}`, filter: "brightness(1.15) contrast(1.1)" }} />
        </div>
      </Sequence>
      <div style={{ position: "absolute", left: 0, right: 0, top: top + bh - (v ? 70 : 90), textAlign: "center", opacity: place, color: COLOR.white, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 34 : 30, letterSpacing: 1, textShadow: "0 2px 10px rgba(0,0,0,0.9)" }}>
        REAL FOOTAGE: GEMINIDS 2012, CHILE
      </div>
      <HighlightTag from={F.anywhere - 8} to={F.night - 8} x={W / 2} y={y} text="ALMOST ANYWHERE ON EARTH" />
      <HighlightTag from={F.night - 2} to={F.ten2 - 10} x={W / 2} y={y} text="NIGHT OF DEC 13" />
      <HighlightTag from={F.ten2 - 2} to={F.city - 10} x={W / 2} y={y} text="AFTER ~10 PM" />
      <HighlightTag from={F.city - 2} to={F.lie - 10} x={W / 2} y={y} text="FAR FROM CITY LIGHTS" />
      <HighlightTag from={F.half - 2} to={F.thin - 10} x={W / 2} y={y} text="30 MIN FOR YOUR EYES" />
      <HighlightTag from={F.thin} to={F.dawn - 16} x={W / 2} y={y} text="THIN MOON SETS EARLY" />
      <HighlightTag from={F.dawn - 2} to={F.streak - X} x={W / 2} y={y} text="UNTIL DAWN" />
    </AbsoluteFill>
  );
};

void CROSS_E;

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.under - X}><Hook /></Shot>
    <Shot a={F.under - X} b={F.called - X}><AllSky /></Shot>
    <Shot a={F.called - X} b={F.most - X}><Name /></Shot>
    <Shot a={F.most - X} b={F.when - X}><Comet /></Shot>
    <Shot a={F.when - X} b={F.yet - X}><Trail /></Shot>
    <Shot a={F.yet - X} b={F.why - X}><Early /></Shot>
    <Shot a={F.why - X} b={F.then - X}><Drift /></Shot>
    <Shot a={F.then - X} b={F.small - X}><Found /></Shot>
    <Shot a={F.small - X} b={F.named - X}><Radar /></Shot>
    <Shot a={F.lives - X} b={F.surface - X}><Orbit /></Shot>
    <Shot a={F.parker - X} b={F.where - X}><Parker /></Shot>
    <Shot a={F.where - X} b={F.some - X}><Where /></Shot>
    {BLENDER ? <BlendShots /> : (
      <>
        <Shot a={F.named - X} b={F.lives - X}><Myth /></Shot>
        <Shot a={F.surface - X} b={F.suspected - X}><Heat /></Shot>
        <Shot a={F.suspected - X} b={F.spacecraft - X}><Cracks /></Shot>
        <Shot a={F.spacecraft - X} b={F.y2023 - X}><TailShot /></Shot>
        <Shot a={F.y2023 - X} b={F.parker - X}><Sodium /></Shot>
        <Shot a={F.some - X} b={F.broke - X}><Breakup /></Shot>
        <Shot a={F.broke - X} b={F.japanese - X}><Unknown /></Shot>
        <Shot a={F.japanese - X} b={F.until - X}><Flyby /></Shot>
      </>
    )}
    <Shot a={F.until - X} b={F.streak - X}><Tips /></Shot>
    <Shot a={F.streak - X} b={F.end + 40}><Streaks /></Shot>

    <FollowCard from={FOLLOW} />
    <HeadlineBox line1="Geminids 2026" line2="Still a mystery" from={0} to={F.under - X} />
    <HeadlineBox line1="Peak: Dec 13–14" line2="up to 150 an hour" from={F.under - X} to={F.called - X} />
    <HeadlineBox line1="Why “Geminids”?" line2="From Gemini" from={F.called - X} to={F.most - X} />
    <HeadlineBox line1="Most showers:" line2="comet dust" from={F.most - X} to={F.yet - X} />
    <HeadlineBox line1="First seen" line2="mid-1800s" from={F.yet - X} to={F.why - X} />
    <HeadlineBox line1="Still growing:" line2="trail is drifting" from={F.why - X} to={F.then - X} />
    <HeadlineBox line1="1983:" line2="no comet tail" from={F.then - X} to={F.small - X} />
    <HeadlineBox line1="Phaethon" line2="a small asteroid" from={F.small - X} to={F.named - X} />
    <HeadlineBox line1="Named after" line2="a Greek myth" from={F.named - X} to={F.lives - X} />
    <HeadlineBox line1="Closer to the Sun" line2="than Mercury" from={F.lives - X} to={F.surface - X} />
    <HeadlineBox line1="At its closest" line2="baking hot" from={F.surface - X} to={F.suspected - X} />
    <HeadlineBox line1="The old idea:" line2="heat cracks it" from={F.suspected - X} to={F.y2023 - X} />
    <HeadlineBox line1="2023:" line2="the tail is gas" from={F.y2023 - X} to={F.parker - X} />
    <HeadlineBox line1="Parker probe" line2="sees the trail" from={F.parker - X} to={F.where - X} />
    <HeadlineBox line1="So much dust" line2="from where?" from={F.where - X} to={F.some - X} />
    <HeadlineBox line1="One idea:" line2="a breakup" from={F.some - X} to={F.broke - X} />
    <HeadlineBox line1="What broke it?" line2="Nobody knows" from={F.broke - X} to={F.japanese - X} />
    <HeadlineBox line1="DESTINY+" line2="planned flyby" from={F.japanese - X} to={F.until - X} />
    <HeadlineBox line1="Geminids 2026" line2="how to watch" from={F.until - X} to={F.streak - X} />
    <HeadlineBox line1="Every streak:" line2="a grain of dust" from={F.streak - X} to={FOLLOW} />
  </AbsoluteFill>
);

export const geminids: Short = {
  slug: "geminids",
  title: "Geminids 2026: the meteor shower nobody can fully explain",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "space",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.2 },
    { at: F.hundred, name: "pop", volume: 0.18 },
    { at: F.shooting, name: "whoosh", volume: 0.18 },
    { at: F.wasnt, name: "thud", volume: 0.22 },
    { at: F.dives, name: "whoosh", volume: 0.22 },
    { at: F.seven, name: "rumble", volume: 0.2 },
    { at: F.sodium, name: "pop", volume: 0.2 },
    { at: F.far, name: "thud", volume: 0.22 },
    { at: F.breakup, name: "rumble", volume: 0.3 },
    { at: F.destiny, name: "whoosh", volume: 0.18 },
  ],
};
