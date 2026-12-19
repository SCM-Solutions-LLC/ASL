import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HighlightTag } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/newgrange-solstice.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";
import { BEAM_END_3200BC, BEAM_END_TODAY, C10, CH_FLOOR, SLOT, TombScene, floorY, toScreen, type TombProps, type V3 } from "./three";

// Newgrange: the tomb only the solstice sun can enter. The idea (B3): a story told in order, one
// person in one place: O'Kelly goes in on the solstice of 1967 to test an old idea, finds a strange
// slot over the door, and in 1969 times the sunrise to the minute (8:54, 8:58, 9:15 GMT, 17 minutes).
// Every shot is the same 3D model of the tomb (three.tsx, built from the published dimensions),
// seen from outside, cut open along the passage, and from inside the chamber, so the viewer always
// knows where the light is. Photography is not allowed inside (HI), and the 3200 BC beam can only be
// drawn. Flat diagrams carry the numbers (the dates, the sunrise moving south, 12 of 37 mornings).
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- newgrange-solstice`), script and
// SOURCES in script/newgrange-solstice.txt, fact-checked in factcheck/newgrange-solstice.json.
// No burned-in captions (E5), no headline boxes or white text labels (owner, 14 Dec): yellow tags only.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  solstice: at("solstice", 0),
  archaeologist: at("archaeologist"),
  test: at("test"),
  inside: at("inside", 0),
  called: at("called"),
  newgrange: at("newgrange"),
  built: at("built", 0),
  centuries: at("centuries"),
  pyramid: at("pyramid"),
  local: at("local", 0),
  spiral: at("spiral", 0),
  sounds: at("sounds"),
  passage: at("passage", 0),
  climbs: at("climbs"),
  dig: at("dig"),
  strange: at("strange"),
  slot: at("slot", 0),
  two: at("two"),
  y1969: at("1969"),
  timed: at("timed"),
  t854: at("854"),
  horizon: at("horizon"),
  four: at("four"),
  pencil: at("pencil"),
  shone: at("shone"),
  floor: at("floor"),
  widened: at("widened"),
  whole: at("whole"),
  t915: at("915"),
  gone: at("gone"),
  seventeen: at("seventeen"),
  doesnt: at("doesn't"),
  doorway: at("doorway"),
  comes: at("comes"),
  height: at("height"),
  works: at("works"),
  farthest: at("farthest"),
  half: at("half"),
  cant: at("can't"),
  new: at("new"),
  tilt: at("tilt"),
  very: at("very"),
  today: at("today"),
  brightest: at("brightest"),
  clouds: at("clouds"),
  y2020: at("2020"),
  twelve: at("twelve"),
  lottery: at("lottery"),
  entries: at("entries"),
  why: at("why"),
  shortest: at("shortest"),
  end: edit.duration,
};
const FOLLOW = edit.voEnd + 18; // the card comes up as the closing question ends; nothing is spoken over it
const X = 8; // shot transition, frames

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const mix3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.05 - 0.05 * i) * (1 + 0.06 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.6 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />;

// A yellow dot on the subject, a thin white line, and a yellow tag at its end (no white text labels).
const Pointer: React.FC<{ from: number; to?: number; p: [number, number]; q: [number, number]; text: string }> = ({ from, to = Infinity, p, q, text }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const dot = interpolate(f, [from, from + 5], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.out(Easing.back(2)) });
  const draw = ease(ramp(f, from + 5, from + 15));
  const gone = Number.isFinite(to) ? 1 - ramp(f, to, to + 6) : 1;
  if (f < from) return null;
  return (
    <AbsoluteFill style={{ opacity: gone }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={p[0]} y1={p[1]} x2={lerp(p[0], q[0], draw)} y2={lerp(p[1], q[1], draw)} stroke={COLOR.white} strokeWidth={6} strokeLinecap="round" style={{ filter: "drop-shadow(0 1px 4px rgba(0,0,0,0.8))" }} />
        <circle cx={p[0]} cy={p[1]} r={14 * dot} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
      </svg>
      <HighlightTag from={from + 13} x={q[0]} y={q[1]} text={text} />
    </AbsoluteFill>
  );
};

// The clock chip, top left: the time O'Kelly wrote down.
const Clock: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  if (f < from || f > to + 8) return null;
  const k = spring({ frame: f - from, fps, config: { damping: 14, mass: 0.6 } });
  const o = 1 - ramp(f, to, to + 8);
  return (
    <div style={{ position: "absolute", left: v ? W * 0.07 : W * 0.04, top: v ? H * 0.17 : H * 0.08, background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 104 : 76, lineHeight: 1, padding: v ? "12px 28px" : "8px 20px", letterSpacing: "-0.02em", boxShadow: "0 16px 44px rgba(0,0,0,0.55)", opacity: Math.min(1, k * 1.5) * o, scale: `${0.6 + 0.4 * Math.min(1.1, k)}`, transformOrigin: "0% 0%" }}>
      {text}
    </div>
  );
};

// ---------------------------------------------------------------- 3D shots

type Cam = { pos: V3; look: V3; fov: number };
// Camera moves are written for 9:16; 16:9 widens the lens a little less and backs off.
const camAt = (a: Cam, b: Cam, k: number, v: boolean): Cam => {
  const c = { pos: mix3(a.pos, b.pos, k), look: mix3(a.look, b.look, k), fov: lerp(a.fov, b.fov, k) };
  return v ? c : { ...c, fov: c.fov * 0.62 };
};

const Tomb3D: React.FC<{ cam: Cam } & Omit<TombProps, "W" | "H" | "pos" | "look" | "fov">> = ({ cam, ...rest }) => {
  const { W, H } = useP();
  return <TombScene W={W} H={H} pos={cam.pos} look={cam.look} fov={cam.fov} {...rest} />;
};


// 1. Hook: outside, before dawn, on the winter solstice of 1967. Slow push to the dark doorway.
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, 0, F.called));
  const cam = camAt({ pos: [-34, 4.2, 14], look: [0, 3.0, 0], fov: 44 }, { pos: [-11, 2.4, 3.2], look: [-1, 1.8, 0], fov: 40 }, k, v);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={-5.5} torch={0} exposure={1.5} />
      <Vignette k={0.55} />
      <HighlightTag from={F.solstice - 4} x={W / 2} y={H * (v ? 0.78 : 0.84)} text="WINTER SOLSTICE, 1967" />
    </>
  );
};

// 2. The tomb from the air: the mound, the white wall, the entrance.
const Aerial: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.called - X, F.centuries));
  const ang = lerp(-2.4, -1.75, k);
  const r = lerp(95, 80, k);
  const cam = camAt({ pos: [36 + Math.cos(ang) * r, lerp(58, 46, k), Math.sin(ang) * r], look: [30, 0, 0], fov: 46 }, { pos: [36 + Math.cos(ang) * r, lerp(58, 46, k), Math.sin(ang) * r], look: [30, 0, 0], fov: 46 }, 0, v);
  const ent = toScreen(W, H, cam.pos, cam.look, cam.fov, [-1, 2, 0]);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={6} />
      <Vignette k={0.4} />
      <Pointer from={F.newgrange - 2} p={ent} q={[W * 0.5, H * (v ? 0.25 : 0.2)]} text="NEWGRANGE, IRELAND" />
      <HighlightTag from={F.built} x={W / 2} y={H * (v ? 0.8 : 0.86)} text="BUILT c. 3200 BC" />
    </>
  );
};

// 3. Timeline: Newgrange, then Egypt's first pyramid about five centuries later.
const Timeline: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const y = H * 0.52;
  const x0 = W * 0.08;
  const x1 = W * 0.92;
  const X0 = -3400;
  const X1 = -2400;
  const px = (yr: number) => x0 + ((yr - X0) / (X1 - X0)) * (x1 - x0);
  const draw = ease(ramp(f, F.centuries - X, F.centuries + 14));
  const a = ease(ramp(f, F.centuries - 2, F.centuries + 10));
  const b = ease(ramp(f, F.pyramid - 6, F.pyramid + 8));
  const ticks = [-3400, -3200, -3000, -2800, -2600, -2400];
  return (
    <AbsoluteFill style={{ background: COLOR.night }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={x0} y1={y} x2={lerp(x0, x1, draw)} y2={y} stroke={COLOR.white} strokeWidth={6} />
        {ticks.map((t) => (
          <g key={t} opacity={draw}>
            <line x1={px(t)} y1={y - 14} x2={px(t)} y2={y + 14} stroke={COLOR.white} strokeWidth={4} />
            <text x={px(t)} y={y + 64} fill="#cfd6e6" fontFamily={CAPTION} fontWeight={800} fontSize={v ? 34 : 28} textAnchor="middle">{`${-t} BC`}</text>
          </g>
        ))}
        <circle cx={px(-3200)} cy={y} r={22 * a} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={4} />
        <circle cx={px(-2650)} cy={y} r={22 * b} fill={COLOR.red} stroke={COLOR.ink} strokeWidth={4} />
        <line x1={px(-3200)} y1={y - 30} x2={px(-3200)} y2={y - 30 - 160 * a} stroke={COLOR.white} strokeWidth={5} />
        <line x1={px(-2650)} y1={y + 30} x2={px(-2650)} y2={y + 30 + 200 * b} stroke={COLOR.white} strokeWidth={5} />
        {/* a small stepped pyramid for Egypt's first pyramid (Djoser's Step Pyramid) */}
        <g opacity={b} transform={`translate(${px(-2650)}, ${y + 330})`}>
          {[0, 1, 2, 3, 4, 5].map((i) => (
            <rect key={i} x={-(120 - i * 18)} y={-i * 28} width={(120 - i * 18) * 2} height={28} fill="#d8b878" stroke="#5a4520" strokeWidth={2} />
          ))}
        </g>
        {/* a small mound for Newgrange */}
        <g opacity={a} transform={`translate(${px(-3200)}, ${y - 250})`}>
          <path d="M -130 0 Q 0 -110 130 0 Z" fill="#4f6b33" stroke="#22301a" strokeWidth={3} />
          <rect x={-60} y={-22} width={120} height={22} fill="#eceee9" />
          <rect x={-10} y={-20} width={20} height={20} fill="#111" />
        </g>
      </svg>
      <HighlightTag from={F.centuries} x={Math.max(W * 0.3, px(-3200))} y={y - 430} text="BUILT c. 3200 BC" />
      <HighlightTag from={F.pyramid - 4} x={Math.min(W * 0.62, px(-2650))} y={y + 420} text="EGYPT'S FIRST PYRAMID c. 2650 BC" />
    </AbsoluteFill>
  );
};

// 4. The local story: deep inside, a spiral carving on a stone in the end recess (C10), barely lit.
const Carving: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.local - X, F.sounds));
  const cam = camAt({ pos: [23.0, CH_FLOOR + 1.3, -0.9], look: [C10[0], C10[1], C10[2]], fov: 52 }, { pos: [24.6, CH_FLOOR + 1.05, -0.35], look: [C10[0], C10[1] - 0.05, C10[2]], fov: 44 }, k, v);
  const c = toScreen(W, H, cam.pos, cam.look, cam.fov, C10);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={-6} torch={0.9} c10Glow={0.6 + 0.4 * ramp(f, F.spiral - 6, F.spiral + 10)} exposure={1.2} />
      <Vignette k={0.6} />
      <Pointer from={F.spiral - 2} p={[c[0] + (v ? 0 : 0), c[1]]} q={[W * 0.5, H * (v ? 0.76 : 0.82)]} text="SPIRAL CARVING" />
    </>
  );
};

// 5. Cut open along the passage: 19 m, climbing from the door to the chamber. The camera tracks
// along the cut from the entrance to the chamber while the yellow line draws (screen right = door).
const Section: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const back = inOut(ramp(f, F.sounds - X, F.passage));
  const draw = ease(ramp(f, F.passage, F.climbs + 10));
  const x = lerp(-1, 21, draw);
  const cam0: Cam = { pos: [x, lerp(9, 4.2, back), lerp(-44, -21, back)], look: [x, lerp(3.5, 2.2, back) + floorY(Math.max(0, x)) * 0.6, 0], fov: 44 };
  const cam = camAt(cam0, cam0, 0, v);
  const a = toScreen(W, H, cam.pos, cam.look, cam.fov, [0.5, floorY(0.5) + 0.15, 0]);
  const tip = Math.min(18.5, lerp(0.5, 18.5, draw));
  const b = toScreen(W, H, cam.pos, cam.look, cam.fov, [tip, floorY(tip) + 0.15, 0]);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={-4} cut torch={0} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={a[0]} y1={a[1]} x2={b[0]} y2={b[1]} stroke={COLOR.highlight} strokeWidth={10} strokeLinecap="round" opacity={ramp(f, F.passage, F.passage + 4)} />
        <circle cx={b[0]} cy={b[1]} r={14} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} opacity={ramp(f, F.passage, F.passage + 4)} />
      </svg>
      <HighlightTag from={F.passage + 4} x={W * 0.5} y={H * (v ? 0.7 : 0.82)} text="PASSAGE 19 m, CLIMBING" />
    </>
  );
};

// 6. The slot over the door: close on the front, the roof-box outlined.
const RoofBox: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.dig - X, F.two));
  const cam = camAt({ pos: [-14, 3.2, 4.5], look: [-1, 1.7, 0], fov: 40 }, { pos: [-6.2, 2.5, 1.4], look: [-0.8, 2.0, 0], fov: 36 }, k, v);
  const s = toScreen(W, H, cam.pos, cam.look, cam.fov, [SLOT[0] - 0.5, SLOT[1], 0]);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={-2.5} slotGlow={0.15 * ramp(f, F.slot - 4, F.slot + 8)} />
      <Vignette k={0.45} />
      <Pointer from={F.slot - 4} p={s} q={[W * 0.5, H * (v ? 0.3 : 0.22)]} text="ROOF-BOX" />
    </>
  );
};

// 7. 21 Dec 1969: back at the door before sunrise; then the sun's top edge clears the horizon (8:54).
const Sunrise: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.two - X, F.four));
  const alt = lerp(-2.2, 0.15, ease(ramp(f, F.t854 - 20, F.horizon + 10)));
  const cam = camAt({ pos: [-3.2, 2.1, 3.4], look: [-60, 1.2, -6], fov: 46 }, { pos: [-5.5, 1.8, 1.6], look: [-60, 2.2, 0], fov: 40 }, k, v);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={alt} />
      <Vignette k={0.5} />
      <HighlightTag from={F.y1969 - 6} x={W / 2} y={H * (v ? 0.78 : 0.84)} text="21 DEC 1969" />
    </>
  );
};

// 8. Four minutes later: the pencil of light through the slot, up the passage, onto the chamber floor.
// The cutaway camera rides along with the tip of the beam.
const BeamSide: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const grow = ease(ramp(f, F.pencil, F.floor + 6));
  const settle = inOut(ramp(f, F.floor + 6, F.widened));
  const x = lerp(-0.5, 22, grow);
  const cam0: Cam = { pos: [x, 4.6 + floorY(Math.max(0, x)), lerp(-19, -24, settle)], look: [x, 1.9 + floorY(Math.max(0, x)), 0], fov: 44 };
  const cam = camAt(cam0, cam0, 0, v);
  const s = toScreen(W, H, cam.pos, cam.look, cam.fov, SLOT);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={0.5} cut beam={grow} beamWidth={0.05} slotGlow={ramp(f, F.pencil - 4, F.pencil + 4)} chamberGlow={0.4 * ramp(f, F.floor, F.floor + 10)} exposure={1.15} />
      <Pointer from={F.shone - 4} to={F.shone + 30} p={s} q={[W * 0.5, H * (v ? 0.3 : 0.22)]} text="ROOF-BOX" />
    </>
  );
};

// 9. Inside: the beam widens and the chamber lights up; at 9:15 it narrows away.
const Chamber: React.FC<{ a: number; b: number; widen: [number, number]; shrink?: [number, number] }> = ({ a, b, widen, shrink }) => {
  const f = useCurrentFrame();
  const { v } = useP();
  const k = inOut(ramp(f, a, b));
  const cam = camAt({ pos: [26.1, CH_FLOOR + 1.9, -1.1], look: [17, CH_FLOOR + 0.5, 0.2], fov: 56 }, { pos: [25.6, CH_FLOOR + 1.5, -0.7], look: [15, CH_FLOOR + 0.9, 0], fov: 50 }, k, v);
  const w = ease(ramp(f, widen[0], widen[1]));
  const s = shrink ? 1 - ease(ramp(f, shrink[0], shrink[1])) : 1;
  return (
    <>
      <Tomb3D cam={cam} sunAlt={1.5} beam={1} beamWidth={w * s} beamFade={s} chamberGlow={(0.25 + 0.75 * w) * s} exposure={1.1} />
      <Vignette k={0.5} />
    </>
  );
};
const Widen: React.FC = () => <Chamber a={F.widened - X} b={F.t915} widen={[F.widened, F.whole + 20]} />;
const Gone: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      <Chamber a={F.t915 - X - 40} b={F.doesnt} widen={[0, 1]} shrink={[F.t915 - 10, F.gone + 6]} />
      <HighlightTag from={F.seventeen} x={W / 2} y={H * (v ? 0.62 : 0.7)} text="17 MINUTES" />
    </>
  );
};

// 10. Not through the doorway: the section at the entrance, the line from the sun through the door
// would hit the rising passage floor; the beam through the slot clears it.
const NotDoor: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.doesnt - X, F.works));
  const cam = camAt({ pos: [1.5, 3.4, -14], look: [2.5, 1.6, 0], fov: 42 }, { pos: [2.5, 2.8, -10], look: [3, 1.5, 0], fov: 42 }, k, v);
  const door0 = toScreen(W, H, cam.pos, cam.look, cam.fov, [-1.7, 0.9, 0]);
  const door1 = toScreen(W, H, cam.pos, cam.look, cam.fov, [6.5, floorY(6.5), 0]);
  const xk = ramp(f, F.doorway, F.doorway + 8);
  const s = toScreen(W, H, cam.pos, cam.look, cam.fov, SLOT);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={0.6} cut beam={ramp(f, F.comes - 4, F.comes + 20)} beamWidth={0.2} slotGlow={ramp(f, F.comes - 4, F.comes + 4)} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={door0[0]} y1={door0[1]} x2={lerp(door0[0], door1[0], xk)} y2={lerp(door0[1], door1[1], xk)} stroke={COLOR.red} strokeWidth={8} strokeDasharray="18 14" />
        <g opacity={ramp(f, F.doorway + 6, F.doorway + 12)} transform={`translate(${door1[0]}, ${door1[1]})`}>
          <line x1={-30} y1={-30} x2={30} y2={30} stroke={COLOR.red} strokeWidth={12} strokeLinecap="round" />
          <line x1={-30} y1={30} x2={30} y2={-30} stroke={COLOR.red} strokeWidth={12} strokeLinecap="round" />
        </g>
      </svg>
      <Pointer from={F.comes} p={s} q={[W * 0.5, H * (v ? 0.3 : 0.22)]} text="ROOF-BOX" />
    </>
  );
};

// 11. The sunrise point walks south along the horizon through December and stops at the solstice.
// A diagram of PB26's description (no dates or angles drawn: positions are schematic).
const HorizonDiagram: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const hy = H * 0.56;
  const t = ease(ramp(f, F.works - 6, F.farthest + 10));
  // positions slowing down as they near the turning point (a pendulum at the end of its swing)
  const N = 7;
  const xs = Array.from({ length: N }, (_, i) => {
    const u = i / (N - 1);
    return W * (0.14 + 0.62 * Math.sin((u * Math.PI) / 2));
  });
  const shown = t * (N - 1);
  const stop = xs[N - 1];
  const win = ramp(f, F.farthest, F.farthest + 10);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#0d1730 0%, #31456b 45%, #e59a5c 56%, #1c1a16 56.2%, #12110e 100%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <path d={`M0 ${hy} Q ${W * 0.2} ${hy - 40} ${W * 0.4} ${hy - 10} T ${W * 0.8} ${hy - 30} T ${W} ${hy}`} fill="#15140f" />
        {xs.map((x, i) =>
          i <= shown ? (
            <g key={i} opacity={i === Math.floor(shown) ? 1 : 0.35}>
              <circle cx={x} cy={hy - 26} r={30} fill={i === N - 1 && t >= 1 ? "#fff1c8" : "#ffcf7a"} />
            </g>
          ) : null,
        )}
        <line x1={xs[0]} y1={hy + 70} x2={lerp(xs[0], stop, t)} y2={hy + 70} stroke={COLOR.white} strokeWidth={6} />
        <polygon points={`${lerp(xs[0], stop, t) + 24},${hy + 70} ${lerp(xs[0], stop, t) - 4},${hy + 56} ${lerp(xs[0], stop, t) - 4},${hy + 84}`} fill={COLOR.white} />
        {/* the roof-box frames that one stopping point */}
        <rect x={stop - 120} y={hy - 110} width={240} height={150} fill="none" stroke={COLOR.highlight} strokeWidth={10} opacity={win} />
      </svg>
      <HighlightTag from={F.farthest} x={W / 2} y={H * (v ? 0.36 : 0.3)} text="SUNRISE: FARTHEST SOUTH" />
    </AbsoluteFill>
  );
};

// 12. Half right: seen from above the chamber (roof lifted), the patch of light on the floor stops
// short of the basin stone; the carving faces away from it.
const HalfRight: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.half - X, F.new));
  const cam = camAt({ pos: [22.4, CH_FLOOR + 3.4, -2.6], look: [25.0, CH_FLOOR + 0.3, 0.5], fov: 54 }, { pos: [23.0, CH_FLOOR + 2.8, -2.1], look: [25.2, CH_FLOOR + 0.4, 0.6], fov: 50 }, k, v);
  const c = toScreen(W, H, cam.pos, cam.look, cam.fov, C10);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={1.5} beam={1} beamWidth={0.8} chamberGlow={0.9} exposure={1.1} />
      <Vignette k={0.45} />
      <Pointer from={F.cant - 14} p={c} q={[W * 0.5, H * (v ? 0.25 : 0.18)]} text="SPIRAL CARVING" />
    </>
  );
};

// 13. 3200 BC vs today: the side section with two beams, the older one reaching the back.
const Ages: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.new - X, F.today));
  const cam = camAt({ pos: [21, 4.4, -13], look: [23.5, 2.4, 0], fov: 44 }, { pos: [22.5, 3.6, -9], look: [24.5, 2.1, 0], fov: 44 }, k, v);
  const anc = ramp(f, F.tilt, F.tilt + 14);
  const pA = toScreen(W, H, cam.pos, cam.look, cam.fov, [BEAM_END_3200BC, CH_FLOOR, 0]);
  const pT = toScreen(W, H, cam.pos, cam.look, cam.fov, [BEAM_END_TODAY, CH_FLOOR, 0]);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={1} cut beam={1} beamWidth={0.5} ancient={anc} chamberGlow={0.35} exposure={1.2} />
      <Pointer from={F.new} p={pT} q={[W * 0.3, H * (v ? 0.72 : 0.8)]} text="TODAY" />
      <Pointer from={F.very - 8} p={pA} q={[W * 0.7, H * (v ? 0.3 : 0.2)]} text="3200 BC" />
    </>
  );
};

// 14. Clouds: 37 mornings watched in winter 2020-21, a clear sunrise on 12 (a count, not a calendar).
const Weather: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const cols = v ? 6 : 10;
  const size = v ? W / 8.2 : W / 14;
  const gap = size * 0.22;
  const n = 37;
  const rows = Math.ceil(n / cols);
  const gw = cols * size + (cols - 1) * gap;
  const gh = rows * size + (rows - 1) * gap;
  const x0 = (W - gw) / 2;
  const y0 = H * 0.5 - gh / 2 + (v ? 60 : 30);
  const appear = ramp(f, F.y2020 - 10, F.twelve - 4);
  const lit = ramp(f, F.twelve - 6, F.twelve + 10);
  return (
    <AbsoluteFill style={{ background: "linear-gradient(#1b2433, #0c1018)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {Array.from({ length: n }, (_, i) => {
          const c = i % cols;
          const r = Math.floor(i / cols);
          const x = x0 + c * (size + gap);
          const y = y0 + r * (size + gap);
          const on = i / n < appear;
          const sunny = i < 12;
          const sk = sunny ? lit : 0;
          return on ? (
            <g key={i}>
              <rect x={x} y={y} width={size} height={size} rx={size * 0.16} fill={sunny && sk > 0 ? `rgba(249,210,60,${0.25 + 0.75 * sk})` : "#2b3442"} />
              {sunny && sk > 0 ? <circle cx={x + size / 2} cy={y + size / 2} r={size * 0.22 * sk} fill="#fff1c8" /> : <ellipse cx={x + size / 2} cy={y + size * 0.55} rx={size * 0.3} ry={size * 0.16} fill="#6b7686" />}
            </g>
          ) : null;
        })}
      </svg>
      <HighlightTag from={F.twelve - 4} x={W / 2} y={y0 - (v ? 110 : 80)} text="12 OF 37 MORNINGS" />
    </AbsoluteFill>
  );
};

// 15. The lottery: outside at dawn, the count running up.
const Lottery: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, F.lottery - X, F.why));
  const cam = camAt({ pos: [-40, 9, -26], look: [4, 3, 0], fov: 44 }, { pos: [-30, 6, -14], look: [2, 2.6, 0], fov: 42 }, k, v);
  const n = Math.round(34263 * ease(ramp(f, F.lottery, F.entries)));
  return (
    <>
      <Tomb3D cam={cam} sunAlt={2.5} />
      <Vignette k={0.45} />
      <div style={{ position: "absolute", left: 0, right: 0, top: H * (v ? 0.3 : 0.26), textAlign: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 190 : 140, color: COLOR.highlight, textShadow: "0 8px 30px rgba(0,0,0,0.9)", letterSpacing: "-0.03em", opacity: 1 - ramp(f, F.entries + 4, F.entries + 10) }}>
        {n.toLocaleString("en-US")}
      </div>
      <HighlightTag from={F.entries + 6} x={W / 2} y={H * (v ? 0.36 : 0.36)} text="34,263 LOTTERY ENTRIES (2026)" />
    </>
  );
};

// 16. The question: back inside, the beam on the floor, a slow push.
const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const { v } = useP();
  const k = inOut(ramp(f, F.why - X, F.end));
  const cam = camAt({ pos: [26.2, CH_FLOOR + 1.6, -0.9], look: [18, CH_FLOOR + 0.8, 0.1], fov: 54 }, { pos: [25.2, CH_FLOOR + 1.2, -0.5], look: [14, CH_FLOOR + 1.0, 0], fov: 44 }, k, v);
  return (
    <>
      <Tomb3D cam={cam} sunAlt={1.5} beam={1} beamWidth={0.7} chamberGlow={0.8} exposure={1.1} />
      <Vignette k={0.55} />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill style={{ background: "#000" }}>
    <Shot a={0} b={F.called - X}><Hook /></Shot>
    <Shot a={F.called - X} b={F.centuries - X}><Aerial /></Shot>
    <Shot a={F.centuries - X} b={F.local - X}><Timeline /></Shot>
    <Shot a={F.local - X} b={F.sounds - X}><Carving /></Shot>
    <Shot a={F.sounds - X} b={F.dig - X}><Section /></Shot>
    <Shot a={F.dig - X} b={F.two - X}><RoofBox /></Shot>
    <Shot a={F.two - X} b={F.four - X}><Sunrise /></Shot>
    <Shot a={F.four - X} b={F.widened - X}><BeamSide /></Shot>
    <Shot a={F.widened - X} b={F.t915 - X}><Widen /></Shot>
    <Shot a={F.t915 - X} b={F.doesnt - X}><Gone /></Shot>
    <Shot a={F.doesnt - X} b={F.works - X}><NotDoor /></Shot>
    <Shot a={F.works - X} b={F.half - X}><HorizonDiagram /></Shot>
    <Shot a={F.half - X} b={F.new - X}><HalfRight /></Shot>
    <Shot a={F.new - X} b={F.today - X}><Ages /></Shot>
    <Shot a={F.today - X} b={F.lottery - X}><Weather /></Shot>
    <Shot a={F.lottery - X} b={F.why - X}><Lottery /></Shot>
    <Shot a={F.why - X} b={F.end + 30}><Ask /></Shot>

    <Clock from={F.t854 - 2} to={F.four - X} text="8:54 GMT" />
    <Clock from={F.four} to={F.widened - X} text="8:58 GMT" />
    <Clock from={F.t915 - 2} to={F.doesnt - X} text="9:15 GMT" />
    <FollowCard from={FOLLOW} />
  </AbsoluteFill>
);

export const newgrangeSolstice: Short = {
  slug: "newgrange-solstice",
  title: "The tomb only the solstice sun can enter",
  edit,
  looks: [{ id: "Tomb", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "history",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.16 },
    { at: F.newgrange, name: "pop", volume: 0.16 },
    { at: F.pyramid, name: "pop", volume: 0.16 },
    { at: F.slot, name: "thud", volume: 0.2 },
    { at: F.t854, name: "pop", volume: 0.18 },
    { at: F.pencil, name: "whoosh", volume: 0.2 },
    { at: F.seventeen, name: "thud", volume: 0.22 },
    { at: F.farthest, name: "pop", volume: 0.16 },
    { at: F.tilt, name: "whoosh", volume: 0.16 },
    { at: F.twelve, name: "pop", volume: 0.18 },
    { at: F.why, name: "pop", volume: 0.18 },
  ],
};
