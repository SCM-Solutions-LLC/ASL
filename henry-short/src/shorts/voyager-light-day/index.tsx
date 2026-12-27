import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/voyager-light-day.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";

// Voyager 1 at one light-day (crossed 18 Nov 2026), in the Huhnestly brand (src/brand). The idea (B3):
// distance measured in light-travel time throughout. The hook is a message you could send right now
// and a clock that runs a full 24 hours before it arrives; the same message-and-clock comes back for
// the two-day round trip. The one real photo is the Pale Blue Dot (1990); everything else is a
// diagram on Night, with parallax stars and camera moves so nothing sits still.
//
// VO: Kokoro (`npm run tts -- voyager-light-day`) from script/voyager-light-day.txt, fact-checked in
// factcheck/voyager-light-day.json. Everything is drawn in `ui` (output px), so both formats share the
// geometry through `useP`. No burned-in captions (GUARDRAILS E5). On-screen rules from the SOURCES
// block (A6): the opener is an illustration with an example time; the ladder and the nearest-star bar
// are to scale and say so; the other diagrams say "not to scale".
const edit = makeEdit({ alignment });
const at = edit.at;

const F = {
  tomorrow: at("tomorrow"),
  as: at("as"),
  november: at("november"),
  distance: at("distance"),
  billion: at("billion"),
  signal: at("signal"),
  moon: at("moon"),
  sun: at("sun"),
  neptune: at("neptune"),
  voyager: at("voyager", 1),
  six: at("six"),
  launched: at("launched"),
  sixtyOne: at("sixty-one"),
  years: at("forty-nine"),
  so: at("so"),
  send: at("send"),
  home: at("home"),
  wait: at("wait"),
  two: at("two"),
  qStart: at("if", 1),
  response: at("response"),
  even: at("even"),
  long: at("long", 1),
  y1990: at("1990"),
  photo: at("photo"),
  quarter: at("quarter"),
  power: at("power"),
  watts: at("watts"),
  switched: at("switched"),
  only: at("only"),
  took: at("one", 1),
  nearest: at("nearest"),
  lightYears: at("light-years"),
  forty: at("forty"),
  point: at("point"),
  gliese: at("gliese"),
  quiet: at("quiet"),
  look: at("look"),
  lastQ: at("if", 2),
  end: edit.duration,
};

const X = 8; // shot transition, frames

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};

// A spring from 0 to 1 starting at frame `a` (0 before it).
const useSpring = (a: number, damping = 13, mass = 0.8) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f < a ? 0 : spring({ frame: f - a, fps, config: { damping, mass } });
};

const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));

// A shot settles in from a slight zoom as it arrives and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.06 - 0.06 * i) * (1 + 0.08 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

// A slow camera move over a whole shot: a push from `z0` to `z1` about (ox, oy).
const Cam: React.FC<{ a: number; b: number; z0?: number; z1?: number; ox?: string; oy?: string; children: React.ReactNode }> = ({
  a,
  b,
  z0 = 1,
  z1 = 1.08,
  ox = "50%",
  oy = "50%",
  children,
}) => {
  const f = useCurrentFrame();
  const t = ramp(f, a, b);
  return <AbsoluteFill style={{ transformOrigin: `${ox} ${oy}`, scale: `${z0 + (z1 - z0) * t}` }}>{children}</AbsoluteFill>;
};

// Night, with a faint glow so the black has depth.
const Night: React.FC = () => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 70% 50% at 75% 25%, rgba(70,95,160,0.28), transparent 70%), radial-gradient(ellipse 60% 45% at 15% 85%, rgba(95,70,140,0.22), transparent 70%), ${COLOR.night}`,
    }}
  />
);

// Three layers of fixed stars. Nearer layers move faster (parallax) and twinkle; `streak` stretches
// them into lines along the motion, for speed.
const LAYERS = [0.25, 0.6, 1.2].map((depth, l) =>
  Array.from({ length: [110, 55, 22][l] }, (_, i) => {
    const s = ((i + 1) * 9301 + (l + 1) * 49297) % 233280;
    return { x: (s % 1000) / 1000, y: ((s * 7) % 1000) / 1000, r: (0.7 + (s % 3) * 0.45) * (0.8 + depth), o: 0.25 + ((s >> 3) % 6) / 10, ph: s % 97, depth };
  }),
);
const Stars: React.FC<{ vx?: number; vy?: number; streak?: number }> = ({ vx = -0.4, vy = 0, streak = 0 }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const wrap = (a: number, m: number) => ((a % m) + m) % m;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {LAYERS.flat().map((s, i) => {
        const x = wrap(s.x * W + f * vx * s.depth * 2, W);
        const y = wrap(s.y * H + f * vy * s.depth * 2, H);
        const o = s.o * (0.75 + 0.25 * Math.sin(f * 0.12 + s.ph));
        if (streak > 0) {
          const len = streak * s.depth * 40;
          return <line key={i} x1={x} y1={y} x2={x + len} y2={y} stroke="#fff" strokeWidth={s.r} strokeLinecap="round" opacity={o} />;
        }
        return <circle key={i} cx={x} cy={y} r={s.r} fill="#fff" opacity={o} />;
      })}
    </svg>
  );
};

// Voyager as a line drawing: dish, bus, magnetometer boom. A symbol, never a picture of the craft.
const Probe: React.FC<{ x: number; y: number; s?: number; glow?: number }> = ({ x, y, s = 1, glow = 0.5 }) => {
  const f = useCurrentFrame();
  const rot = Math.sin(f / 40) * 4;
  return (
    <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
      <circle r={70} fill="url(#probeGlow)" opacity={Math.min(1, glow)} />
      <g stroke="#fff" strokeWidth={4 / s + 1} fill="none" strokeLinecap="round">
        <path d="M -34 -6 Q 0 -30 34 -6" />
        <line x1={0} y1={-16} x2={0} y2={10} />
        <rect x={-12} y={10} width={24} height={14} />
        <line x1={12} y1={18} x2={70} y2={40} />
        <line x1={-12} y1={18} x2={-44} y2={34} />
      </g>
    </g>
  );
};

// Shared gradients: Earth, its atmosphere, the probe's glow, the pulse, a star.
const Defs: React.FC = () => (
  <defs>
    <radialGradient id="earthBody" cx="35%" cy="32%" r="75%">
      <stop offset="0" stopColor="#8cc6ff" />
      <stop offset="0.45" stopColor="#2f6fb3" />
      <stop offset="1" stopColor="#081a36" />
    </radialGradient>
    <radialGradient id="earthAir">
      <stop offset="0.78" stopColor="#6db4ff" stopOpacity="0.45" />
      <stop offset="1" stopColor="#6db4ff" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="probeGlow">
      <stop offset="0" stopColor="#ffffff" stopOpacity="0.35" />
      <stop offset="1" stopColor="#ffffff" stopOpacity="0" />
    </radialGradient>
    <radialGradient id="pulseGlow">
      <stop offset="0" stopColor={COLOR.highlight} stopOpacity="0.9" />
      <stop offset="1" stopColor={COLOR.highlight} stopOpacity="0" />
    </radialGradient>
    <radialGradient id="starGlow">
      <stop offset="0" stopColor="#ffd2a6" stopOpacity="0.8" />
      <stop offset="1" stopColor="#ffb27a" stopOpacity="0" />
    </radialGradient>
  </defs>
);

const Earth: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => (
  <g>
    <circle cx={x} cy={y} r={r * 1.22} fill="url(#earthAir)" />
    <circle cx={x} cy={y} r={r} fill="url(#earthBody)" />
    <path
      d={`M ${x - r * 0.6} ${y - r * 0.2} q ${r * 0.3} ${-r * 0.25} ${r * 0.6} ${-r * 0.05} t ${r * 0.5} ${r * 0.1} M ${x - r * 0.4} ${y + r * 0.3} q ${r * 0.35} ${-r * 0.15} ${r * 0.8} ${r * 0.02}`}
      stroke="#ffffff"
      strokeOpacity={0.35}
      strokeWidth={Math.max(2, r * 0.06)}
      fill="none"
      strokeLinecap="round"
    />
  </g>
);

// A pulse of light: a yellow dot with a glow and a fading trail behind it along `path(t)`.
const Pulse: React.FC<{ t: number; path: (t: number) => [number, number]; r: number; trail?: number }> = ({ t, path, r, trail = 0.12 }) => {
  if (t <= 0) return null;
  const n = 14;
  const pts = Array.from({ length: n + 1 }, (_, i) => path(Math.max(0, t - trail * (1 - i / n))));
  const [x, y] = path(t);
  return (
    <g>
      {pts.slice(1).map((p, i) => (
        <line key={i} x1={pts[i][0]} y1={pts[i][1]} x2={p[0]} y2={p[1]} stroke={COLOR.highlight} strokeWidth={r * 1.2 * (i / n)} strokeLinecap="round" opacity={(i / n) * 0.9} />
      ))}
      <circle cx={x} cy={y} r={r * 4} fill="url(#pulseGlow)" />
      <circle cx={x} cy={y} r={r} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={2} />
    </g>
  );
};

// An expanding ring, for an arrival.
const Ring: React.FC<{ x: number; y: number; a: number; r: number; color?: string }> = ({ x, y, a, r, color = COLOR.highlight }) => {
  const f = useCurrentFrame();
  const t = ramp(f, a, a + 22);
  if (t <= 0 || t >= 1) return null;
  return <circle cx={x} cy={y} r={r * (0.3 + t)} fill="none" stroke={color} strokeWidth={6 * (1 - t) + 1} opacity={1 - t} />;
};

const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { W, H } = useP();
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <Defs />
      {children}
    </svg>
  );
};

const Txt: React.FC<{
  x: number;
  y: number;
  size: number;
  children: React.ReactNode;
  align?: "left" | "right" | "center";
  o?: number;
  color?: string;
  dx?: number;
  upper?: boolean;
}> = ({ x, y, size, children, align = "left", o = 1, color = COLOR.white, dx = 0, upper = true }) => (
  <div
    style={{
      position: "absolute",
      top: y,
      ...(align === "right" ? { right: x } : { left: x }),
      translate: `${align === "center" ? "-50%" : "0px"} 0`,
      transform: `translateX(${dx}px)`,
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1.1,
      color,
      opacity: o,
      textTransform: upper ? "uppercase" : "none",
      whiteSpace: "nowrap",
      fontVariantNumeric: "tabular-nums",
      textShadow: `0 2px 10px ${COLOR.labelShadow}`,
    }}
  >
    {children}
  </div>
);

const pad = (n: number) => String(Math.floor(n)).padStart(2, "0");
const clock = (seconds: number) => `${pad(seconds / 3600)}:${pad((seconds % 3600) / 60)}:${pad(seconds % 60)}`;

// ---------------------------------------------------------------- 1. the hook: a message, a 24-hour clock

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const go = 10; // the message leaves
  const p = inOut(ramp(f, go, F.tomorrow));
  const arrived = f >= F.tomorrow;
  const bounce = useSpring(go, 9);
  const [ex, ey, er] = v ? [W * 0.08, H * 0.94, W * 0.42] : [W * 0.06, H * 1.0, H * 0.42];
  const [vx, vy] = v ? [W * 0.8, H * 0.27] : [W * 0.86, H * 0.3];
  const sx = ex + er * 0.7;
  const sy = ey - er * 0.72;
  const cx = (sx + vx) / 2 + (v ? 160 : 0);
  const cy = Math.min(sy, vy) - (v ? 40 : 120);
  const path = (t: number): [number, number] => [
    (1 - t) ** 2 * sx + 2 * (1 - t) * t * cx + t ** 2 * vx,
    (1 - t) ** 2 * sy + 2 * (1 - t) * t * cy + t ** 2 * vy,
  ];
  const d = `M ${sx} ${sy} Q ${cx} ${cy} ${vx} ${vy}`;
  const cardW = v ? W * 0.82 : W * 0.4;
  const cardX = v ? (W - cardW) / 2 : W * 0.3;
  const cardY = v ? H * 0.37 : H * 0.36;
  const big = v ? 128 : 96;
  const sm = v ? 34 : 26;
  const flash = arrived ? 1 - ramp(f, F.tomorrow, F.tomorrow + 12) : 0;
  const nudge = Math.sin(Math.PI * Math.min(1, bounce)) * (1 - ramp(f, go, go + 20));
  return (
    <>
      <Night />
      <Cam a={0} b={F.signal} z0={1} z1={1.07} ox="70%" oy="40%">
        <Stars vx={-0.25} vy={0.15} />
        <Svg>
          <path d={d} stroke="#fff" strokeOpacity={0.35} strokeWidth={3} strokeDasharray="10 14" fill="none" />
          <Earth x={ex} y={ey} r={er} />
          <Probe x={vx} y={vy} s={v ? 1.15 : 0.95} glow={0.5 + flash} />
          <Ring x={vx} y={vy} a={F.tomorrow} r={v ? 160 : 120} />
          <Pulse t={f >= go ? Math.max(0.01, p) : 0} path={path} r={v ? 11 : 9} trail={0.1} />
        </Svg>
        <Txt x={vx} y={vy + (v ? 64 : 52)} size={sm} align="center">Voyager 1</Txt>
      </Cam>
      <div
        style={{
          position: "absolute",
          left: cardX,
          top: cardY,
          width: cardW,
          padding: v ? "36px 40px" : "26px 30px",
          boxSizing: "border-box",
          background: "rgba(15,20,32,0.82)",
          border: "2px solid rgba(255,255,255,0.22)",
          borderRadius: v ? 36 : 28,
          boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
          fontFamily: CAPTION,
          fontWeight: 900,
          color: COLOR.white,
        }}
      >
        <div style={{ display: "flex", justifyContent: "flex-end" }}>
          <div
            style={{
              background: COLOR.highlight,
              color: COLOR.ink,
              fontSize: v ? 56 : 42,
              padding: v ? "18px 30px" : "12px 22px",
              borderRadius: v ? "34px 34px 8px 34px" : "26px 26px 6px 26px",
              scale: `${1 + 0.08 * nudge}`,
              transformOrigin: "100% 100%",
            }}
          >
            Hello, Voyager 1
          </div>
        </div>
        <div style={{ textAlign: "right", fontSize: sm, opacity: 0.75, marginTop: 10 }}>Sent: today 9:00 AM</div>
        <div style={{ fontSize: big, lineHeight: 1, marginTop: v ? 28 : 18, fontVariantNumeric: "tabular-nums", letterSpacing: "-0.02em", color: arrived ? COLOR.highlight : COLOR.white }}>
          {clock(86400 * p)}
        </div>
        <div style={{ height: v ? 14 : 10, background: "rgba(255,255,255,0.18)", borderRadius: 8, marginTop: v ? 22 : 14, overflow: "hidden" }}>
          <div style={{ width: `${p * 100}%`, height: "100%", background: COLOR.highlight }} />
        </div>
        <div style={{ fontSize: sm, marginTop: 14, opacity: arrived ? 1 : 0.75, color: arrived ? COLOR.highlight : COLOR.white }}>
          {arrived ? "Arrives: tomorrow 9:00 AM" : f >= go ? "In transit…" : "Sending…"}
        </div>
      </div>
      <HighlightTag from={F.tomorrow} x={W * 0.5} y={v ? H * 0.78 : H * 0.86} text="24 HOURS" />
      <SmallPrint text="Illustration, not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 2. one light-day: pull back from Earth

const LightDay: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const [ex, ey, vx, vy] = v ? [W * 0.2, H * 0.66, W * 0.78, H * 0.36] : [W * 0.16, H * 0.66, W * 0.8, H * 0.4];
  const a = F.as - X;
  // Start tight on Earth, pull back as Voyager comes into view and the line to it draws.
  const z = interpolate(f, [a, F.as + 40], [2.6, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: Easing.inOut(Easing.cubic) });
  const draw = inOut(ramp(f, F.as + 6, F.distance));
  const n = inOut(ramp(f, F.distance, F.billion + 6));
  const km = Math.round(25902068371 * n).toLocaleString("en-US");
  const path = (t: number): [number, number] => [ex + (vx - ex) * t, ey + (vy - ey) * t];
  const pulseT = (((f - F.distance) / 45) % 1 + 1) % 1;
  const seen = ramp(f, F.as + 22, F.as + 36);
  return (
    <>
      <Night />
      <Stars vx={-0.15} />
      <AbsoluteFill style={{ transformOrigin: `${ex}px ${ey}px`, scale: `${z}` }}>
        <Svg>
          <line x1={ex} y1={ey} x2={ex + (vx - ex) * draw} y2={ey + (vy - ey) * draw} stroke="#fff" strokeWidth={4} strokeDasharray="12 16" strokeDashoffset={-f * 2} />
          {f >= F.distance ? <Pulse t={Math.max(0.01, pulseT)} path={path} r={v ? 9 : 7} trail={0.15} /> : null}
          <Earth x={ex} y={ey} r={v ? 56 : 44} />
          <g opacity={seen}>
            <Probe x={vx} y={vy} s={v ? 1.4 : 1.1} />
          </g>
        </Svg>
        <Txt x={ex} y={ey + (v ? 80 : 64)} size={v ? 40 : 32} align="center">Earth</Txt>
        <Txt x={vx} y={vy + (v ? 80 : 64)} size={v ? 40 : 32} align="center" o={seen}>Voyager 1</Txt>
      </AbsoluteFill>
      <Txt x={W * 0.5} y={v ? H * 0.76 : H * 0.78} size={v ? 64 : 52} align="center" o={ramp(f, F.distance, F.distance + 6)}>
        {km} km
      </Txt>
      <HighlightTag from={F.november} x={W * 0.5} y={v ? H * 0.26 : H * 0.24} text="18 NOV 2026" />
      <HighlightTag from={F.billion} x={W * 0.5} y={v ? H * 0.84 : H * 0.9} text="25.9 BILLION KM" />
      <SmallPrint text="not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 3. the light-time ladder, to scale

// Light-travel time from Earth, in minutes. Moon 1.3 s, Sun 8 min 20 s, Neptune 4 h 10 min, Voyager 24 h.
const LADDER = [
  { name: "Moon", t: 1.3 / 60, txt: "1.3 s", at: F.moon },
  { name: "Sun", t: 8 + 20 / 60, txt: "8 min 20 s", at: F.sun },
  { name: "Neptune", t: 250, txt: "4 h 10 min", at: F.neptune },
  { name: "Voyager 1", t: 1440, txt: "24 h", at: F.tomorrow },
];

const Ladder: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const ax = v ? W * 0.3 : W * 0.5;
  const y0 = v ? H * 0.8 : H * 0.86; // Earth
  const y1 = v ? H * 0.24 : H * 0.2; // one light-day
  const yOf = (t: number) => y0 - (t / 1440) * (y0 - y1);
  // The pulse climbs: past the Moon and Sun almost at once, Neptune at its word, the top at "Voyager".
  const p = f < F.neptune ? inOut(ramp(f, F.signal, F.neptune)) * (250 / 1440) : (250 + inOut(ramp(f, F.neptune, F.tomorrow)) * 1190) / 1440;
  const path = (t: number): [number, number] => [ax, y0 - t * (y0 - y1)];
  const lab = v ? 40 : 30;
  const sub = v ? 32 : 24;
  const spots = [
    { lx: ax - (v ? 40 : 60), ly: y0 + (v ? 40 : 30), side: "left" },
    { lx: ax - (v ? 40 : 60), ly: y0 - (v ? 70 : 55), side: "left" },
    { lx: ax + (v ? 50 : 60), ly: yOf(250), side: "right" },
    { lx: ax + (v ? 50 : 60), ly: y1, side: "right" },
  ];
  const pop = (a: number) => (f < a ? 0 : spring({ frame: f - a, fps, config: { damping: 11, mass: 0.6 } }));
  const py = path(p)[1];
  const copies = [2, 3, 4, 5];
  return (
    <>
      <Night />
      <Cam a={F.signal - X} b={F.as} z0={1} z1={1.06} oy="60%">
        <Stars vx={0} vy={0.35} />
        <Svg>
          <line x1={ax} y1={y0} x2={ax} y2={y1} stroke="#fff" strokeWidth={4} opacity={0.35} />
          <line x1={ax} y1={y0} x2={ax} y2={py} stroke={COLOR.highlight} strokeWidth={6} />
          {/* "Almost six times": Neptune's distance stacked up the axis, one copy at a time. */}
          {copies.map((k, i) => (
            <line key={k} x1={ax - 22} y1={yOf(250 * k)} x2={ax + 22} y2={yOf(250 * k)} stroke={COLOR.highlight} strokeWidth={4} opacity={ramp(f, F.six + i * 4, F.six + i * 4 + 4)} />
          ))}
          {LADDER.map((r, i) => {
            const s = spots[i];
            const k = pop(r.at);
            const kk = Math.min(1, k);
            return (
              <g key={r.name} opacity={Math.min(1, k * 2)}>
                <line x1={ax - 16 * k} y1={yOf(r.t)} x2={ax + 16 * k} y2={yOf(r.t)} stroke="#fff" strokeWidth={4} />
                <line x1={ax} y1={yOf(r.t)} x2={ax + (s.lx - ax) * kk} y2={yOf(r.t) + (s.ly - yOf(r.t)) * kk} stroke="#fff" strokeWidth={2} opacity={0.7} />
              </g>
            );
          })}
          <Earth x={ax} y={y0} r={v ? 20 : 15} />
          <Ring x={ax} y={y1} a={F.tomorrow} r={v ? 90 : 70} />
          {f >= F.signal ? <Pulse t={Math.max(0.002, p)} path={path} r={v ? 12 : 9} trail={0.08} /> : null}
        </Svg>
        {LADDER.map((r, i) => {
          const s = spots[i];
          const k = pop(r.at);
          const o = Math.min(1, k * 1.5);
          const slide = (1 - Math.min(1, k)) * (s.side === "left" ? 30 : -30);
          return s.side === "left" ? (
            <div key={r.name}>
              <Txt x={W - s.lx + 12} y={s.ly - lab * 0.6} size={lab} align="right" o={o} dx={slide}>{r.name}</Txt>
              <Txt x={W - s.lx + 12} y={s.ly + lab * 0.55} size={sub} align="right" o={o} dx={slide} color={COLOR.highlight}>{r.txt}</Txt>
            </div>
          ) : (
            <div key={r.name}>
              <Txt x={s.lx + 12} y={s.ly - lab * 0.6} size={lab} o={o} dx={slide}>{r.name}</Txt>
              <Txt x={s.lx + 12} y={s.ly + lab * 0.55} size={sub} o={o} dx={slide} color={COLOR.highlight}>{r.txt}</Txt>
            </div>
          );
        })}
        {copies.map((k, i) => (
          <Txt key={k} x={W - ax + 34} y={yOf(250 * k) - sub * 0.6} size={sub} align="right" o={ramp(f, F.six + i * 4, F.six + i * 4 + 4)} color={COLOR.highlight}>
            {k}×
          </Txt>
        ))}
        <Txt x={ax + 30} y={y0 - lab * 0.5} size={sub}>Earth</Txt>
        {/* The light-time readout rides beside the pulse until it reaches the top. */}
        <Txt x={W - ax + 40} y={py - (v ? 26 : 20)} size={v ? 44 : 34} align="right" o={f < F.tomorrow ? ramp(y0 - py, v ? 200 : 150, v ? 240 : 180) : 0}>
          {clock(p * 86400)}
        </Txt>
      </Cam>
      <HighlightTag from={F.six} x={v ? W * 0.68 : W * 0.72} y={(yOf(250) + y1) / 2} text="ALMOST 6×" />
      <SmallPrint text="to scale in light-travel time" />
    </>
  );
};

// ---------------------------------------------------------------- 4a. the launch, a real photo

const Launch: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // PIA21747, 1833×2304: Voyager 1 on its Titan/Centaur, 5 Sep 1977. Cover the frame, push in on the rocket.
  const z = 1 + 0.1 * ramp(f, F.launched - X, F.even);
  const s0 = Math.max(W / 1833, H / 2304) * z;
  const w = 1833 * s0;
  const h = 2304 * s0;
  const rx = 0.47; // the rocket's x in the image
  const left = Math.min(0, Math.max(W - w, W * (v ? 0.66 : 0.5) - rx * w));
  const top = v ? (H - h) * 0.35 : -0.06 * h;
  const bx = left + rx * w;
  const by = top + 0.3 * h;
  return (
    <>
      <Img src={staticFile("img/voyager1-launch-1977.jpg")} style={{ position: "absolute", left, top, width: w, height: h }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.25), transparent 30%, transparent 70%, rgba(0,0,0,0.45))" }} />
      <Leader from={F.launched + 4} x1={bx - (v ? 10 : 8)} y1={by} x2={bx - (v ? 120 : 200)} y2={by + (v ? 200 : 140)} label="Voyager 1 launch" sub="Cape Canaveral, 5 Sep 1977" />
      <HighlightTag from={F.launched} x={W * 0.5} y={v ? H * 0.72 : H * 0.84} text="LAUNCHED 1977" />
      <SmallPrint text="Photo: NASA/JPL-Caltech/KSC (PIA21747)" />
    </>
  );
};

// ---------------------------------------------------------------- 4. 49 years

const Years: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const x0 = v ? W * 0.12 : W * 0.15;
  const x1 = v ? W * 0.82 : W * 0.85;
  const y = v ? H * 0.52 : H * 0.55;
  const t = inOut(ramp(f, F.launched, F.years + 20));
  const speed = Math.sin(Math.PI * t); // fastest mid-move, for the star streaks
  const xp = x0 + (x1 - x0) * t;
  const year = Math.round(1977 + 49 * t);
  const counterPop = useSpring(F.years, 8);
  const bump = 1 + 0.25 * Math.sin(Math.PI * Math.min(1, counterPop)) * (1 - ramp(f, F.years, F.years + 20));
  return (
    <>
      <Night />
      <Stars vx={-1.2 - 6 * speed} streak={0.3 + 2.5 * speed} />
      <Svg>
        <line x1={x0} y1={y} x2={x1} y2={y} stroke="#fff" strokeWidth={4} opacity={0.3} />
        <line x1={x0} y1={y} x2={xp} y2={y} stroke={COLOR.highlight} strokeWidth={8} />
        {Array.from({ length: 50 }, (_, i) => {
          const tx = x0 + ((x1 - x0) * i) / 49;
          const long = i % 10 === 0;
          return <line key={i} x1={tx} y1={y - (long ? 18 : 8)} x2={tx} y2={y + (long ? 18 : 8)} stroke="#fff" strokeWidth={2} opacity={tx <= xp ? 0.9 : 0.3} />;
        })}
        <Probe x={xp} y={y - (v ? 80 : 66)} s={v ? 1.2 : 1} glow={0.4 + 0.4 * speed} />
      </Svg>
      <Txt x={x0} y={y + 34} size={v ? 40 : 32}>1977</Txt>
      <Txt x={W - x1} y={y + 34} size={v ? 40 : 32} align="right" o={ramp(f, F.years, F.years + 8)}>2026</Txt>
      <div style={{ position: "absolute", left: xp, top: y - (v ? 250 : 200), scale: `${bump}` }}>
        <Txt x={0} y={0} size={v ? 72 : 56} align="center" color={t >= 1 ? COLOR.highlight : COLOR.white}>{year}</Txt>
      </div>
      <HighlightTag from={F.sixtyOne} x={W * 0.5} y={v ? H * 0.66 : H * 0.75} text="61,000 KM/H" />
      <HighlightTag from={F.years} x={v ? W * 0.62 : W * 0.75} y={v ? H * 0.75 : H * 0.3} text="49 YEARS" />
      <SmallPrint text="not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 5. the project manager's words

// The quote, word for word as NASA prints it (script item 10), lit word by word as it is read.
const qFrom = edit.words.findIndex((w) => w.start === F.qStart);
const qTo = edit.words.findIndex((w) => w.start === F.response);
const QUOTE = edit.words.slice(qFrom, qTo + 1).map((w, i, all) => ({
  text: w.text.replace(/^["“]/, "").replace(/["”]$/, ""),
  start: w.start,
  key: /^(two|days)$/i.test(w.text.replace(/[^a-z]/gi, "")) && i > 0 && i < all.length,
}));

const Quote: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // Photo 1920×1481, Suzanne Dodd at about (0.84, 0.25). Anchored right, pushing in slowly.
  const z = 1 + 0.08 * ramp(f, F.so - X, F.y1990);
  const w = (v ? 1500 : 1400) * z;
  const h = (w * 1481) / 1920;
  const left = W - w + (v ? 0 : 0);
  const top = v ? 260 - (h - 1157) * 0.3 : -(h - H) * 0.3;
  const sz = v ? 50 : 40;
  const cardX = v ? 56 : 64;
  const cardY = v ? 940 : 260;
  const cardW = v ? W - 112 : W * 0.44;
  const plate = ramp(f, F.so, F.so + 10);
  return (
    <>
      <Night />
      <Img src={staticFile("img/suzanne-dodd-2017.jpg")} style={{ position: "absolute", left, top, width: w, height: h }} />
      <AbsoluteFill
        style={{
          background: v
            ? `linear-gradient(to bottom, rgba(15,20,32,0) 0px, rgba(15,20,32,0) 680px, ${COLOR.night} 930px)`
            : `linear-gradient(to right, ${COLOR.night} 0px, ${COLOR.night} 540px, rgba(15,20,32,0.6) 760px, rgba(15,20,32,0) 1000px)`,
        }}
      />
      <div style={{ position: "absolute", left: cardX, top: v ? 800 : cardY + 360, opacity: plate, transform: `translateY(${(1 - plate) * 16}px)` }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 44 : 34, color: COLOR.white, textTransform: "uppercase", textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>Suzanne Dodd</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 30 : 24, color: COLOR.highlight, textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>Voyager project manager, NASA JPL (2017)</div>
      </div>
      <div
        style={{
          position: "absolute",
          left: cardX,
          top: cardY,
          width: cardW,
          fontFamily: CAPTION,
          fontWeight: 900,
          fontSize: sz,
          lineHeight: 1.22,
          color: COLOR.white,
          letterSpacing: "-0.01em",
        }}
      >
        <span style={{ color: COLOR.highlight, fontSize: sz * 1.6, lineHeight: 0, marginRight: 6, verticalAlign: "-0.25em" }}>“</span>
        {QUOTE.map((q, i) => {
          const on = ramp(f, q.start - 2, q.start + 3);
          return (
            <span key={i}>
              <span
                style={{
                  opacity: 0.3 + 0.7 * on,
                  color: q.key && on > 0.5 ? COLOR.ink : COLOR.white,
                  background: q.key && on > 0.5 ? COLOR.highlight : "transparent",
                  padding: q.key && on > 0.5 ? "0 6px" : 0,
                }}
              >
                {q.text}
              </span>{" "}
            </span>
          );
        })}
        <span style={{ color: COLOR.highlight, fontSize: sz * 1.6, lineHeight: 0, verticalAlign: "-0.55em" }}>”</span>
      </div>
      <HighlightTag from={F.two} x={v ? W * 0.5 : cardX + cardW / 2} y={v ? H * 0.72 : H * 0.84} text="2 DAYS" />
      <SmallPrint text="Photo: NASA/Aubrey Gemignani" />
    </>
  );
};

// ---------------------------------------------------------------- 6. the Pale Blue Dot

const PaleBlueDot: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // 2400×2375; Earth is at (0.5942, 0.5196) of the image. Cover, centred on Earth, pushing in on it.
  const z = 1 + 0.3 * inOut(ramp(f, F.y1990 - X, F.power));
  const gx = W * (v ? 0.3 : 0.45);
  const w0 = Math.max(W, (H * 2400) / 2375, (W - gx) / (1 - 0.5942), gx / 0.5942);
  const w = w0 * z;
  const h = (w * 2375) / 2400;
  const left = gx - 0.5942 * w;
  const top = H * 0.52 - 0.5196 * h;
  const ex = left + 0.5942 * w;
  const ey = top + 0.5196 * h;
  return (
    <>
      <Img src={staticFile("img/voyager-pale-blue-dot.jpg")} style={{ position: "absolute", left, top, width: w, height: h }} />
      <Svg>
        <Ring x={ex} y={ey} a={F.photo - 6} r={v ? 90 : 70} color="#fff" />
        <Ring x={ex} y={ey} a={F.photo + 6} r={v ? 90 : 70} color="#fff" />
      </Svg>
      <Leader from={F.photo} x1={ex} y1={ey} x2={v ? ex + 90 : ex + 160} y2={v ? ey - 240 : ey - 180} label="Earth" sub="from Voyager 1, 14 Feb 1990" />
      <HighlightTag from={F.quarter} to={F.look - 4} x={W * 0.5} y={v ? H * 0.7 : H * 0.8} text="6 BILLION KM FROM THE SUN" />
      <SaganWords />
      <SmallPrint text="Pale Blue Dot Revisited (2020). NASA/JPL-Caltech" />
    </>
  );
};

const SAGAN = ["Look again at that dot.", "That's here.", "That's home.", "That's us."];

const SaganWords: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const o = ramp(f, F.look - 4, F.look + 4);
  const ws = edit.words.filter((w) => w.start >= F.look && w.start < F.power);
  // Each sentence lights up as it is read: line k starts at the first word of that sentence.
  const starts = [0, 5, 7, 9].map((i) => ws[i]?.start ?? F.look);
  const size = v ? 58 : 44;
  return (
    <div
      style={{
        position: "absolute",
        left: v ? W * 0.08 : W * 0.55,
        right: v ? W * 0.08 : W * 0.06,
        top: v ? H * 0.69 : H * 0.5,
        padding: v ? "30px 36px" : "22px 28px",
        background: "rgba(15,20,32,0.78)",
        border: "2px solid rgba(255,255,255,0.22)",
        borderRadius: v ? 30 : 24,
        fontFamily: CAPTION,
        fontWeight: 900,
        color: COLOR.white,
        opacity: o,
        translate: `0 ${(1 - o) * 30}px`,
      }}
    >
      <div style={{ fontSize: size, lineHeight: 1.15 }}>
        {SAGAN.map((t, k) => (
          <span key={k} style={{ opacity: f >= starts[k] ? 1 : 0.3, color: k === 3 && f >= starts[k] ? COLOR.highlight : COLOR.white }}>
            {k === 0 ? "\u201c" : ""}
            {t}
            {k === 3 ? "\u201d" : " "}
          </span>
        ))}
      </div>
      <div style={{ fontSize: v ? 30 : 24, opacity: 0.75, marginTop: 16 }}>Carl Sagan, Pale Blue Dot (1994)</div>
    </div>
  );
};

// ---------------------------------------------------------------- 7. two of ten instruments

const INSTRUMENTS = [
  { name: "Magnetometer", on: true },
  { name: "Plasma wave", on: true },
  { name: "Cosmic ray", on: false },
  { name: "Low-energy particles", on: false },
  { name: "Plasma science", on: false },
  { name: "Cameras", on: false },
  { name: "Infrared", on: false },
  { name: "Photopolarimeter", on: false },
  { name: "Radio astronomy", on: false },
  { name: "Ultraviolet", on: false },
];

const Instruments: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const x0 = v ? W * 0.1 : W * 0.3;
  const wRow = v ? W * 0.8 : W * 0.4;
  const y0 = v ? H * 0.27 : H * 0.22;
  const rh = v ? 86 : 64;
  const sz = v ? 36 : 28;
  const enter = F.power - X;
  const glow = f >= F.only ? 0.5 + 0.5 * Math.sin((f - F.only) / 5) : 0;
  return (
    <>
      <Night />
      <Stars vx={-0.1} />
      <Cam a={enter} b={F.took} z0={1} z1={1.05}>
        {INSTRUMENTS.map((ins, i) => {
          const k = f < enter + i * 2 ? 0 : spring({ frame: f - enter - i * 2, fps, config: { damping: 14, mass: 0.6 } });
          // The eight that are off switch off one after another from "switched", each with a flicker first.
          const offAt = F.switched + (i - 2) * 4;
          const sw = ins.on ? 0 : ramp(f, offAt, offAt + 5);
          const flicker = !ins.on && f >= offAt - 4 && f < offAt ? (f % 2 ? 0.4 : 1) : 1;
          const onNow = ins.on || sw < 0.5;
          const lit = ins.on && glow > 0;
          return (
            <div
              key={ins.name}
              style={{
                position: "absolute",
                left: x0,
                top: y0 + i * rh,
                width: wRow,
                height: rh - 14,
                display: "flex",
                alignItems: "center",
                justifyContent: "space-between",
                border: `2px solid ${lit ? `rgba(249,210,60,${0.4 + 0.6 * glow})` : "rgba(255,255,255,0.3)"}`,
                boxShadow: lit ? `0 0 ${24 * glow}px rgba(249,210,60,0.6)` : "none",
                background: "rgba(255,255,255,0.04)",
                borderRadius: 14,
                padding: "0 22px",
                boxSizing: "border-box",
                opacity: Math.min(1, k) * (1 - 0.55 * sw) * flicker,
                transform: `translateX(${(1 - k) * -80}px)`,
              }}
            >
              <span style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: sz, color: COLOR.white, textTransform: "uppercase" }}>{ins.name}</span>
              <span style={{ display: "flex", alignItems: "center", gap: 14 }}>
                <span style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: sz * 0.7, color: onNow ? COLOR.highlight : "rgba(255,255,255,0.6)" }}>{onNow ? "ON" : "OFF"}</span>
                <span style={{ position: "relative", width: sz * 2, height: sz * 1.05, borderRadius: sz, background: onNow ? COLOR.highlight : "rgba(255,255,255,0.22)" }}>
                  <span
                    style={{
                      position: "absolute",
                      top: sz * 0.12,
                      left: sz * 0.12 + (1 - sw) * sz * 0.95,
                      width: sz * 0.8,
                      height: sz * 0.8,
                      borderRadius: sz,
                      background: onNow ? COLOR.ink : COLOR.white,
                    }}
                  />
                </span>
              </span>
            </div>
          );
        })}
      </Cam>
      <HighlightTag from={F.watts} x={W * 0.5} y={y0 + 10 * rh + (v ? 70 : 50)} text="−4 W A YEAR" />
    </>
  );
};

// ---------------------------------------------------------------- 8. nearest star: pull back from one light-day

const NearestStar: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // One bar: about 4.24 light-years, about 1,550 light-days. The shot opens zoomed in so the light-day
  // is a fat yellow block, then zooms out (exponentially, so it reads as a steady pull-back) until the
  // whole bar fits; only then is it labelled "to scale".
  const x0 = v ? W * 0.12 : W * 0.1;
  const L = (v ? W * 0.86 : W * 0.9) - x0;
  const y = v ? H * 0.5 : H * 0.55;
  const DAYS = 1549;
  const Z0 = DAYS * (v ? 0.5 : 0.35); // the light-day starts as half (or a third) of the bar's width
  const t = inOut(ramp(f, F.nearest, F.lightYears + 6));
  const Z = Math.exp(Math.log(Z0) * (1 - t));
  const sx = (days: number) => x0 + (days / DAYS) * L * Z;
  const dayW = Math.max(1.5, sx(1) - x0);
  const full = t >= 0.999;
  const sz = v ? 36 : 30;
  const ticks = [
    { d: 10, txt: "10 light-days" },
    { d: 100, txt: "100 light-days" },
    { d: 365.25, txt: "1 light-year" },
    { d: 730.5, txt: "2" },
    { d: 1095.75, txt: "3" },
    { d: 1461, txt: "4" },
  ];
  const room = (i: number) => {
    const tx = sx(ticks[i].d);
    const prev = i ? sx(ticks[i - 1].d) : x0;
    return Math.min(1, Math.max(0, (tx - prev - (i > 2 ? 40 : 170)) / 60));
  };
  const named = full ? ramp(f, F.lightYears + 6, F.lightYears + 14) : 0;
  return (
    <>
      <Night />
      <Stars vx={-0.6 - 3 * Math.sin(Math.PI * t)} />
      <Svg>
        <rect x={x0} y={y - 10} width={Math.min(W * 2, L * Z)} height={20} fill="#fff" opacity={0.85} />
        <rect x={x0} y={y - 40} width={Math.min(W * 2, dayW)} height={80} fill={COLOR.highlight} />
        {ticks.map((k, i) =>
          sx(k.d) > W + 10 ? null : (
            <line key={k.d} x1={sx(k.d)} y1={y - 26} x2={sx(k.d)} y2={y + 26} stroke="#fff" strokeWidth={3} opacity={Math.max(0.2, room(i))} />
          ),
        )}
        <circle cx={x0 + L} cy={y} r={60 * named} fill="url(#starGlow)" />
        <circle cx={x0 + L} cy={y} r={18 * named} fill="#ffe2c2" />
      </Svg>
      {ticks.map((k, i) => {
        const tx = sx(k.d);
        if (tx > W - 40 || room(i) <= 0) return null;
        return (
          <Txt key={k.d} x={tx} y={y + 40} size={sz * 0.7} align="center" o={room(i) * 0.85}>
            {k.txt}
          </Txt>
        );
      })}
      <Txt x={x0} y={y - (v ? 160 : 130)} size={v ? 44 : 34}>1 light-day</Txt>
      <Txt x={x0} y={y - (v ? 108 : 90)} size={v ? 32 : 26} upper={false} o={0.9}>Voyager 1, 49 years</Txt>
      <Txt x={W - (x0 + L)} y={y + (v ? 110 : 90)} size={sz} align="right" o={named}>Proxima Centauri</Txt>
      <Txt x={W - (x0 + L)} y={y + (v ? 110 : 90) + sz * 1.2} size={sz} align="right" o={named} color={COLOR.highlight}>4.24 light-years</Txt>
      <HighlightTag from={F.lightYears + 10} x={W * 0.5} y={v ? H * 0.7 : H * 0.82} text="≈ 1,550 LIGHT-DAYS" />
      <SmallPrint text="to scale" from={F.lightYears + 8} />
    </>
  );
};

// ---------------------------------------------------------------- 9. Gliese 445, and still going

const Gliese: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = ramp(f, F.forty - X, F.end);
  const px = W * 0.22 + t * W * 0.22;
  const py = H * 0.64 - t * H * 0.1;
  const s = (v ? 1.3 : 1.05) * (1 - 0.35 * t);
  const [sx, sy] = v ? [W * 0.74, H * 0.36] : [W * 0.74, H * 0.32];
  const tw = 1 + 0.12 * Math.sin(f / 6);
  const ray = (v ? 70 : 55) * tw;
  // Radio rings leave the probe every 30 frames until it "goes quiet".
  const rings = Array.from({ length: 14 }, (_, i) => F.forty - X + i * 30).filter((a) => a < F.quiet);
  return (
    <>
      <Night />
      <Stars vx={-0.5} vy={0.12} />
      <Svg>
        <circle cx={sx} cy={sy} r={(v ? 120 : 95) * tw} fill="url(#starGlow)" />
        {[0, 45, 90, 135].map((a) => {
          const c = Math.cos((a * Math.PI) / 180) * ray;
          const sn = Math.sin((a * Math.PI) / 180) * ray;
          return <line key={a} x1={sx - c} y1={sy - sn} x2={sx + c} y2={sy + sn} stroke="#ffd2a6" strokeWidth={a % 90 ? 1.5 : 3} opacity={0.6} />;
        })}
        <circle cx={sx} cy={sy} r={v ? 18 : 14} fill="#ffe2c2" />
        {rings.map((a) => (
          <Ring key={a} x={px} y={py} a={a} r={v ? 120 : 95} color="#fff" />
        ))}
        <Probe x={px} y={py} s={s} glow={0.3 + 0.4 * (1 - ramp(f, F.quiet, F.quiet + 20))} />
      </Svg>
      <Txt x={sx} y={sy + (v ? 60 : 48)} size={v ? 40 : 32} align="center" o={ramp(f, F.gliese, F.gliese + 8)}>Gliese 445</Txt>
      <HighlightTag from={F.point} x={W * 0.5} y={sy + (v ? 170 : 130)} text="~1.7 LIGHT-YEARS AT CLOSEST" />
      <HighlightTag from={F.forty} x={W * 0.5} y={v ? H * 0.76 : H * 0.84} text="IN ~40,000 YEARS" />
      <SmallPrint text="Diagram, not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 10. Voyager, still going (NASA artist's concept)

const Closing: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // PIA21839, 1280×720: the craft at about (0.73, 0.5), the distant Sun at the far left.
  const z = 1 + 0.15 * ramp(f, F.long - X, F.end + 30);
  const w = (v ? W * 1.3 : W) * z;
  const h = (w * 720) / 1280;
  const cx = v ? W * 0.6 : W * 0.62;
  const left = Math.min(0, Math.max(W - w, cx - 0.73 * w));
  const top = H * (v ? 0.5 : 0.5) - 0.5 * h;
  return (
    <>
      <Night />
      <Stars vx={-0.15} />
      <div
        style={{
          position: "absolute",
          left,
          top,
          width: w,
          height: h,
          WebkitMaskImage: v ? "linear-gradient(to bottom, transparent, black 18%, black 82%, transparent)" : undefined,
          maskImage: v ? "linear-gradient(to bottom, transparent, black 18%, black 82%, transparent)" : undefined,
        }}
      >
        <Img src={staticFile("img/voyager-deep-space-concept.jpg")} style={{ width: "100%", height: "100%" }} />
      </div>
      <AskCard />
      <SmallPrint text="Artist's concept. NASA/JPL-Caltech (PIA21839)" />
    </>
  );
};

const AskCard: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = useSpring(F.lastQ, 12);
  if (f < F.lastQ) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: v ? W * 0.08 : W * 0.25,
        right: v ? W * 0.08 : W * 0.25,
        top: v ? H * 0.72 : H * 0.7,
        padding: v ? "30px 36px" : "22px 28px",
        background: COLOR.highlight,
        color: COLOR.ink,
        borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: v ? 60 : 46,
        lineHeight: 1.1,
        textAlign: "center",
        scale: `${0.85 + 0.15 * Math.min(1, k)}`,
        opacity: Math.min(1, k * 1.5),
        boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
      }}
    >
      Your last message to Voyager 1?
    </div>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.signal - X}><Hook /></Shot>
    <Shot a={F.signal - X} b={F.as - X}><Ladder /></Shot>
    <Shot a={F.as - X} b={F.launched - X}><LightDay /></Shot>
    <Shot a={F.launched - X} b={F.even - X}><Launch /></Shot>
    <Shot a={F.even - X} b={F.so - X}><Years /></Shot>
    <Shot a={F.so - X} b={F.y1990 - X}><Quote /></Shot>
    <Shot a={F.y1990 - X} b={F.power - X}><PaleBlueDot /></Shot>
    <Shot a={F.power - X} b={F.took - X}><Instruments /></Shot>
    <Shot a={F.took - X} b={F.forty - X}><NearestStar /></Shot>
    <Shot a={F.forty - X} b={F.long - X}><Gliese /></Shot>
    <Shot a={F.long - X} b={F.end + 30}><Closing /></Shot>

    <HeadlineBox line1="Message sent." line2="Arrives when?" from={0} to={F.tomorrow} />
    <HeadlineBox line1="Message sent." line2="Arrives tomorrow." from={F.tomorrow} to={F.as - X} />
    <HeadlineBox line1="One light-day+" line2="as of Dec 2026" from={F.as - X} to={F.launched - X} />
    <HeadlineBox line1="49 years" line2="to get here" from={F.launched - X} to={F.so - X} />
    <HeadlineBox line1="Hello?" line2="Wait 2 days." from={F.so - X} to={F.y1990 - X} />
    <HeadlineBox line1="Earth," line2="from Voyager 1" from={F.y1990 - X} to={F.power - X} />
    <HeadlineBox line1="2 of 10" line2="still on" from={F.power - X} to={F.took - X} />
    <HeadlineBox line1="Nearest other star:" line2="4.24 light-years" from={F.took - X} to={F.forty - X} />
    <HeadlineBox line1="Still" line2="going." from={F.forty - X} />
  </AbsoluteFill>
);

export const voyagerLightDay: Short = {
  slug: "voyager-light-day",
  title: "Voyager 1 is now one light-day from Earth",
  edit,
  looks: [{ id: "Space", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "space",
  sfx: [
    { at: 10, name: "whoosh", volume: 0.2 },
    { at: F.tomorrow, name: "sparkle", volume: 0.25 },
    { at: F.as - X, name: "whoosh", volume: 0.12 },
    { at: F.billion, name: "pop", volume: 0.25 },
    { at: F.lastQ, name: "pop", volume: 0.2 },
    { at: F.send, name: "whoosh", volume: 0.15 },
    { at: F.launched, name: "rumble", volume: 0.2 },
    { at: F.switched, name: "flick", volume: 0.25 },
    { at: F.nearest, name: "whoosh", volume: 0.15 },
  ],
};
