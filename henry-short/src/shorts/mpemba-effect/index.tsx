import React from "react";
import { AbsoluteFill, Easing, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER } from "../../fonts";
import alignment from "../../generated/mpemba-effect.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import { Earth, projector } from "../tunguska/earth";
import type { Short } from "../types";
import { BEAKER_TOP, BeadScene, BeakerScene, ClassroomScene, FreezerScene, IonScene, PotScene, toScreen, type Board, type V3 } from "./three";

// The Mpemba effect, told through the person: Erasto Mpemba's 1963 ice cream, the teachers who told
// him he was confused, the visiting physicist who took him seriously (and his technician's famous
// line), the 1969 paper, and the honest state of play: a careful 2016 study found no meaningful
// effect in water, while a 2020 glass-bead experiment and 2024 quantum experiments found versions of
// it in other systems. The story is MO69's own account; nothing in it is dramatised beyond the
// quotes it prints (A5).
//
// No photographs of these events exist, so the scenes are 3D reconstructions (freezer, trays,
// classroom, lab beakers) and illustrations (bead, ions); the map is Natural Earth with today's
// borders. VO: Qwen3-TTS channel voice (`npm run tts:qwen -- mpemba-effect`), script/mpemba-effect.txt,
// fact-checked in factcheck/mpemba-effect.json. No burned-in captions (E5), no "3D" labels (A6).
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  nearly: at("nearly"),
  started: at("started"),
  y1963: at("1963"),
  erasto: at("erasto"),
  boiled: at("boiled"),
  racing: at("racing"),
  stillHot: at("hot", 0),
  hour: at("hour"),
  frozen: at("frozen"),
  another: at("another", 0),
  teacher: at("teacher", 0),
  confused: at("confused"),
  next: at("next"),
  mpembas: at("mpemba's"),
  then: at("then", 0),
  osborne: at("osborne", 0),
  dar: at("dar"),
  asked: at("asked", 1),
  hundred: at("hundred"),
  thirty: at("thirtyfive"),
  laughed: at("laughed", 1),
  promised: at("promised"),
  technician: at("technician"),
  first: at("first", 0),
  added: at("added"),
  y1969: at("1969"),
  called: at("called", 1),
  real0: at("real", 0),
  messy: at("messy"),
  y2016: at("2016"),
  thermometer: at("thermometer"),
  centimetre: at("centimetre"),
  y2020: at("2020"),
  canada: at("canada"),
  bead: at("bead"),
  laser: at("laser"),
  y2024: at("2024"),
  quantum: at("quantum"),
  can: at("can", 0),
  freezer: at("freezer", 1),
  ask: at("hot", 3),
  lastFirst: at("first", 1),
  end: edit.duration,
};
const FOLLOW = F.lastFirst + 16; // the card comes up as the closing question ends; nothing is spoken over it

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
  const s = (1.06 - 0.06 * i) * (1 + 0.06 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.6 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 65% at 50% 50%, transparent 50%, rgba(0,0,0,${k}) 100%)` }} />;

// A quote on a white placard with a yellow rule, set low so the picture above stays clear.
const Quote: React.FC<{ from: number; text: string; who: string; y?: number }> = ({ from, text, who, y = 0.6 }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  if (f < from) return null;
  const k = spring({ frame: f - from, fps, config: { damping: 16, mass: 0.7 } });
  return (
    <div
      style={{
        position: "absolute",
        left: v ? W * 0.07 : W * 0.2,
        right: v ? W * 0.07 : W * 0.2,
        top: H * (v ? y : 0.56),
        background: COLOR.white,
        borderLeft: `${v ? 16 : 12}px solid ${COLOR.highlight}`,
        padding: v ? "34px 40px" : "24px 32px",
        boxShadow: "0 24px 70px rgba(0,0,0,0.5)",
        opacity: Math.min(1, k * 1.4),
        translate: `0px ${(1 - k) * 40}px`,
      }}
    >
      <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 60 : 46, lineHeight: 1.12, color: COLOR.ink, letterSpacing: "-0.015em" }}>“{text}”</div>
      <div style={{ marginTop: 16, fontFamily: CAPTION, fontWeight: 700, fontSize: v ? 32 : 26, color: "#555" }}>{who}</div>
    </div>
  );
};

// ---------------------------------------------------------------- the freezer shots

const FZ_LOOK: V3 = [0, 0.3, 0.1];
const fzCam = (f: number, a: number, b: number, from: V3, to: V3) => mix3(from, to, inOut(ramp(f, a, b)));

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const pos = fzCam(f, 0, F.nearly, v ? [1.8, 1.7, 4.0] : [1.6, 1.4, 4.0], v ? [1.3, 1.25, 2.8] : [1.2, 1.0, 2.9]);
  return (
    <>
      <FreezerScene W={W} H={H} t={t} pos={pos} look={[0.3, 0.15, 0]} fov={v ? 52 : 40} hot={{ frozen: 0, steam: 1, rimFrost: 0 }} cold={{ frozen: 0, rimFrost: 0.4 }} />
      <Vignette k={0.5} />
    </>
  );
};

const LastTray: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  // the hot tray slides in from the front of the chamber
  const z = 3.2 - 3.1 * inOut(ramp(f, F.racing - X, F.stillHot + 10));
  const pos: V3 = v ? [-0.3, 1.85, 4.9] : [-0.3, 1.8, 4.3];
  const look: V3 = [0.1, 0.2, 0.3];
  const fov = v ? 54 : 42;
  const hotP = toScreen(W, H, pos, look, fov, [0.95, 0.4, z]);
  const coldP = toScreen(W, H, pos, look, fov, [-0.95, 0.3, 0.1]);
  return (
    <>
      <FreezerScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} hot={{ frozen: 0, steam: 1, z, rimFrost: 0 }} cold={{ frozen: 0, rimFrost: 0.4 }} />
      <Vignette k={0.45} />
      <Leader from={F.stillHot} x1={hotP[0]} y1={hotP[1]} x2={Math.min(hotP[0], W * 0.62)} y2={H * (v ? 0.76 : 0.82)} label="His: boiled," sub="still hot" />
      <Leader from={F.racing + 6} x1={coldP[0]} y1={coldP[1]} x2={Math.max(coldP[0], W * 0.08) + W * 0.04} y2={H * (v ? 0.36 : 0.3)} label="Another boy's" sub="not boiled" />
    </>
  );
};

const Later: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.hour, F.frozen + 12));
  const pos = fzCam(f, F.hour - X, F.teacher, v ? [0.6, 1.85, 5.0] : [0.6, 1.8, 4.3], v ? [0.2, 1.7, 4.2] : [0.1, 1.6, 3.6]);
  const look: V3 = [0, 0.2, 0.1];
  const fov = v ? 54 : 42;
  const hotP = toScreen(W, H, pos, look, fov, [0.95, 0.3, 0.1]);
  const coldP = toScreen(W, H, pos, look, fov, [-0.95, 0.3, 0.1]);
  return (
    <>
      <FreezerScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} hot={{ frozen: k, steam: 1 - k }} cold={{ frozen: 0, rimFrost: 0.55 }} />
      <Vignette k={0.45} />
      <HighlightTag from={F.hour} to={F.teacher - X} x={W / 2} y={H * (v ? 0.27 : 0.3)} text="1 HOUR 30 MIN LATER" />
      <Leader from={F.frozen} x1={hotP[0]} y1={hotP[1]} x2={Math.min(hotP[0], W * 0.62)} y2={H * (v ? 0.76 : 0.82)} label="His: frozen" />
      <Leader from={F.another + 4} x1={coldP[0]} y1={coldP[1]} x2={Math.max(coldP[0], W * 0.08) + W * 0.04} y2={H * (v ? 0.38 : 0.3)} label="Other: liquid" />
    </>
  );
};

const Doubt: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const a = f - F.can;
  const pos: V3 = v ? [Math.sin(a / 300) * 0.8, 1.85, 5.0] : [Math.sin(a / 300) * 0.8, 1.8, 4.3];
  return (
    <>
      <FreezerScene W={W} H={H} t={t} pos={pos} look={FZ_LOOK} fov={v ? 52 : 40} hot={{ frozen: 0, steam: 0.8, rimFrost: 0.2 }} cold={{ frozen: 0, rimFrost: 0.4 }} />
      <Vignette k={0.5} />
    </>
  );
};

const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const a = ramp(f, F.ask - X, F.end);
  const pos: V3 = v ? [Math.sin(a * 0.9) * 1.2, 1.85 - 0.15 * a, 5.2 - 0.6 * a] : [Math.sin(a * 0.9) * 1.0, 1.8, 4.3 - 0.5 * a];
  const look: V3 = [0, 0.2, 0.1];
  const fov = v ? 54 : 42;
  const hotP = toScreen(W, H, pos, look, fov, [0.95, 0.3, 0.1]);
  const coldP = toScreen(W, H, pos, look, fov, [-0.95, 0.3, 0.1]);
  const k = spring({ frame: f - F.ask, fps, config: { damping: 12, mass: 0.8 } });
  return (
    <>
      <FreezerScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} hot={{ frozen: 0, steam: 1, rimFrost: 0 }} cold={{ frozen: 0, rimFrost: 0.4 }} />
      <Vignette k={0.45} />
      <HighlightTag from={F.ask} x={hotP[0]} y={hotP[1] - H * 0.1} text="HOT" />
      <HighlightTag from={F.ask + 6} x={coldP[0]} y={coldP[1] - H * 0.1} text="COLD" />
      {f >= F.ask ? (
        <div
          style={{
            position: "absolute",
            left: v ? W * 0.08 : W * 0.25,
            right: v ? W * 0.08 : W * 0.25,
            top: H * (v ? 0.66 : 0.68),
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
          Which freezes first?
        </div>
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- boiling milk

const Pot: React.FC<{ a: number; b: number }> = ({ a, b }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, a, b));
  const pos: V3 = v ? [Math.sin(k * 0.7) * 1.2, 2.9 - 0.4 * k, 2.6 - 0.3 * k] : [Math.sin(k * 0.7) * 1.2, 2.3 - 0.3 * k, 2.5];
  return (
    <>
      <PotScene W={W} H={H} t={t} pos={pos} look={[0, 0.2, 0]} fov={v ? 50 : 38} />
      <Vignette k={0.55} />
    </>
  );
};

// ---------------------------------------------------------------- the classroom shots

const BOARDS: Record<string, Board> = {
  hook: {
    key: "b-hook",
    lines: [
      { text: "Physics and", size: 150, x: 330, y: 330 },
      { text: "National Development", size: 150, x: 330, y: 520 },
      { text: "Questions?", size: 130, x: 330, y: 790 },
    ],
  },
  years: {
    key: "b-years",
    lines: [
      { text: "1969:  “Cool?”", size: 150, x: 300, y: 360 },
      { text: "2026:  still argued", size: 150, x: 300, y: 600 },
    ],
  },
  heat: {
    key: "b-heat",
    lines: [
      { text: "HEAT", size: 170, x: 300, y: 300 },
      { text: "hot things cool down", size: 120, x: 300, y: 520 },
      { text: "before they freeze", size: 120, x: 300, y: 690 },
    ],
  },
  newton: {
    key: "b-newton",
    lines: [
      { text: "Newton’s law of cooling", size: 135, x: 260, y: 320 },
      { text: "the hotter it is,", size: 120, x: 260, y: 540 },
      { text: "the faster it loses heat", size: 120, x: 260, y: 720 },
    ],
  },
  laugh: {
    key: "b-laugh",
    lines: [
      { text: "100 °C   vs   35 °C", size: 160, x: 300, y: 380 },
      { text: "which freezes first?", size: 150, x: 300, y: 650 },
    ],
  },
};

const Classroom: React.FC<{ a: number; b: number; board: Board; from: V3; to: V3; look?: V3; reveal?: [number, number] }> = ({ a, b, board, from, to, look = [0, 2.1, -1], reveal }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, a, b));
  const pos = mix3(from, to, k);
  const rv = reveal ? inOut(ramp(f, reveal[0], reveal[1])) : 1;
  return (
    <>
      <ClassroomScene W={W} H={H} t={t} pos={pos} look={look} fov={v ? 58 : 46} board={board} reveal={rv} />
      <Vignette k={0.5} />
    </>
  );
};

// ---------------------------------------------------------------- the map

const MapShot: React.FC<{ a: number; b: number; pins: { lon: number; lat: number; label: string; sub?: string; from: number; dx: number; dy: number }[]; tag?: { from: number; text: string; text2?: string } }> = ({ a, b, pins, tag }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = inOut(ramp(f, a - X, b));
  // from a view of Africa in to Tanzania
  const lon = 30 + 6 * k;
  const lat = -2 - 4 * k;
  const r = (v ? W * 0.9 : H * 0.85) * (1 + 1.6 * k);
  const cx = W / 2;
  const cy = H * (v ? 0.55 : 0.55);
  const P = projector(cx, cy, r, lon, lat);
  const hi = interpolate(f, [a, a + 14], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 50%, #142347 0%, #060a16 75%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Earth id={`mp${a}`} cx={cx} cy={cy} r={r} lon={lon} lat={lat} hi="Tanzania" hiO={hi} />
      </svg>
      {pins.map((p, i) => {
        const q = P(p.lon, p.lat);
        if (!q) return null;
        return <Leader key={i} from={p.from} x1={q[0]} y1={q[1]} x2={q[0] + W * p.dx} y2={q[1] + H * p.dy} label={p.label} sub={p.sub} />;
      })}
      {tag ? <HighlightTag from={tag.from} x={W / 2} y={H * (v ? 0.84 : 0.88)} text={tag.text} /> : null}
      {tag?.text2 ? (
        <div style={{ position: "absolute", left: 0, right: 0, top: H * (v ? 0.875 : 0.93), textAlign: "center", fontFamily: CAPTION, fontWeight: 800, fontSize: v ? 38 : 28, color: COLOR.white, opacity: interpolate(f, [tag.from + 6, tag.from + 14], [0, 0.9], clamp), textShadow: `0 2px 8px ${COLOR.labelShadow}` }}>
          {tag.text2}
        </div>
      ) : null}
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- the lab

const Lab: React.FC<{ a: number; b: number; ice: [number, number] | null; labels: boolean; steam?: number }> = ({ a, b, ice, labels, steam = 1 }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, a - X, b));
  const pos: V3 = v ? [Math.sin(k * 0.6 - 0.3) * 1.0, 1.7 - 0.2 * k, 7.2 - 0.8 * k] : [Math.sin(k * 0.6 - 0.3) * 1.0, 1.6, 4.4 - 0.4 * k];
  const look: V3 = [0, 0.95, 0.1];
  const fov = v ? 46 : 38;
  const ik = ice ? inOut(ramp(f, ice[0], ice[1])) : 0;
  const hotTemp = 100 - 100 * ik;
  const coldTemp = 35 - 33 * ik;
  const hp = toScreen(W, H, pos, look, fov, BEAKER_TOP.hot);
  const cp = toScreen(W, H, pos, look, fov, BEAKER_TOP.cold);
  return (
    <>
      <BeakerScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} hot={{ temp: hotTemp, ice: ik, steam: steam * (1 - ik) }} cold={{ temp: coldTemp, ice: ik * 0.12 }} />
      <Vignette k={0.45} />
      {labels ? (
        <>
          <Leader from={F.hundred - 4} to={ice ? ice[0] : Infinity} x1={hp[0]} y1={hp[1]} x2={hp[0] + W * 0.05} y2={H * (v ? 0.34 : 0.24)} label="100°C" />
          <Leader from={F.thirty - 4} to={ice ? ice[0] : Infinity} x1={cp[0]} y1={cp[1]} x2={cp[0] - W * 0.05} y2={H * (v ? 0.34 : 0.24)} label="35°C" />
        </>
      ) : null}
    </>
  );
};

// ---------------------------------------------------------------- the 1969 paper

const Paper: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const k = spring({ frame: f - F.y1969, fps, config: { damping: 18 } });
  const drift = ramp(f, F.y1969, F.real0);
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 40%, #2a2f3a 0%, #0c0e13 80%)" }}>
      <div
        style={{
          position: "absolute",
          left: v ? W * 0.12 : W * 0.32,
          width: v ? W * 0.76 : W * 0.36,
          top: H * (v ? 0.3 : 0.18),
          background: "#f6f1e4",
          padding: v ? "54px 52px" : "40px 40px",
          boxShadow: "0 40px 100px rgba(0,0,0,0.6)",
          rotate: `${-3 + 2 * drift}deg`,
          scale: `${0.9 + 0.1 * k + 0.04 * drift}`,
          opacity: Math.min(1, k * 1.4),
          fontFamily: "'Liberation Serif', serif",
          color: "#1d1d1d",
        }}
      >
        <div style={{ fontSize: v ? 30 : 20, letterSpacing: "0.08em", textTransform: "uppercase", color: "#666" }}>Physics Education · May 1969</div>
        <div style={{ fontSize: v ? 120 : 84, fontWeight: 700, marginTop: v ? 24 : 16 }}>Cool?</div>
        <div style={{ fontSize: v ? 40 : 28, marginTop: v ? 16 : 10 }}>E B Mpemba and D G Osborne</div>
        {[0.95, 0.9, 0.97, 0.7, 0.93, 0.88, 0.6].map((w, i) => (
          <div key={i} style={{ height: v ? 14 : 10, width: `${w * 100}%`, background: "#cfc8b6", marginTop: v ? 22 : 16 }} />
        ))}
      </div>
      <HighlightTag from={F.called} x={W / 2} y={H * (v ? 0.8 : 0.86)} text="THE MPEMBA EFFECT" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- 2016: where the thermometer sits

// A beaker drawn in section: warmer water stays near the top while it cools (MO69 fig. 2; BL16
// measure at several heights). Two thermometer tips 1 cm apart read differently, which is BL16's
// point: misplace one by 1 cm and the data can look like the effect. Drawn, no numbers.
const Section: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const bw = v ? W * 0.5 : W * 0.22;
  const bh = bw * 1.25;
  const x0 = W / 2 - bw / 2;
  const y0 = H * (v ? 0.34 : 0.24);
  const shift = inOut(ramp(f, F.thermometer, F.centimetre + 10));
  const cm = bh * 0.12;
  const probeY = y0 + bh * 0.55 - cm * shift;
  const wob = (i: number) => Math.sin(t * 1.3 + i) * 6;
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 45%, #1b2432 0%, #080b11 80%)" }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="strat" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#ef6a3a" />
            <stop offset="0.45" stopColor="#c98a8a" />
            <stop offset="1" stopColor="#3f7fd6" />
          </linearGradient>
        </defs>
        {/* water, layered warm over cold, with slow convection swirls */}
        <rect x={x0} y={y0 + bh * 0.12} width={bw} height={bh * 0.88} fill="url(#strat)" opacity={0.9} />
        {[0, 1, 2, 3].map((i) => (
          <path
            key={i}
            d={`M ${x0 + bw * (0.15 + 0.2 * i)} ${y0 + bh * 0.85} C ${x0 + bw * (0.05 + 0.2 * i) + wob(i)} ${y0 + bh * 0.5}, ${x0 + bw * (0.3 + 0.2 * i) - wob(i)} ${y0 + bh * 0.3}, ${x0 + bw * (0.2 + 0.2 * i)} ${y0 + bh * 0.2}`}
            stroke="#ffffff"
            strokeOpacity={0.25}
            strokeWidth={4}
            fill="none"
            strokeDasharray="10 14"
            strokeDashoffset={-t * 40}
          />
        ))}
        {/* glass */}
        <path d={`M ${x0} ${y0} L ${x0} ${y0 + bh} L ${x0 + bw} ${y0 + bh} L ${x0 + bw} ${y0}`} stroke="#e8f2ff" strokeWidth={8} fill="none" strokeLinejoin="round" />
        {/* thermometer probe */}
        <line x1={x0 + bw * 0.62} y1={y0 - bh * 0.25} x2={x0 + bw * 0.62} y2={probeY} stroke="#d9dde3" strokeWidth={12} strokeLinecap="round" />
        <circle cx={x0 + bw * 0.62} cy={probeY} r={16} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={4} />
        {/* 1 cm bracket */}
        {shift > 0.05 ? (
          <g opacity={Math.min(1, shift * 2)}>
            <line x1={x0 + bw * 0.86} y1={y0 + bh * 0.55} x2={x0 + bw * 0.86} y2={y0 + bh * 0.55 - cm} stroke={COLOR.white} strokeWidth={5} />
            <line x1={x0 + bw * 0.8} y1={y0 + bh * 0.55} x2={x0 + bw * 0.92} y2={y0 + bh * 0.55} stroke={COLOR.white} strokeWidth={5} />
            <line x1={x0 + bw * 0.8} y1={y0 + bh * 0.55 - cm} x2={x0 + bw * 0.92} y2={y0 + bh * 0.55 - cm} stroke={COLOR.white} strokeWidth={5} />
          </g>
        ) : null}
      </svg>
      {shift > 0.05 ? (
        <div style={{ position: "absolute", left: x0 + bw + (v ? 18 : 24), top: y0 + bh * 0.55 - cm - (v ? 30 : 24), fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 52 : 40, color: COLOR.white, opacity: Math.min(1, shift * 2), textShadow: `0 2px 8px ${COLOR.labelShadow}` }}>1 cm</div>
      ) : null}
      <div style={{ position: "absolute", left: x0 - (v ? 10 : 160), top: y0 + bh * 0.18, fontFamily: MARKER, fontSize: v ? 40 : 30, color: "#ffd3bf", rotate: "-4deg", textAlign: "right", width: v ? undefined : 150 }}>{v ? "" : "warmer"}</div>
      <HighlightTag from={F.centimetre + 6} x={W / 2} y={H * (v ? 0.86 : 0.88)} text="CAN LOOK LIKE THE EFFECT" />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- bead and ions

const Bead: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.y2020 - X, F.y2024));
  const pos: V3 = v ? [Math.sin(k * 0.8 - 0.4) * 2.5, 0.6, 7.5 - 1.5 * k] : [Math.sin(k * 0.8 - 0.4) * 2.5, 0.4, 6.2 - 1.2 * k];
  const look: V3 = [0, -0.2, 0];
  const fov = v ? 50 : 40;
  const hot = 1 - inOut(ramp(f, F.bead, F.y2024 - 6));
  const bp = toScreen(W, H, pos, look, fov, [0, 0, 0]);
  const lp = toScreen(W, H, pos, look, fov, [0.15, 1.3, 0]);
  return (
    <>
      <BeadScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} hotK={hot} />
      <Vignette k={0.5} />
      <Leader from={F.bead} x1={bp[0] + 20} y1={bp[1]} x2={bp[0] - W * 0.1} y2={bp[1] + H * (v ? 0.16 : 0.16)} label="Glass bead" sub="0.0015 mm wide" />
      <Leader from={F.laser} x1={lp[0]} y1={lp[1]} x2={lp[0] + W * 0.12} y2={lp[1] - H * 0.04} label="Laser" />
    </>
  );
};

const Ions: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.y2024 - X, F.can));
  const pos: V3 = v ? [-3 + 2 * k, 1.4, 4.5 - 0.8 * k] : [-2.5 + 2 * k, 1.1, 4 - 0.6 * k];
  const look: V3 = [0, 0, 0];
  const fov = v ? 56 : 40;
  const ip = toScreen(W, H, pos, look, fov, [0.31, 0, 0]);
  return (
    <>
      <IonScene W={W} H={H} t={t} pos={pos} look={look} fov={fov} />
      <Vignette k={0.5} />
      <Leader from={F.quantum - 4} x1={ip[0]} y1={ip[1]} x2={ip[0] - W * 0.08} y2={ip[1] + H * (v ? 0.18 : 0.22)} label="Trapped ions" sub="single charged atoms" />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => {
  const { v } = useP();
  const cls = (z: number, y = 3.0): V3 => [0.4, y, z];
  return (
    <AbsoluteFill>
      <Shot a={0} b={F.nearly - X}><Hook /></Shot>
      <Shot a={F.nearly - X} b={F.started - X}>
        <Classroom a={F.nearly - X} b={F.started} board={BOARDS.years} from={v ? [1.0, 2.7, 7.6] : [1.4, 2.8, 8]} to={v ? [0.3, 2.5, 6.4] : [0.6, 2.6, 7]} reveal={[F.nearly, F.started - 10]} />
      </Shot>
      <Shot a={F.started - X} b={F.y1963 - X}><Pot a={F.started - X} b={F.y1963} /></Shot>
      <Shot a={F.y1963 - X} b={F.boiled - X}>
        <MapShot
          a={F.y1963}
          b={F.boiled}
          pins={[]}
          tag={{ from: F.y1963 + 4, text: "TANGANYIKA, 1963", text2: "today part of Tanzania (today’s borders shown)" }}
        />
        <HighlightTag from={F.erasto} x={useP().W / 2} y={useP().H * (v ? 0.24 : 0.2)} text="ERASTO MPEMBA" />
      </Shot>
      <Shot a={F.boiled - X} b={F.racing - X}><Pot a={F.boiled - X} b={F.racing} /></Shot>
      <Shot a={F.racing - X} b={F.hour - X}><LastTray /></Shot>
      <Shot a={F.hour - X} b={F.teacher - X}><Later /></Shot>
      <Shot a={F.teacher - X} b={F.next - X}>
        <Classroom a={F.teacher - X} b={F.next} board={BOARDS.heat} from={v ? [-1.2, 2.7, 7.6] : [-1.4, 2.8, 8]} to={v ? [-0.3, 2.5, 6.4] : [-0.3, 2.6, 7]} />
        <Quote from={F.confused - 6} text="You were confused, that cannot happen." who="His physics teacher, 1963, as Mpemba told it" />
      </Shot>
      <Shot a={F.next - X} b={F.then - X}>
        <MapShot a={F.next} b={F.mpembas - 10} pins={[{ lon: 35.69, lat: -7.77, label: "Iringa", sub: "Mkwawa High School", from: F.next + 4, dx: -0.1, dy: 0.12 }]} />
      </Shot>
      <Shot a={F.mpembas - 14} b={F.then - X}>
        <Classroom a={F.mpembas - 14} b={F.then} board={BOARDS.newton} from={v ? [1.2, 2.7, 7.6] : [1.2, 2.8, 8]} to={v ? [0.3, 2.5, 6.4] : [0.3, 2.6, 7]} />
        <Quote from={F.mpembas - 4} text="That is Mpemba’s physics and not the universal physics." who="His teacher at Mkwawa High School" />
      </Shot>
      <Shot a={F.then - X} b={F.asked - X}>
        <MapShot a={F.then} b={F.asked} pins={[{ lon: 39.27, lat: -6.8, label: "Dar es Salaam", sub: "University College", from: F.dar - 4, dx: -0.12, dy: 0.12 }, { lon: 35.69, lat: -7.77, label: "Iringa", from: F.then, dx: -0.1, dy: -0.12 }]} />
        <HighlightTag from={F.osborne} x={useP().W / 2} y={useP().H * (v ? 0.24 : 0.2)} text="DENIS OSBORNE, PHYSICIST" />
      </Shot>
      <Shot a={F.asked - X} b={F.laughed - X}><Lab a={F.asked} b={F.laughed} ice={null} labels /></Shot>
      <Shot a={F.laughed - X} b={F.technician - X}>
        <Classroom a={F.laughed - X} b={F.technician} board={BOARDS.laugh} from={cls(7.8, 2.8)} to={cls(6.4, 2.5)} />
        <HighlightTag from={F.laughed} to={F.promised - 4} x={useP().W / 2} y={useP().H * (v ? 0.72 : 0.8)} text="THE CLASS LAUGHED" />
        <HighlightTag from={F.promised} x={useP().W / 2} y={useP().H * (v ? 0.72 : 0.8)} text="HE PROMISED TO TEST IT" />
      </Shot>
      <Shot a={F.technician - X} b={F.y1969 - X}>
        <Lab a={F.technician} b={F.y1969} ice={[F.technician + 4, F.added]} labels steam={1} />
        <Quote from={F.added + 4} y={0.62} text="But we’ll keep on repeating the experiment until we get the right result." who="The technician, as Osborne recalled it" />
      </Shot>
      <Shot a={F.y1969 - X} b={F.real0 - X}><Paper /></Shot>
      <Shot a={F.real0 - X} b={F.y2016 - X}>
        <Lab a={F.real0} b={F.y2016} ice={null} labels={false} steam={0.7} />
        <HighlightTag from={F.real0} x={useP().W / 2} y={useP().H * (v ? 0.72 : 0.8)} text="IS IT REAL?" />
      </Shot>
      <Shot a={F.y2016 - X} b={F.y2020 - X}><Section /></Shot>
      <Shot a={F.y2020 - X} b={F.y2024 - X}><Bead /></Shot>
      <Shot a={F.y2024 - X} b={F.can - X}><Ions /></Shot>
      <Shot a={F.can - X} b={F.ask - X}><Doubt /></Shot>
      <Shot a={F.ask - X} b={F.end + 30}><Ask /></Shot>

      <FollowCard from={FOLLOW} />
      <HeadlineBox line1="One question," line2="and they laughed" from={0} to={F.nearly - X} />
      <HeadlineBox line1="Nearly 60 years" line2="still no answer" from={F.nearly - X} to={F.started - X} />
      <HeadlineBox line1="It started with" line2="ice cream" from={F.started - X} to={F.y1963 - X} />
      <HeadlineBox line1="1963:" line2="a school freezer" from={F.y1963 - X} to={F.racing - X} />
      <HeadlineBox line1="The last tray" line2="so: in hot" from={F.racing - X} to={F.hour - X} />
      <HeadlineBox line1="The hot one" line2="froze first" from={F.hour - X} to={F.teacher - X} />
      <HeadlineBox line1="His teacher:" line2="can't happen" from={F.teacher - X} to={F.next - X} />
      <HeadlineBox line1="Next school" line2="same answer" from={F.next - X} to={F.then - X} />
      <HeadlineBox line1="A visitor" line2="from the university" from={F.then - X} to={F.asked - X} />
      <HeadlineBox line1="His question:" line2="hot vs cold" from={F.asked - X} to={F.technician - X} />
      <HeadlineBox line1="The lab test" line2="hot froze first" from={F.technician - X} to={F.y1969 - X} />
      <HeadlineBox line1="1969:" line2="published" from={F.y1969 - X} to={F.real0 - X} />
      <HeadlineBox line1="So is it" line2="real?" from={F.real0 - X} to={F.y2016 - X} />
      <HeadlineBox line1="2016, UK:" line2="no clear effect" from={F.y2016 - X} to={F.y2020 - X} />
      <HeadlineBox line1="2020, Canada:" line2="it showed up" from={F.y2020 - X} to={F.y2024 - X} />
      <HeadlineBox line1="2024:" line2="quantum versions" from={F.y2024 - X} to={F.can - X} />
      <HeadlineBox line1="In your freezer?" line2="still argued" from={F.can - X} to={F.ask - X} />
    </AbsoluteFill>
  );
};

export const mpembaEffect: Short = {
  slug: "mpemba-effect",
  title: "The schoolboy's ice cream that physics still argues about",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "science",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.18 },
    { at: F.racing, name: "whoosh", volume: 0.16 },
    { at: F.hour, name: "tap", volume: 0.2 },
    { at: F.frozen, name: "sparkle", volume: 0.2 },
    { at: F.confused, name: "thud", volume: 0.18 },
    { at: F.laughed, name: "pop", volume: 0.18 },
    { at: F.first, name: "sparkle", volume: 0.2 },
    { at: F.y1969, name: "flick", volume: 0.2 },
    { at: F.messy, name: "thud", volume: 0.2 },
    { at: F.y2020, name: "whoosh", volume: 0.16 },
    { at: F.ask, name: "pop", volume: 0.2 },
  ],
};
