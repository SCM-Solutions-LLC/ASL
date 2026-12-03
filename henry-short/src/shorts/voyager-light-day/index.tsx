import React from "react";
import { AbsoluteFill, Img, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/voyager-light-day.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";

// Voyager 1 at one light-day (crossed 18 Nov 2026). The first Huhnestly-brand short built on
// src/brand: real NASA photos with leader labels where a camera can show it (a Voyager in testing,
// 1976; the Pale Blue Dot, 1990), flat diagrams on Night for every number. Its own idea (B3): the
// distance is measured in light-travel time throughout, and the big diagram is drawn to scale in
// that unit, so the Moon and the Sun sit within a few pixels of Earth and Neptune a sixth of the way up.
//
// VO: Kokoro (`npm run tts -- voyager-light-day`) from script/voyager-light-day.txt, fact-checked in
// factcheck/voyager-light-day.json. Everything is drawn in `ui` (output px), so both formats share the
// geometry through `P`. No burned-in captions (GUARDRAILS E5). On-screen rules from the SOURCES
// block (A6): the 1976 photo is "a Voyager spacecraft", not named Voyager 1; the ladder and the
// nearest-star bar are to scale and say so; the other diagrams say "not to scale".
const edit = makeEdit({ alignment });
const at = edit.at;

const F = {
  on: at("on"),
  november: at("november"),
  distance: at("distance"),
  billion: at("billion"),
  signal: at("signal", 1),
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
  reply: at("reply"),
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
  gliese: at("gliese"),
  long: at("long"),
  end: edit.duration,
};

const X = 8; // crossfade between shots, frames

// Geometry from fractions of the frame, so 9:16 and 16:9 share every layout.
const useP = () => {
  const { width: W, height: H } = useVideoConfig();
  const v = H > W;
  return { W, H, v, x: (f: number) => f * W, y: (f: number) => f * H };
};

// A shot: fades in over X frames at `a` (none on frame 0) and out over X frames at `b`.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const o = (a <= 0 ? 1 : ramp(f, a, a + X)) * (1 - ramp(f, b, b + X));
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

const Night: React.FC = () => <AbsoluteFill style={{ background: COLOR.night }} />;

// Fixed stars, so every render draws the same sky.
const STARS = Array.from({ length: 160 }, (_, i) => {
  const s = (i * 9301 + 49297) % 233280;
  return { x: (s % 1000) / 1000, y: ((s * 7) % 1000) / 1000, r: 0.8 + (s % 3) * 0.6, o: 0.25 + ((s >> 3) % 5) / 10 };
});
const Stars: React.FC<{ drift?: number }> = ({ drift = 0 }) => {
  const { W, H } = useP();
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      {STARS.map((s, i) => (
        <circle key={i} cx={((s.x * W + drift * (0.3 + s.r)) % W + W) % W} cy={s.y * H} r={s.r} fill="#fff" opacity={s.o} />
      ))}
    </svg>
  );
};

// Voyager as a line drawing: dish, bus, magnetometer boom. A symbol, never a picture of the craft.
const Probe: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`} stroke="#fff" strokeWidth={4 / s} fill="none" strokeLinecap="round">
    <path d="M -34 -6 Q 0 -30 34 -6" />
    <line x1={0} y1={-16} x2={0} y2={10} />
    <rect x={-12} y={10} width={24} height={14} />
    <line x1={12} y1={18} x2={70} y2={40} />
    <line x1={-12} y1={18} x2={-44} y2={34} />
  </g>
);

const EarthDot: React.FC<{ x: number; y: number; r: number }> = ({ x, y, r }) => (
  <circle cx={x} cy={y} r={r} fill="#2f6fb3" stroke="#fff" strokeWidth={3} />
);

const Txt: React.FC<{ x: number; y: number; size: number; children: React.ReactNode; align?: "left" | "right" | "center"; o?: number; color?: string }> = ({
  x,
  y,
  size,
  children,
  align = "left",
  o = 1,
  color = COLOR.white,
}) => (
  <div
    style={{
      position: "absolute",
      top: y,
      ...(align === "right" ? { right: x } : { left: x }),
      translate: align === "center" ? "-50% 0" : undefined,
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1.1,
      color,
      opacity: o,
      textTransform: "uppercase",
      whiteSpace: "nowrap",
      textShadow: `0 2px 10px ${COLOR.labelShadow}`,
    }}
  >
    {children}
  </div>
);

// ---------------------------------------------------------------- 1. the hook, on a real photo

const PhotoTesting: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // The image is 1770×1800; cover the frame and creep in slowly.
  const z = 1 + 0.06 * ease(ramp(f, 0, F.on));
  const scale = Math.max(W / 1770, H / 1800) * z;
  const w = 1770 * scale;
  const h = 1800 * scale;
  const left = (W - w) * (v ? 0.18 : 0.5);
  const top = (H - h) / 2;
  // The instruments at the end of the science boom, right of centre in the photo.
  const ix = left + 0.55 * w;
  const iy = top + 0.42 * h;
  return (
    <>
      <Img src={staticFile("img/voyager-testing-1976.jpg")} style={{ position: "absolute", left, top, width: w, height: h }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.15), transparent 30%, transparent 60%, rgba(0,0,0,0.55))" }} />
      <Leader from={8} x1={ix} y1={iy} x2={ix - 40} y2={iy + H * (v ? 0.12 : 0.2)} label="A Voyager spacecraft" sub="in testing, 18 Nov 1976" />
      <HighlightTag from={at("full")} x={v ? W * 0.5 : W * 0.45} y={v ? H * 0.31 : H * 0.12} text="24 HOURS" />
    </>
  );
};

// ---------------------------------------------------------------- 2. one light-day, not to scale

const LightDay: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const [ex, ey, vx, vy] = v ? [W * 0.2, H * 0.68, W * 0.78, H * 0.36] : [W * 0.18, H * 0.68, W * 0.8, H * 0.38];
  const draw = ease(ramp(f, F.on, F.on + 30));
  return (
    <>
      <Night />
      <Stars drift={-f * 0.2} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={ex} y1={ey} x2={ex + (vx - ex) * draw} y2={ey + (vy - ey) * draw} stroke="#fff" strokeWidth={4} strokeDasharray="12 16" />
        <EarthDot x={ex} y={ey} r={v ? 46 : 38} />
        <Probe x={vx} y={vy} s={v ? 1.4 : 1.1} />
      </svg>
      <Txt x={ex - 60} y={ey + 64} size={v ? 40 : 32}>Earth</Txt>
      <Txt x={vx - 90} y={vy + 70} size={v ? 40 : 32}>Voyager 1</Txt>
      <HighlightTag from={F.november} x={v ? W * 0.5 : W * 0.5} y={v ? H * 0.28 : H * 0.24} text="18 NOV 2026" />
      <HighlightTag from={F.billion} x={(ex + vx) / 2} y={(ey + vy) / 2 + (v ? 120 : 80)} text="25.9 BILLION KM" />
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
  { name: "Voyager 1", t: 1440, txt: "24 h", at: F.voyager },
];

const Ladder: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const ax = v ? W * 0.3 : W * 0.5;
  const y0 = v ? H * 0.8 : H * 0.86; // Earth
  const y1 = v ? H * 0.24 : H * 0.2; // one light-day
  const yOf = (t: number) => y0 - (t / 1440) * (y0 - y1);
  // A pulse climbs the axis: on the Moon/Sun at their words, Neptune at its word, the top at "Voyager".
  const p = f < F.neptune ? ease(ramp(f, F.signal, F.neptune)) * (250 / 1440) : (250 + ease(ramp(f, F.neptune, F.voyager)) * 1190) / 1440;
  const py = y0 - p * (y0 - y1);
  const lab = v ? 40 : 30;
  const sub = v ? 32 : 24;
  // Moon and Sun share the bottom pixel row at this scale, so their labels fan out to the left.
  const spots = [
    { lx: ax - (v ? 40 : 60), ly: y0 + (v ? 40 : 30), side: "left" },
    { lx: ax - (v ? 40 : 60), ly: y0 - (v ? 70 : 55), side: "left" },
    { lx: ax + (v ? 50 : 60), ly: yOf(250), side: "right" },
    { lx: ax + (v ? 50 : 60), ly: y1, side: "right" },
  ];
  return (
    <>
      <Night />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={ax} y1={y0} x2={ax} y2={y1} stroke="#fff" strokeWidth={4} opacity={0.6} />
        <line x1={ax} y1={y0} x2={ax} y2={py} stroke={COLOR.highlight} strokeWidth={6} />
        {LADDER.map((r, i) => {
          const o = ramp(f, r.at, r.at + 6);
          const s = spots[i];
          return (
            <g key={r.name} opacity={o}>
              <line x1={ax - 14} y1={yOf(r.t)} x2={ax + 14} y2={yOf(r.t)} stroke="#fff" strokeWidth={4} />
              <line x1={ax} y1={yOf(r.t)} x2={s.lx} y2={s.ly} stroke="#fff" strokeWidth={2} opacity={0.7} />
            </g>
          );
        })}
        <EarthDot x={ax} y={y0} r={v ? 18 : 14} />
        <circle cx={ax} cy={py} r={v ? 12 : 9} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} opacity={f >= F.signal ? 1 : 0} />
      </svg>
      {LADDER.map((r, i) => {
        const s = spots[i];
        const o = ramp(f, r.at, r.at + 6);
        return (
          <div key={r.name}>
            {s.side === "left" ? (
              <>
                <Txt x={W - s.lx + 12} y={s.ly - lab * 0.6} size={lab} align="right" o={o}>{r.name}</Txt>
                <Txt x={W - s.lx + 12} y={s.ly + lab * 0.55} size={sub} align="right" o={o} color={COLOR.highlight}>{r.txt}</Txt>
              </>
            ) : (
              <>
                <Txt x={s.lx + 12} y={s.ly - lab * 0.6} size={lab} o={o}>{r.name}</Txt>
                <Txt x={s.lx + 12} y={s.ly + lab * 0.55} size={sub} o={o} color={COLOR.highlight}>{r.txt}</Txt>
              </>
            )}
          </div>
        );
      })}
      <Txt x={ax + (v ? 30 : 30)} y={y0 - lab * 0.5} size={sub}>Earth</Txt>
      <HighlightTag from={F.six} x={v ? W * 0.66 : W * 0.72} y={(yOf(250) + y1) / 2} text="ALMOST 6×" />
      <SmallPrint text="to scale in light-travel time" />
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
  const t = ease(ramp(f, F.launched, F.years + 20));
  const xp = x0 + (x1 - x0) * t;
  const year = Math.round(1977 + 49 * t);
  return (
    <>
      <Night />
      <Stars drift={-f * 0.6} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <line x1={x0} y1={y} x2={x1} y2={y} stroke="#fff" strokeWidth={4} opacity={0.4} />
        <line x1={x0} y1={y} x2={xp} y2={y} stroke={COLOR.highlight} strokeWidth={8} />
        <Probe x={xp} y={y - (v ? 70 : 60)} s={v ? 1.1 : 0.9} />
      </svg>
      <Txt x={x0} y={y + 30} size={v ? 40 : 32}>1977</Txt>
      <Txt x={W - x1} y={y + 30} size={v ? 40 : 32} align="right" o={ramp(f, F.years, F.years + 8)}>2026</Txt>
      <Txt x={xp} y={y - (v ? 210 : 170)} size={v ? 60 : 48} align="center" color={COLOR.white}>{year}</Txt>
      <HighlightTag from={F.launched} x={v ? W * 0.3 : W * 0.25} y={v ? H * 0.36 : H * 0.3} text="LAUNCHED 1977" />
      <HighlightTag from={F.sixtyOne} x={v ? W * 0.5 : W * 0.5} y={v ? H * 0.66 : H * 0.75} text="61,000 KM/H" />
      <HighlightTag from={F.years} x={v ? W * 0.62 : W * 0.75} y={v ? H * 0.75 : H * 0.3} text="49 YEARS" />
    </>
  );
};

// ---------------------------------------------------------------- 5. hello, wait two days

const Hello: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const [ex, vx] = v ? [W * 0.18, W * 0.8] : [W * 0.2, W * 0.8];
  const yOut = v ? H * 0.45 : H * 0.42;
  const yBack = v ? H * 0.6 : H * 0.64;
  const out = ease(ramp(f, F.send, F.home + 10));
  const back = ease(ramp(f, F.wait, F.reply + 6));
  const sz = v ? 34 : 28;
  return (
    <>
      <Night />
      <Stars />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <EarthDot x={ex} y={(yOut + yBack) / 2} r={v ? 46 : 38} />
        <Probe x={vx} y={(yOut + yBack) / 2} s={v ? 1.3 : 1.1} />
        <line x1={ex + 60} y1={yOut} x2={ex + 60 + (vx - ex - 130) * out} y2={yOut} stroke={COLOR.highlight} strokeWidth={6} />
        {out > 0 ? <circle cx={ex + 60 + (vx - ex - 130) * out} cy={yOut} r={10} fill={COLOR.highlight} /> : null}
        <line x1={vx - 70} y1={yBack} x2={vx - 70 - (vx - ex - 130) * back} y2={yBack} stroke="#fff" strokeWidth={6} />
        {back > 0 ? <circle cx={vx - 70 - (vx - ex - 130) * back} cy={yBack} r={10} fill="#fff" /> : null}
      </svg>
      <Txt x={(ex + vx) / 2} y={yOut - sz * 1.8} size={sz} align="center" o={ramp(f, F.send, F.send + 6)}>Message out · 1 day</Txt>
      <Txt x={(ex + vx) / 2} y={yBack + sz * 0.8} size={sz} align="center" o={ramp(f, F.wait, F.wait + 6)}>Reply back · 1 day</Txt>
      <HighlightTag from={at("two")} x={W * 0.5} y={v ? H * 0.74 : H * 0.84} text="2 DAYS" />
      <SmallPrint text="not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 6. the Pale Blue Dot

const PaleBlueDot: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // 2400×2375; Earth is at (0.5942, 0.5196) of the image. Cover, centred on Earth, creeping in.
  const z = 1 + 0.08 * ease(ramp(f, F.y1990, F.power));
  // Earth sits at x = gx; the image must still cover the frame on both sides of it.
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
      <Leader from={F.photo} x1={ex} y1={ey} x2={v ? ex + 90 : ex + 160} y2={v ? ey - 240 : ey - 180} label="Earth" sub="from Voyager 1, 14 Feb 1990" />
      <HighlightTag from={F.quarter} x={W * 0.5} y={v ? H * 0.7 : H * 0.8} text="6 BILLION KM FROM THE SUN" />
      <SmallPrint text="Pale Blue Dot Revisited (2020). NASA/JPL-Caltech" />
    </>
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
  const { W, H, v } = useP();
  const x0 = v ? W * 0.1 : W * 0.3;
  const wRow = v ? W * 0.8 : W * 0.4;
  const y0 = v ? H * 0.27 : H * 0.22;
  const rh = v ? 86 : 64;
  const sz = v ? 36 : 28;
  return (
    <>
      <Night />
      {INSTRUMENTS.map((ins, i) => {
        // The eight that are off go dark one after another from "switched".
        const offAt = F.switched + i * 3;
        const dark = ins.on ? 0 : ramp(f, offAt, offAt + 6);
        const y = y0 + i * rh;
        return (
          <div key={ins.name} style={{ position: "absolute", left: x0, top: y, width: wRow, height: rh - 14, display: "flex", alignItems: "center", justifyContent: "space-between", border: "2px solid rgba(255,255,255,0.35)", padding: "0 22px", boxSizing: "border-box", opacity: 1 - 0.55 * dark }}>
            <span style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: sz, color: COLOR.white, textTransform: "uppercase" }}>{ins.name}</span>
            <span
              style={{
                fontFamily: CAPTION,
                fontWeight: 900,
                fontSize: sz * 0.85,
                padding: "2px 14px",
                background: ins.on ? COLOR.highlight : dark > 0.5 ? "transparent" : COLOR.highlight,
                color: ins.on || dark <= 0.5 ? COLOR.ink : COLOR.white,
              }}
            >
              {ins.on || dark <= 0.5 ? "ON" : "OFF"}
            </span>
          </div>
        );
      })}
      <HighlightTag from={F.watts} x={W * 0.5} y={y0 + 10 * rh + (v ? 70 : 50)} text="−4 W A YEAR" />
    </>
  );
};

// ---------------------------------------------------------------- 8. nearest star, to scale

const NearestStar: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // One bar, about 4.24 light-years (about 1,550 light-days). Voyager's light-day is 1/1549 of it.
  const x0 = v ? W * 0.14 : W * 0.1;
  const x1 = v ? W * 0.86 : W * 0.9;
  const y = v ? H * 0.5 : H * 0.55;
  const grow = ease(ramp(f, F.nearest, F.lightYears + 10));
  const len = (x1 - x0) * grow;
  const dayPx = (x1 - x0) / 1549; // true width: under a pixel. The leader dot points to it.
  const sz = v ? 36 : 30;
  return (
    <>
      <Night />
      <Stars />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <rect x={x0} y={y - 10} width={len} height={20} fill="#fff" opacity={0.85} />
        <rect x={x0} y={y - 40} width={dayPx} height={80} fill={COLOR.highlight} />
        <circle cx={x0 + len} cy={y} r={grow > 0.98 ? 16 : 0} fill="#ffd9a0" />
      </svg>
      <Leader from={F.took} x1={x0 + 1} y1={y - 40} x2={x0 + (v ? 60 : 80)} y2={y - (v ? 200 : 160)} label="1 light-day" sub="Voyager 1, 49 years" />
      <Txt x={W - x1} y={y + 40} size={sz} align="right" o={ramp(f, F.lightYears, F.lightYears + 8)}>Proxima Centauri</Txt>
      <Txt x={W - x1} y={y + 40 + sz * 1.2} size={sz} align="right" o={ramp(f, F.lightYears, F.lightYears + 8)} color={COLOR.highlight}>4.24 light-years</Txt>
      <HighlightTag from={F.lightYears + 10} x={W * 0.5} y={v ? H * 0.68 : H * 0.8} text="≈ 1,550 LIGHT-DAYS" />
      <SmallPrint text="to scale" from={F.lightYears + 10} />
    </>
  );
};

// ---------------------------------------------------------------- 9. Gliese 445, and still going

const Gliese: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = ease(ramp(f, F.forty, F.end));
  const px = (v ? W * 0.2 : W * 0.2) + t * (v ? W * 0.25 : W * 0.25);
  const py = v ? H * 0.62 - t * H * 0.08 : H * 0.62 - t * H * 0.1;
  const [sx, sy] = v ? [W * 0.74, H * 0.36] : [W * 0.74, H * 0.32];
  return (
    <>
      <Night />
      <Stars drift={-f * 0.3} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <circle cx={sx} cy={sy} r={v ? 18 : 14} fill="#ffb27a" />
        <circle cx={sx} cy={sy} r={v ? 40 : 32} fill="#ffb27a" opacity={0.18} />
        <Probe x={px} y={py} s={v ? 1.2 : 1} />
      </svg>
      <Txt x={sx} y={sy + (v ? 50 : 40)} size={v ? 40 : 32} align="center" o={ramp(f, F.gliese, F.gliese + 8)}>Gliese 445</Txt>
      <HighlightTag from={at("point")} x={W * 0.5} y={sy + (v ? 150 : 120)} text="~1.7 LIGHT-YEARS AT CLOSEST" />
      <HighlightTag from={F.forty} x={W * 0.5} y={v ? H * 0.74 : H * 0.84} text="IN ~40,000 YEARS" />
      <SmallPrint text="Diagram, not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.on - X}><PhotoTesting /></Shot>
    <Shot a={F.on - X} b={F.signal - X}><LightDay /></Shot>
    <Shot a={F.signal - X} b={F.launched - X}><Ladder /></Shot>
    <Shot a={F.launched - X} b={F.so - X}><Years /></Shot>
    <Shot a={F.so - X} b={F.y1990 - X}><Hello /></Shot>
    <Shot a={F.y1990 - X} b={F.power - X}><PaleBlueDot /></Shot>
    <Shot a={F.power - X} b={F.took - X}><Instruments /></Shot>
    <Shot a={F.took - X} b={F.forty - X}><NearestStar /></Shot>
    <Shot a={F.forty - X} b={F.end + 30}><Gliese /></Shot>

    <SmallPrint text="Photo: NASA/JPL-Caltech (PIA21733)" from={0} to={F.on - X} />
    <HeadlineBox line1="A signal takes" line2="a full day." from={0} to={F.on - X} />
    <HeadlineBox line1="One light-day" line2="from Earth" from={F.on - X} to={F.launched - X} />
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
    { at: F.billion, name: "pop", volume: 0.25 },
    { at: F.voyager, name: "sparkle", volume: 0.2 },
    { at: F.reply, name: "tap", volume: 0.3 },
    { at: F.switched, name: "flick", volume: 0.25 },
  ],
};
