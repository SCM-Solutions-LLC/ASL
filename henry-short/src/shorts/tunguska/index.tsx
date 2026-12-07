import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER } from "../../fonts";
import alignment from "../../generated/tunguska.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";
import { Earth, projector } from "./earth";

// Tunguska, 1908: the explosion that left no crater. The idea (B3) is a case file told as two
// suspects. The evidence comes first, in Kulik's own 1920s photographs (the felled forest, the
// "telegraph pole" trees at the centre) and in diagrams of what they imply; then the standard
// airburst, the disputed Lake Cheko crater, and the 2020 "skimmer" model, which is drawn over a real
// photograph of Earth. The closing card asks which of the two is easier to believe.
//
// VO: Qwen3-TTS channel voice (`npm run tts:qwen -- tunguska`) from script/tunguska.txt, fact-checked
// in factcheck/tunguska.json. No burned-in captions (E5). On-screen rules from the SOURCES block (A6):
// the globe, the area shape, the lake map and the skim are simplified and say so; photos are credited.
const edit = makeEdit({ alignment });
const at = edit.at;

const F = {
  hookBlast: at("blast", 0),
  threw: at("threw"),
  flattened: at("flattened"),
  early: at("early"),
  fireball: at("fireball"),
  flash: at("flash"),
  blast: at("blast", 1),
  thousand: at("thousand"),
  afterwards: at("afterwards"),
  europe: at("europe"),
  scientist: at("scientist"),
  y1927: at("1927"),
  kulik: at("kulik"),
  found: at("found", 1),
  piece: at("piece", 1),
  but: at("but"),
  centre: at("centre"),
  standing: at("standing"),
  telegraph: at("telegraph"),
  clues: at("clues"),
  air: at("air", 1),
  ten: at("ten", 0),
  nasa: at("nasa's", 0),
  exploded: at("exploded"),
  lake: at("lake"),
  proposed: at("proposed", 0),
  crater3: at("crater", 1),
  dispute: at("dispute"),
  then: at("then", 1),
  y2020: at("2020"),
  stranger: at("stranger"),
  what: at("what", 1),
  model: at("model"),
  iron: at("iron"),
  skimmed: at("skimmed"),
  dipping: at("dipping"),
  fifteen: at("fifteen"),
  shock: at("shock"),
  passed: at("passed"),
  flew: at("flew", 0),
  orbit: at("orbit"),
  explain: at("explain"),
  fragment: at("fragment"),
  proposal: at("proposal"),
  remains: at("remains"),
  which: at("which"),
  end: edit.duration,
};

const X = 8; // shot transition, frames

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
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.06 - 0.06 * i) * (1 + 0.08 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Night: React.FC<{ warm?: boolean }> = ({ warm }) => (
  <AbsoluteFill
    style={{
      background: warm
        ? `radial-gradient(ellipse 80% 40% at 50% 100%, rgba(150,70,40,0.35), transparent 70%), ${COLOR.night}`
        : `radial-gradient(ellipse 70% 50% at 75% 25%, rgba(70,95,160,0.25), transparent 70%), radial-gradient(ellipse 60% 45% at 15% 85%, rgba(95,70,140,0.2), transparent 70%), ${COLOR.night}`,
    }}
  />
);

// Three layers of fixed stars; nearer layers drift faster (parallax) and twinkle.
const LAYERS = [0.25, 0.6, 1.2].map((depth, l) =>
  Array.from({ length: [110, 55, 22][l] }, (_, i) => {
    const s = ((i + 1) * 9301 + (l + 1) * 49297) % 233280;
    return { x: (s % 1000) / 1000, y: ((s * 7) % 1000) / 1000, r: (0.7 + (s % 3) * 0.45) * (0.8 + depth), o: 0.25 + ((s >> 3) % 6) / 10, ph: s % 97, depth };
  }),
);
const Stars: React.FC<{ vx?: number; vy?: number; o?: number }> = ({ vx = -0.4, vy = 0, o = 1 }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const wrap = (a: number, m: number) => ((a % m) + m) % m;
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: o }}>
      {LAYERS.flat().map((s, i) => (
        <circle
          key={i}
          cx={wrap(s.x * W + f * vx * s.depth * 2, W)}
          cy={wrap(s.y * H + f * vy * s.depth * 2, H)}
          r={s.r}
          fill="#fff"
          opacity={s.o * (0.75 + 0.25 * Math.sin(f * 0.12 + s.ph))}
        />
      ))}
    </svg>
  );
};

const Svg: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { W, H } = useP();
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      {children}
    </svg>
  );
};

const Txt: React.FC<{ x: number; y: number; size: number; children: React.ReactNode; align?: "left" | "center"; o?: number; color?: string }> = ({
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
      left: x,
      translate: align === "center" ? "-50% 0" : undefined,
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1.1,
      color,
      opacity: o,
      textTransform: "uppercase",
      textAlign: align,
      whiteSpace: "nowrap",
      textShadow: `0 2px 10px ${COLOR.labelShadow}`,
    }}
  >
    {children}
  </div>
);

// Film grain and a soft vignette for the 1920s photographs.
const Grain: React.FC<{ o?: number }> = ({ o = 0.12 }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const seed = Math.floor(f / 2);
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, mixBlendMode: "overlay", opacity: o }}>
      <filter id={`g${seed}`}>
        <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
      </filter>
      <rect width={W} height={H} filter={`url(#g${seed})`} />
    </svg>
  );
};
const Vignette: React.FC<{ k?: number }> = ({ k = 0.75 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />
);

// An old photograph. In 9:16 it fills the whole frame (cropped, with a slow pan from x0 to x1 and a
// push from z0 to z1), bright and high-contrast so it reads on a phone; in 16:9 it is a framed print
// over a blurred copy of itself.
const Photo: React.FC<{
  src: string;
  aspect: number;
  a: number;
  b: number;
  z0?: number;
  z1?: number;
  x0?: number;
  x1?: number;
  y0?: number;
  y1?: number;
  fill?: number;
  top?: number; // 16:9 only: print centre as a fraction of H
  dim?: number;
  shade?: number; // darkens the top so the headline and white labels read over a bright sky
}> = ({ src, aspect, a, b, z0 = 1, z1 = 1.12, x0 = 0.5, x1 = 0.5, y0 = 0.5, y1 = 0.5, fill = 1.0, top = 0.5, dim = 0, shade = 0 }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, a, b));
  const z = z0 + (z1 - z0) * t;
  const ox = x0 + (x1 - x0) * t;
  const oy = y0 + (y1 - y0) * t;
  const tone = "sepia(0.3) contrast(1.12) brightness(1.1)";
  const img = <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${ox * 100}% ${oy * 100}%`, filter: tone, scale: `${z}` }} />;
  const [w, h] = box(W, H, v, aspect, fill);
  return (
    <AbsoluteFill style={{ background: "#0c0a08" }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${tone} blur(30px) brightness(0.4)`, scale: `${1.1 + 0.06 * t}` }} />
      <div style={{ position: "absolute", left: W / 2 - w / 2, top: H * (v ? VTOP : top) - h / 2, width: w, height: h, overflow: "hidden", boxShadow: "0 30px 90px rgba(0,0,0,0.6)" }}>
        {img}
        {shade > 0 ? <AbsoluteFill style={{ background: `linear-gradient(to bottom, rgba(0,0,0,${shade}), transparent 45%)` }} /> : null}
      </div>
      <Vignette k={0.3} />
      <Grain o={0.08} />
      {dim > 0 ? <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} /> : null}
    </AbsoluteFill>
  );
};

const VTOP = 0.53; // 9:16: the print's centre

// The print's box: the whole frame in 9:16; a framed print at its own aspect in 16:9.
const box = (W: number, H: number, v: boolean, aspect: number, fill: number) =>
  (v ? [W, H * 0.64] : [W * fill * 0.62, (W * fill * 0.62) / aspect]) as [number, number];

// Where a point (u, vv as fractions of the picture) lands on screen at zoom 1 with the picture panned
// to (px, py), for leader lines.
const photoPoint = (W: number, H: number, v: boolean, aspect: number, u: number, vv: number, fill = 1, top = 0.5, px = 0.5, py = 0.5) => {
  const [w, h] = box(W, H, v, aspect, fill);
  const k = Math.max(w / aspect, h); // cover: the picture's drawn height
  const iw = k * aspect;
  const ih = k;
  const left = W / 2 - w / 2;
  const tp = H * (v ? VTOP : top) - h / 2;
  return [left + (w - iw) * px + u * iw, tp + (h - ih) * py + vv * ih] as const;
};

// Credits and "not to scale": bottom left in 9:16 (clear of the diagrams, above the platform's own
// caption area), the brand position in 16:9. Never left out (A6, D1).
const Fine: React.FC<{ text: string }> = ({ text }) => {
  const { v } = useP();
  if (!v) return <SmallPrint text={text} />;
  return <div style={{ position: "absolute", left: 56, right: 200, bottom: 330, fontFamily: MARKER, fontSize: 30, lineHeight: 1.15, color: COLOR.white, opacity: 0.9, textShadow: `0 1px 6px ${COLOR.labelShadow}, 0 0 2px ${COLOR.labelShadow}` }}>{text}</div>;
};

// ---------------------------------------------------------------- 1. Hook: the felled forest

const FELLED = "img/tunguska/kulik-felled-trees.jpg"; // 684×455
const STANDING = "img/tunguska/kulik-telegraph-trees.jpg"; // 544×433

const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // A fireball crosses the dark sky over the forest and bursts on "blast"; the flash fades to show
  // what it left: the flattened trees, in Kulik's photograph.
  const boom = F.hookBlast;
  const t = Easing.in(Easing.quad)(ramp(f, 0, boom));
  const x = W * (1.05 - 0.6 * t);
  const y = H * (v ? 0.2 + 0.14 * t : 0.1 + 0.2 * t);
  const flash = interpolate(f, [boom - 2, boom + 2, boom + 30], [0, 1, 0], clamp);
  const kick = 1 + 0.2 * (1 - Easing.out(Easing.cubic)(ramp(f, boom, boom + 30)));
  // A second, smaller jolt on "threw people into the air", then a cut in close on "flattened".
  const jolt = f < F.threw ? 0 : Math.max(0, 1 - (f - F.threw) / 20) * 0.6;
  const shake = (f < boom ? 0 : Math.max(0, 1 - (f - boom) / 26)) + jolt;
  const gust = interpolate(f, [F.threw, F.threw + 4, F.threw + 22], [0, 0.35, 0], clamp);
  const close = f >= F.flattened;
  const dark = interpolate(f, [0, boom], [0.72, 0.5], clamp) * (f < boom + 2 ? 1 : 0);
  return (
    <>
      <AbsoluteFill style={{ scale: `${kick}`, translate: `${Math.sin(f * 2.3) * 16 * shake}px ${Math.cos(f * 3.1) * 11 * shake}px` }}>
        {close ? (
          <Photo src={FELLED} aspect={684 / 455} a={F.flattened} b={F.early} z0={1.5} z1={1.72} x0={0.3} x1={0.55} y0={0.75} y1={0.7} top={0.55} fill={1} />
        ) : (
          <Photo src={FELLED} aspect={684 / 455} a={0} b={F.flattened} z0={1.0} z1={1.12} x0={0.5} x1={0.6} top={0.55} fill={1} />
        )}
      </AbsoluteFill>
      <AbsoluteFill style={{ background: "#05070d", opacity: dark }} />
      {f < boom + 2 ? (
        <Svg>
          <defs>
            <radialGradient id="tgHook">
              <stop offset="0" stopColor="#fffbe8" />
              <stop offset="0.3" stopColor="#ffd27a" stopOpacity="0.95" />
              <stop offset="1" stopColor="#ff6a2a" stopOpacity="0" />
            </radialGradient>
            <linearGradient id="tgTrail" gradientUnits="userSpaceOnUse" x1={x} y1={y} x2={x + W * 0.5} y2={y - W * 0.12}>
              <stop offset="0" stopColor="#fff1c4" />
              <stop offset="0.4" stopColor="#ffb054" stopOpacity="0.6" />
              <stop offset="1" stopColor="#ff6a2a" stopOpacity="0" />
            </linearGradient>
          </defs>
          <line x1={x} y1={y} x2={x + W * 0.5} y2={y - W * 0.12} stroke="url(#tgTrail)" strokeWidth={26} strokeLinecap="round" />
          <circle cx={x} cy={y} r={(v ? 150 : 110) * (0.7 + 0.5 * t)} fill="url(#tgHook)" />
        </Svg>
      ) : null}
      <AbsoluteFill style={{ background: "#fff6dc", opacity: Math.max(flash, gust) }} />
      <Fine text="Photo: Leonid Kulik expedition, 1920s (via NASA). Fireball: illustration" />
    </>
  );
};

// ---------------------------------------------------------------- 2. 30 June 1908: a globe, a fireball, a flash

const PIN = { lon: 101.9, lat: 60.9 }; // Kulikovskii forestfall centre, 60°53' N, 101°54' E

const Globe: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // Start wide on Europe and Asia, then turn and push in until Russia fills the view.
  const t = inOut(ramp(f, F.early - X, F.early + 62));
  const lon = 48 + 50 * t;
  const lat = 30 + 27 * t;
  const r = (v ? W * 0.45 : H * 0.36) * (1 + 0.55 * t);
  const cx = W * (v ? 0.5 : 0.58);
  const cy = H * (v ? 0.5 : 0.55);
  const P = projector(cx, cy, r, lon, lat);
  const pin = P(PIN.lon, PIN.lat) ?? [cx, cy];
  const ru = P(70, 61) ?? [cx, cy];
  const hi = ramp(f, F.early + 20, F.early + 40);
  // The fireball arrives from the south-east (FOS: trajectory azimuth ~135°), ending on "flash".
  const tf = Easing.in(Easing.quad)(ramp(f, F.fireball - 6, F.flash));
  const sx = pin[0] + W * 0.62 * (1 - tf);
  const sy = pin[1] + W * 0.5 * (1 - tf);
  const flash = interpolate(f, [F.flash, F.flash + 4, F.flash + 26], [0, 1, 0], clamp);
  const ring = ramp(f, F.flash, F.flash + 40);
  return (
    <>
      <Night />
      <Stars vx={-0.25} />
      <Svg>
        <defs>
          <radialGradient id="tgFire">
            <stop offset="0" stopColor="#fff6d8" />
            <stop offset="0.35" stopColor="#ffc35a" stopOpacity="0.9" />
            <stop offset="1" stopColor="#ff6a2a" stopOpacity="0" />
          </radialGradient>
        </defs>
        <Earth id="tgA" cx={cx} cy={cy} r={r} lon={lon} lat={lat} hi="Russia" hiO={hi} />
        {f >= F.fireball - 6 && f < F.flash + 2 ? (
          <g>
            <line x1={sx + W * 0.2} y1={sy + W * 0.16} x2={sx} y2={sy} stroke="#ffd27a" strokeWidth={14} strokeLinecap="round" opacity={0.35} />
            <line x1={sx + W * 0.1} y1={sy + W * 0.08} x2={sx} y2={sy} stroke="#fff1c4" strokeWidth={7} strokeLinecap="round" opacity={0.85} />
            <circle cx={sx} cy={sy} r={46} fill="url(#tgFire)" />
          </g>
        ) : null}
        {f >= F.flash ? <circle cx={pin[0]} cy={pin[1]} r={20 + r * 0.4 * ring} fill="none" stroke="#ffd27a" strokeWidth={5} opacity={1 - ring} /> : null}
      </Svg>
      <Txt x={ru[0]} y={ru[1]} size={v ? 54 : 42} align="center" o={0.9 * hi}>
        Russia
      </Txt>
      <Leader from={F.early + 44} x1={pin[0]} y1={pin[1]} x2={pin[0] + (v ? -60 : 220)} y2={pin[1] + (v ? 420 : -120)} label="Tunguska, Siberia" sub="30 June 1908, ~7:15 a.m. local time" />
      <AbsoluteFill style={{ background: "#fffbe8", opacity: flash }} />
      <Fine text="Illustration. Map: Natural Earth, today's borders" />
    </>
  );
};

// ---------------------------------------------------------------- 3. The fallen area, from above

// A butterfly-ish outline about (0,0), unit size; the area where trees fell, simplified.
const wing = (a: number) => 1 + 0.32 * Math.cos(2 * a - 0.5) + 0.12 * Math.cos(4 * a);
const TREES = (() => {
  const out: { x: number; y: number; d: number; a: number }[] = [];
  for (let i = 0; i < 900; i++) {
    const a = random(`a${i}`) * Math.PI * 2;
    const d = Math.sqrt(random(`d${i}`)) * wing(a) * 0.98;
    out.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, d, a });
  }
  return out;
})();

// The forest from above: green crowns that the shock front turns into pale trunks lying outward.
const Forest: React.FC<{ s: number; wave: number }> = ({ s, wave }) => (
  <>
    {TREES.map((t, i) => {
      const hit = t.d < wave;
      const fall = hit && t.d > 0.14 ? ease(ramp(wave, t.d, t.d + 0.12)) : 0;
      const len = s * 0.075;
      const x = t.x * s;
      const y = t.y * s;
      return fall > 0 ? (
        <line key={i} x1={x} y1={y} x2={x + Math.cos(t.a) * len * fall} y2={y + Math.sin(t.a) * len * fall} stroke="#e6d3a3" strokeWidth={s * 0.011} strokeLinecap="round" />
      ) : (
        <circle key={i} cx={x} cy={y} r={s * 0.016} fill={t.d <= 0.14 && hit ? "#e6d3a3" : "#5fa35a"} />
      );
    })}
  </>
);

const Area: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const s = v ? W * 0.3 : H * 0.3;
  const cx = W * 0.5;
  const cy = H * (v ? 0.5 : 0.56);
  const wave = ramp(f, F.blast - 4, F.blast + 46) * 1.5; // the shock front, in shape units
  const zoom = 1.25 - 0.25 * inOut(ramp(f, F.blast - X, F.blast + 40)); // pull back as the wave spreads
  const rot = -6 + 10 * ramp(f, F.blast - X, F.afterwards);
  const outline = Array.from({ length: 181 }, (_, k) => {
    const a = (k / 180) * Math.PI * 2;
    return `${k ? "L" : "M"} ${(Math.cos(a) * wing(a) * s).toFixed(1)} ${(Math.sin(a) * wing(a) * s).toFixed(1)}`;
  }).join(" ");
  const draw = ramp(f, F.thousand - 10, F.thousand + 20);
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 60% at 50% 50%, #22331f, #0b110b 85%)" }} />
      <Svg>
        <g transform={`translate(${cx} ${cy}) scale(${zoom}) rotate(${rot})`}>
          <Forest s={s} wave={wave} />
          {wave > 0 && wave < 1.5 ? <circle r={wave * s} fill="none" stroke="#ffd27a" strokeWidth={8} opacity={0.8 * (1 - wave / 1.5)} /> : null}
          <path d={outline} fill={COLOR.highlight} fillOpacity={0.08 * draw} stroke={COLOR.highlight} strokeWidth={7} strokeDasharray="6000" strokeDashoffset={6000 * (1 - draw)} />
          <circle r={s * 0.03} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
        </g>
      </Svg>
      <Vignette k={0.6} />
      <HighlightTag from={F.thousand} x={W * 0.5} y={H * (v ? 0.8 : 0.88)} text="2,150 km²" />
      <Txt x={W * 0.5} y={H * (v ? 0.8 : 0.88) + (v ? 50 : 40)} size={v ? 38 : 30} align="center" o={ramp(f, F.thousand + 6, F.thousand + 14)}>
        Area where trees fell
      </Txt>
      <Fine text="Shape simplified" />
    </>
  );
};

// ---------------------------------------------------------------- 4. Europe's glowing night sky

const Glow: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  // The same globe, turning west from Siberia to Europe, at night.
  const t = inOut(ramp(f, F.afterwards - X, F.europe + 6));
  const lon = 98 - 68 * t;
  const lat = 57 - 5 * t;
  const r = (v ? W * 0.45 : H * 0.36) * (1.55 - 0.25 * t);
  const cx = W * (v ? 0.5 : 0.58);
  const cy = H * (v ? 0.5 : 0.55);
  const P = projector(cx, cy, r, lon, lat);
  const pin = P(PIN.lon, PIN.lat);
  const eu = P(12, 51) ?? [cx, cy];
  const g = ramp(f, F.afterwards + 10, F.europe + 24);
  const pulse = 1 + 0.06 * Math.sin(f / 9);
  return (
    <>
      <Night />
      <Stars vx={0.3} />
      <Svg>
        <defs>
          <radialGradient id="tgEu">
            <stop offset="0" stopColor="#fff0b8" stopOpacity="0.95" />
            <stop offset="0.45" stopColor="#ffb25e" stopOpacity="0.6" />
            <stop offset="1" stopColor="#ff7a4a" stopOpacity="0" />
          </radialGradient>
          <clipPath id="tgEuClip">
            <circle cx={cx} cy={cy} r={r * 1.03} />
          </clipPath>
        </defs>
        <Earth id="tgB" cx={cx} cy={cy} r={r} lon={lon} lat={lat} night={0.45} />
        <g clipPath="url(#tgEuClip)" style={{ mixBlendMode: "screen" }}>
          <circle cx={eu[0]} cy={eu[1]} r={r * 0.42 * pulse} fill="url(#tgEu)" opacity={g} />
        </g>
        {pin ? (
          <g opacity={0.9}>
            <circle cx={pin[0]} cy={pin[1]} r={12} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
          </g>
        ) : null}
      </Svg>
      {pin ? (
        <Txt x={pin[0]} y={pin[1] + 22} size={v ? 34 : 28} align="center" o={1 - ramp(f, F.europe - 20, F.europe)}>
          Tunguska
        </Txt>
      ) : null}
      <Leader from={F.europe - 4} x1={eu[0]} y1={eu[1]} x2={eu[0] + (v ? 150 : 260)} y2={eu[1] + (v ? 430 : 260)} label="Sky glowed over Europe" />
      <Fine text="Illustration. Map: Natural Earth, today's borders" />
    </>
  );
};

// ---------------------------------------------------------------- 5. Kulik, 1927: no crater, no fragments

const Kulik: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k1 = useSpring(F.found, 10);
  const k2 = useSpring(F.piece, 10);
  const stamp = (k: number, y: number, text: string) =>
    k > 0 ? (
      <div
        style={{
          position: "absolute",
          left: W * 0.5,
          top: y,
          translate: "-50% -50%",
          rotate: "-6deg",
          scale: `${2 - Math.min(1, k)}`,
          opacity: Math.min(1, k * 2),
          border: `8px solid ${COLOR.red}`,
          color: COLOR.red,
          background: "rgba(255,255,255,0.88)",
          padding: v ? "10px 30px" : "6px 22px",
          fontFamily: CAPTION,
          fontWeight: 900,
          fontSize: v ? 76 : 56,
          textTransform: "uppercase",
          letterSpacing: "0.02em",
          whiteSpace: "nowrap",
        }}
      >
        {text}
      </div>
    ) : null;
  return (
    <>
      <Photo src={FELLED} aspect={684 / 455} a={F.scientist - X} b={F.but} z0={1.25} z1={1.05} x0={0.3} x1={0.45} y0={0.6} y1={0.5} top={0.58} fill={1} shade={0.65} />
      <HighlightTag from={F.y1927} x={W * 0.5} y={H * (v ? 0.2 : 0.3)} text="1927" />
      <Txt x={W * 0.5} y={H * (v ? 0.2 : 0.3) + (v ? 55 : 45)} size={v ? 44 : 34} align="center" o={ramp(f, F.kulik, F.kulik + 8)}>
        Leonid Kulik
      </Txt>
      <Txt x={W * 0.5} y={H * (v ? 0.2 : 0.3) + (v ? 108 : 86)} size={v ? 34 : 26} align="center" o={ramp(f, F.kulik + 4, F.kulik + 12)}>
        First expedition to reach the site
      </Txt>
      {stamp(k1, H * (v ? 0.45 : 0.56), "No crater")}
      {stamp(k2, H * (v ? 0.55 : 0.72), "No fragments")}
      <Fine text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
    </>
  );
};

// ---------------------------------------------------------------- 6. The clue: trees left standing

const Standing: React.FC = () => {
  const { W, H, v } = useP();
  const asp = 544 / 433;
  const [px, py] = photoPoint(W, H, v, asp, 0.42, 0.42, 1.0, 0.52, 0.42, 0.42);
  return (
    <>
      <Photo src={STANDING} aspect={asp} a={F.but - X} b={F.clues} z0={1.0} z1={1.05} x0={0.42} x1={0.42} y0={0.42} y1={0.42} top={0.52} fill={1.0} shade={0.6} />
      <Leader from={F.centre} x1={px} y1={py} x2={px + (v ? 140 : 260)} y2={py - (v ? 260 : 200)} label="Epicentre" sub="Trees left standing" />
      <HighlightTag from={F.telegraph} x={W * 0.5} y={H * (v ? 0.8 : 0.86)} text="LIKE TELEGRAPH POLES" />
      <Fine text="Photo: Leonid Kulik expedition (via NASA)" />
    </>
  );
};

// ---------------------------------------------------------------- 7. Airburst, side view

const SIDE = Array.from({ length: 13 }, (_, i) => ({ u: (i + 0.5) / 13 - 0.5, h: 0.85 + random(`h${i}`) * 0.3 }));

const Airburst: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const ground = H * (v ? 0.8 : 0.84);
  const bx = W * 0.5;
  const by = H * (v ? 0.42 : 0.36);
  const boom = F.air;
  const drop = ground - by;
  // The fireball comes down a shallow diagonal and bursts at (bx, by).
  const tIn = Easing.in(Easing.quad)(ramp(f, F.clues - X, boom));
  const kx = v ? 0.55 : 0.9; // sideways travel per unit of descent
  const D = H * 0.4;
  const fx = bx + kx * D * (1 - tIn);
  const fy = by - D * (1 - tIn);
  const span = 70; // frames for the shock front to cross the scene
  const reach = Math.hypot(W * 0.55, drop);
  const R = (k: number) => reach * ramp(f, boom + k * 9, boom + k * 9 + span);
  const glow = interpolate(f, [boom, boom + 5, boom + 50], [0, 1, 0.35], clamp);
  const flash = interpolate(f, [boom, boom + 3, boom + 16], [0, 0.6, 0], clamp);
  const miss = ramp(f, F.exploded, F.exploded + 14); // the path it never finished
  const th0 = v ? 250 : 170;
  return (
    <>
      <AbsoluteFill style={{ background: `linear-gradient(to bottom, #16233f 0%, #2f4a78 38%, #7d8fb0 ${(ground / H) * 82}%, #e2b995 ${(ground / H) * 100}%)` }} />
      <Svg>
        <defs>
          <radialGradient id="tgBurst">
            <stop offset="0" stopColor="#fffbe8" />
            <stop offset="0.3" stopColor="#ffd27a" stopOpacity="0.95" />
            <stop offset="0.65" stopColor="#ff8a3a" stopOpacity="0.5" />
            <stop offset="1" stopColor="#ff5a20" stopOpacity="0" />
          </radialGradient>
        </defs>
        <path d={`M 0 ${ground} L 0 ${ground - 70} Q ${W * 0.2} ${ground - 130} ${W * 0.42} ${ground - 60} T ${W * 0.8} ${ground - 90} T ${W} ${ground - 50} L ${W} ${ground} Z`} fill="#24364f" opacity={0.7} />
        <rect x={0} y={ground} width={W} height={H - ground} fill="#141c14" />
        {/* shock fronts */}
        {f >= boom
          ? [0, 1, 2].map((k) => {
              const rr = R(k);
              return rr > 0 && rr < reach ? <circle key={k} cx={bx} cy={by} r={rr} fill="none" stroke="#ffe2a8" strokeWidth={8 - k * 2} opacity={(0.75 - k * 0.2) * (1 - rr / reach)} /> : null;
            })
          : null}
        {/* the path it never finished, and where it would have hit */}
        <line x1={bx} y1={by} x2={bx - kx * drop * miss} y2={by + drop * miss} stroke="#fff" strokeWidth={4} strokeDasharray="6 14" strokeLinecap="round" opacity={0.7 * miss} />
        {miss >= 1 ? <ellipse cx={bx - kx * drop} cy={ground} rx={46} ry={12} fill="none" stroke="#fff" strokeWidth={4} strokeDasharray="8 8" opacity={0.8} /> : null}
        {/* trees: the ones right under the burst stay up, stripped; the rest fall outward */}
        {SIDE.map((t, i) => {
          const x = bx + t.u * W * 1.02;
          const dist = Math.hypot(x - bx, drop);
          const tHit = boom + (dist / reach) * span;
          const near = Math.abs(t.u) < 0.13;
          const fall = !near ? ease(ramp(f, tHit, tHit + 12)) : 0;
          const ang = Math.sign(t.u) * 80 * fall;
          const th = th0 * t.h;
          const bare = f >= tHit;
          const shake = near && bare ? Math.sin((f - tHit) / 2) * 3 * Math.max(0, 1 - (f - tHit) / 20) : 0;
          return (
            <g key={i} transform={`translate(${x} ${ground}) rotate(${ang + shake})`}>
              <line x1={0} y1={0} x2={0} y2={-th} stroke={bare ? "#d9c8a0" : "#8a7458"} strokeWidth={10} strokeLinecap="round" />
              {!bare ? (
                <>
                  <path d={`M -44 ${-th * 0.3} L 0 ${-th * 0.78} L 44 ${-th * 0.3} Z`} fill="#3f7a3a" />
                  <path d={`M -34 ${-th * 0.58} L 0 ${-th - 26} L 34 ${-th * 0.58} Z`} fill="#4c8c45" />
                </>
              ) : null}
            </g>
          );
        })}
        {/* fireball and trail, before the burst */}
        {f < boom ? (
          <g>
            <line x1={fx + kx * 300} y1={fy - 300} x2={fx} y2={fy} stroke="#ffb054" strokeWidth={22} strokeLinecap="round" opacity={0.3} />
            <line x1={fx + kx * 150} y1={fy - 150} x2={fx} y2={fy} stroke="#fff1c4" strokeWidth={10} strokeLinecap="round" opacity={0.85} />
            <circle cx={fx} cy={fy} r={60} fill="url(#tgBurst)" />
          </g>
        ) : (
          <circle cx={bx} cy={by} r={(v ? 300 : 220) * (0.5 + 0.5 * Math.min(1, (f - boom) / 10))} fill="url(#tgBurst)" opacity={glow} />
        )}
        {/* altitude marker */}
        <g opacity={ramp(f, F.ten - 6, F.ten + 6)}>
          <line x1={W * 0.14} y1={by} x2={W * 0.14} y2={ground} stroke="#fff" strokeWidth={4} />
          <line x1={W * 0.11} y1={by} x2={W * 0.17} y2={by} stroke="#fff" strokeWidth={4} />
          <line x1={W * 0.11} y1={ground} x2={W * 0.17} y2={ground} stroke="#fff" strokeWidth={4} />
        </g>
      </Svg>
      <AbsoluteFill style={{ background: "#fff6dc", opacity: flash }} />
      <Txt x={W * 0.14 + 22} y={(by + ground) / 2 - 24} size={v ? 44 : 34} o={ramp(f, F.ten - 2, F.ten + 8)}>
        ~10 km up
      </Txt>
      <Leader from={F.air + 6} to={F.nasa} x1={bx} y1={by} x2={bx + (v ? 150 : 260)} y2={by - (v ? 210 : 130)} label="Airburst" />
      <Leader from={F.nasa + 10} x1={bx} y1={ground - th0 * 0.7} x2={bx + (v ? 120 : 300)} y2={ground + (v ? 150 : 90)} label="Trees left standing" />
      <Fine text="Diagram, not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 8. Lake Cheko

const Lake: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const cx = W * (v ? 0.56 : 0.54);
  const cy = H * (v ? 0.62 : 0.68);
  const km = v ? 52 : 44; // px per km
  // Azimuth ~348° (clockwise from north), ~9 km.
  const az = (348 * Math.PI) / 180;
  const lx = cx + Math.sin(az) * 9 * km;
  const ly = cy - Math.cos(az) * 9 * km;
  const z = 1 + 0.08 * inOut(ramp(f, F.lake - X, F.then));
  const line = ramp(f, F.lake + 6, F.lake + 26);
  // The proposal: a piece breaks off over the centre and comes down where the lake is.
  const fly = Easing.in(Easing.quad)(ramp(f, F.proposed, F.crater3));
  const px = cx + (lx - cx) * fly;
  const py = cy + (ly - cy) * fly;
  const splash = ramp(f, F.crater3, F.crater3 + 24);
  const doubt = ramp(f, F.dispute - 4, F.dispute + 8);
  const s = 26 * km; // the fallen area is far wider than this view
  return (
    <>
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 90% 60% at 50% 55%, #22331f, #0b110b 85%)" }} />
      <AbsoluteFill style={{ scale: `${z}`, transformOrigin: `${(cx / W) * 100}% ${(cy / H) * 100}%` }}>
        <Svg>
          <g transform={`translate(${cx} ${cy})`} opacity={0.5}>
            <Forest s={s * 0.42} wave={9} />
          </g>
          {/* the lake */}
          <path d={`M ${lx - 44} ${ly} q 12 -34 48 -28 q 38 8 34 34 q -8 28 -44 26 q -34 -2 -38 -32 Z`} fill="#3d7fc2" stroke="#bfe0ff" strokeWidth={4} />
          {/* centre of the blast */}
          <g transform={`translate(${cx} ${cy})`}>
            <circle r={16} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
            <circle r={34 + 6 * Math.sin(f / 8)} fill="none" stroke={COLOR.highlight} strokeWidth={3} opacity={0.6} />
          </g>
          <line x1={cx} y1={cy} x2={cx + (lx - cx) * line} y2={cy + (ly - cy) * line} stroke="#fff" strokeWidth={4} strokeDasharray="12 10" opacity={0.85 - 0.5 * doubt} />
          {f >= F.proposed && fly < 1 ? (
            <g>
              <line x1={px} y1={py} x2={px - (lx - cx) * 0.12} y2={py - (ly - cy) * 0.12} stroke="#ffd27a" strokeWidth={10} strokeLinecap="round" opacity={0.6} />
              <circle cx={px} cy={py} r={14} fill="#fff1c4" />
            </g>
          ) : null}
          {splash > 0 && splash < 1 ? <circle cx={lx} cy={ly} r={30 + 90 * splash} fill="none" stroke="#ffd27a" strokeWidth={5} opacity={1 - splash} /> : null}
        </Svg>
        <Txt x={cx + 48} y={cy - 18} size={v ? 38 : 30} o={ramp(f, F.lake - X, F.lake + 6)}>Epicentre</Txt>
        <Txt x={(cx + lx) / 2 + 26} y={(cy + ly) / 2 - 20} size={v ? 38 : 30} o={ramp(f, F.lake + 20, F.lake + 30)}>~9 km</Txt>
      </AbsoluteFill>
      <Leader from={F.lake} x1={lx} y1={ly} x2={lx + (v ? 110 : 240)} y2={ly - (v ? 150 : 110)} label="Lake Cheko" />
      <HighlightTag from={F.crater3} x={W * 0.5} y={H * (v ? 0.84 : 0.9)} text="CRATER?" to={F.dispute} />
      <HighlightTag from={F.dispute} x={W * 0.5} y={H * (v ? 0.84 : 0.9)} text="DISPUTED" />
      <Fine text="Map simplified" />
    </>
  );
};

// ---------------------------------------------------------------- 9–10. The skimmer, over a real Earth

const EARTH = "img/betelgeuse-earth.jpg"; // Blue Marble, Apollo 17, 1200×1200 (PD)

// A smooth shallow pass: x across the frame, dipping toward the limb and climbing away.
const skimPath = (t: number, W: number, H: number, low: number) => {
  const x = 0.04 * W + t * 0.92 * W;
  const y = H * 0.2 + (low - H * 0.2) * (1 - Math.pow(2 * t - 1, 2));
  return [x, y] as const;
};

const Rock: React.FC<{ x: number; y: number; s: number; rot: number }> = ({ x, y, s, rot }) => (
  <g transform={`translate(${x} ${y}) rotate(${rot}) scale(${s})`}>
    <path d="M -22 -6 L -10 -20 L 8 -18 L 22 -6 L 20 10 L 4 20 L -14 16 L -24 4 Z" fill="#8d8f96" stroke="#2a2b30" strokeWidth={2} />
    <path d="M -10 -8 L 2 -12 L 10 -2 L 0 6 Z" fill="#b8bac2" opacity={0.7} />
  </g>
);

const Skim: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const R = v ? W * 2.2 : W * 1.3; // Earth's radius on screen
  const ex = W * 0.5;
  const ey = H * (v ? 0.62 : 0.7) + R; // limb at ~0.62H
  const limb = ey - R;
  const atm = v ? 110 : 80; // atmosphere band, hugely exaggerated
  const low = limb - atm * 0.25;
  const t = inOut(ramp(f, F.model, F.orbit - 6));
  const draw = t;
  const [rx, ry] = skimPath(t, W, H, low);
  const ahead = skimPath(Math.min(1, t + 0.01), W, H, low);
  const heading = (Math.atan2(ahead[1] - ry, ahead[0] - rx) * 180) / Math.PI;
  const inAir = ry > limb - atm;
  const pathD = Array.from({ length: 61 }, (_, k) => {
    const [x, y] = skimPath((k / 60) * draw, W, H, low);
    return `${k ? "L" : "M"} ${x.toFixed(1)} ${y.toFixed(1)}`;
  }).join(" ");
  const shock = ramp(f, F.shock, F.shock + 40);
  const out = ramp(f, F.orbit - 4, F.orbit + 18);
  const rot = f * 0.03;
  return (
    <>
      <Night />
      <Stars vx={-0.6} vy={0.08} />
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <div style={{ position: "absolute", left: ex - R, top: ey - R, width: R * 2, height: R * 2, borderRadius: "50%", overflow: "hidden", boxShadow: `0 0 ${atm}px ${atm * 0.35}px rgba(110,170,255,0.55)` }}>
          <Img src={staticFile(EARTH)} style={{ width: "100%", height: "100%", objectFit: "cover", rotate: `${rot}deg`, scale: "1.08" }} />
        </div>
        <Svg>
          <circle cx={ex} cy={ey} r={R + atm} fill="none" stroke="#8cc0ff" strokeOpacity={0.35} strokeWidth={2} strokeDasharray="8 10" />
          <path d={pathD} fill="none" stroke={COLOR.highlight} strokeWidth={4} strokeDasharray="14 12" opacity={0.9} />
          {inAir ? (
            <g transform={`translate(${rx} ${ry}) rotate(${heading})`}>
              <path d={`M 10 0 L -180 -46 L -180 46 Z`} fill="#ffb46a" opacity={0.28} />
              <path d={`M 6 0 L -90 -16 L -90 16 Z`} fill="#fff1c8" opacity={0.6} />
            </g>
          ) : null}
          {f >= F.shock
            ? [0, 1, 2].map((i) => {
                const k = Math.max(0, shock - i * 0.18);
                return k > 0 && k < 1 ? <circle key={i} cx={W * 0.5} cy={low} r={20 + k * atm * 2.2} fill="none" stroke="#ffd27a" strokeWidth={4} opacity={0.6 * (1 - k)} /> : null;
              })
            : null}
          <Rock x={rx} y={ry} s={v ? 1.5 : 1.2} rot={f * 2} />
          <line x1={W * 0.5} y1={limb} x2={W * 0.5} y2={low} stroke="#fff" strokeWidth={3} opacity={ramp(f, F.dipping, F.dipping + 8)} />
        </Svg>
        <Txt x={W * 0.05} y={limb - atm - (v ? 50 : 40)} size={v ? 34 : 28} o={0.85 * ramp(f, F.skimmed, F.skimmed + 10)} color="#bcd9ff">
          Atmosphere
        </Txt>
        <Leader from={F.iron} to={F.dipping - 4} x1={rx} y1={ry} x2={W * 0.55} y2={H * 0.3} label="Iron asteroid" />
        <HighlightTag from={F.fifteen} to={F.flew} x={W * 0.5} y={H * (v ? 0.3 : 0.28)} text="LOWEST POINT: 10–15 KM" />
        <HighlightTag from={F.flew} to={F.orbit - 4} x={W * 0.6} y={H * (v ? 0.3 : 0.28)} text="BACK OUT TO SPACE" />
      </AbsoluteFill>
      <Orbit o={out} />
      <Fine text="3D illustration, not to scale. Earth: NASA / Apollo 17" />
    </>
  );
};

// Zoomed all the way out: the Sun, Earth's orbit and the rock on its own orbit, crossing it.
const Orbit: React.FC<{ o: number }> = ({ o }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  if (o <= 0) return null;
  const cx = W * 0.5;
  const cy = H * (v ? 0.52 : 0.55);
  const r = v ? W * 0.32 : H * 0.3;
  const a = f * 0.012;
  const ea = a * 1.0;
  const ra = a * 0.82 + 0.25;
  const e = 0.35;
  const rk = (th: number) => [cx + r * 1.15 * Math.cos(th) - r * 0.35, cy + r * 0.85 * Math.sin(th)] as const;
  const [kx, ky] = rk(ra);
  return (
    <AbsoluteFill style={{ opacity: o, scale: `${1.3 - 0.3 * o}` }}>
      <Svg>
        <defs>
          <radialGradient id="tgSun">
            <stop offset="0" stopColor="#fff3c4" />
            <stop offset="0.5" stopColor="#ffc24a" />
            <stop offset="1" stopColor="#ff8a1a" stopOpacity="0" />
          </radialGradient>
        </defs>
        <circle cx={cx} cy={cy} r={70} fill="url(#tgSun)" />
        <circle cx={cx} cy={cy} r={r} fill="none" stroke="#8cc0ff" strokeOpacity={0.5} strokeWidth={3} />
        <ellipse cx={cx - r * 0.35} cy={cy} rx={r * 1.15} ry={r * 0.85} fill="none" stroke={COLOR.highlight} strokeWidth={3} strokeDasharray="12 10" opacity={e + 0.5} />
        <circle cx={cx + r * Math.cos(ea)} cy={cy + r * Math.sin(ea)} r={14} fill="#4d8fe0" />
        <Rock x={kx} y={ky} s={0.7} rot={f * 2} />
      </Svg>
      <Leader from={F.orbit + 6} x1={kx} y1={ky} x2={kx + (v ? -80 : 220)} y2={ky - (v ? 260 : 160)} label="Orbit around the Sun" sub="in the proposed model" />
    </AbsoluteFill>
  );
};

// The 2020 proposal, introduced over a slowly turning real Earth.
const Proposal: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const d = v ? W * 0.9 : H * 0.72;
  const z = 1 + 0.12 * inOut(ramp(f, F.then - X, F.model));
  return (
    <>
      <Night />
      <Stars vx={-0.3} />
      <div style={{ position: "absolute", left: W / 2 - d / 2, top: H * (v ? 0.56 : 0.58) - d / 2, width: d, height: d, borderRadius: "50%", overflow: "hidden", scale: `${z}`, boxShadow: "0 0 80px 20px rgba(110,170,255,0.35)" }}>
        <Img src={staticFile(EARTH)} style={{ width: "100%", height: "100%", objectFit: "cover", rotate: `${f * 0.08}deg`, scale: "1.06" }} />
      </div>
      <HighlightTag from={F.y2020} x={W * 0.5} y={H * (v ? 0.86 : 0.9)} text="Khrennikov et al., MNRAS" />
      <Fine text="Earth: NASA / Apollo 17" />
    </>
  );
};

// ---------------------------------------------------------------- 11. Two suspects

const Suspects: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k1 = useSpring(F.explain - 6, 14);
  const k2 = useSpring(F.explain + 2, 14);
  const lit = ramp(f, F.remains, F.remains + 8);
  const card = (x: number, k: number, title: string, sub: string, hi: number, icon: React.ReactNode) => (
    <div
      style={{
        position: "absolute",
        left: x,
        top: H * (v ? 0.3 : 0.28),
        width: v ? W * 0.4 : W * 0.3,
        height: v ? H * 0.42 : H * 0.55,
        background: "rgba(255,255,255,0.06)",
        border: `4px solid ${hi > 0 ? COLOR.highlight : "rgba(255,255,255,0.35)"}`,
        borderRadius: 18,
        translate: `0 ${(1 - Math.min(1, k)) * 80}px`,
        opacity: Math.min(1, k * 1.5),
        display: "flex",
        flexDirection: "column",
        alignItems: "center",
        justifyContent: "space-between",
        padding: "36px 16px",
        boxSizing: "border-box",
        fontFamily: CAPTION,
        fontWeight: 900,
        color: COLOR.white,
        textAlign: "center",
      }}
    >
      <svg width={v ? 340 : 240} height={v ? 340 : 240} viewBox="-100 -100 200 200" style={{ overflow: "hidden" }}>{icon}</svg>
      <div>
        <div style={{ fontSize: v ? 58 : 46, textTransform: "uppercase" }}>{title}</div>
        <div style={{ fontSize: v ? 34 : 28, opacity: 0.85, marginTop: 8 }}>{sub}</div>
      </div>
    </div>
  );
  const burst = (
    <g>
      <line x1={-95} y1={80} x2={95} y2={80} stroke="#fff" strokeWidth={4} />
      {[-70, -8, 8, 70].map((x, i) => (
        <line key={i} x1={x} y1={80} x2={Math.abs(x) > 20 ? x + Math.sign(x) * 22 : x} y2={Math.abs(x) > 20 ? 72 : 52} stroke="#d9c8a0" strokeWidth={5} strokeLinecap="round" />
      ))}
      <circle cx={0} cy={-25} r={30 + 5 * Math.sin(f / 6)} fill="#ffb54a" />
      {[0, 1].map((i) => {
        const k = ((f / 40 + i * 0.5) % 1);
        return <circle key={i} cx={0} cy={-25} r={34 + 60 * k} fill="none" stroke="#ffd27a" strokeWidth={4} opacity={0.8 * (1 - k)} />;
      })}
    </g>
  );
  const pk = (f / 70) % 1;
  const pass = (
    <g>
      <path d="M -120 150 Q 0 30 120 150" fill="#2b5ea0" stroke="#8cc0ff" strokeWidth={4} />
      <path d="M -95 -80 Q 0 150 95 -80" fill="none" stroke={COLOR.highlight} strokeWidth={5} strokeDasharray="12 10" />
      <circle cx={-95 + 190 * pk} cy={-80 + 230 * 2 * pk * (1 - pk)} r={10} fill="#d7d9e0" stroke="#2a2b30" strokeWidth={3} />
    </g>
  );
  return (
    <>
      <Night />
      <Stars vx={-0.15} o={0.6} />
      {card(W * (v ? 0.07 : 0.17), k1, "Airburst", "NASA's account", lit, burst)}
      {card(W * (v ? 0.53 : 0.53), k2, "Skimmer", "Proposed, 2020", 0, pass)}
      <Txt x={W * (v ? 0.73 : 0.68)} y={H * (v ? 0.74 : 0.86)} size={v ? 32 : 26} align="center" o={ramp(f, F.explain, F.explain + 8)}>
        Would explain:
      </Txt>
      <Txt x={W * (v ? 0.73 : 0.68)} y={H * (v ? 0.74 : 0.86) + (v ? 40 : 32)} size={v ? 32 : 26} align="center" o={ramp(f, F.fragment, F.fragment + 8)}>
        no crater, no fragments
      </Txt>
    </>
  );
};

// ---------------------------------------------------------------- 12. The question

const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = useSpring(F.which, 12);
  return (
    <>
      <Photo src={FELLED} aspect={684 / 455} a={F.which - X} b={F.end + 30} z0={1.15} z1={1.3} x0={0.6} x1={0.5} top={0.45} fill={1} dim={0.35} />
      {f >= F.which ? (
        <div
          style={{
            position: "absolute",
            left: v ? W * 0.08 : W * 0.25,
            right: v ? W * 0.08 : W * 0.25,
            top: v ? H * 0.7 : H * 0.68,
            padding: v ? "30px 36px" : "22px 28px",
            background: COLOR.highlight,
            color: COLOR.ink,
            borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
            fontFamily: CAPTION,
            fontWeight: 900,
            fontSize: v ? 64 : 48,
            lineHeight: 1.1,
            textAlign: "center",
            scale: `${0.85 + 0.15 * Math.min(1, k)}`,
            opacity: Math.min(1, k * 1.5),
            boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
          }}
        >
          Airburst or skimmer?
        </div>
      ) : null}
      <Fine text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.early - X}><Hook /></Shot>
    <Shot a={F.early - X} b={F.blast - X}><Globe /></Shot>
    <Shot a={F.blast - X} b={F.afterwards - X}><Area /></Shot>
    <Shot a={F.afterwards - X} b={F.scientist - X}><Glow /></Shot>
    <Shot a={F.scientist - X} b={F.but - X}><Kulik /></Shot>
    <Shot a={F.but - X} b={F.clues - X}><Standing /></Shot>
    <Shot a={F.clues - X} b={F.lake - X}><Airburst /></Shot>
    <Shot a={F.lake - X} b={F.then - X}><Lake /></Shot>
    <Shot a={F.then - X} b={F.model - X}><Proposal /></Shot>
    <Shot a={F.model - X} b={F.explain - X}><Skim /></Shot>
    <Shot a={F.explain - X} b={F.which - X}><Suspects /></Shot>
    <Shot a={F.which - X} b={F.end + 30}><Ask /></Shot>

    <HeadlineBox line1="Siberia, 1908" line2="What caused this?" from={F.hookBlast + 10} to={F.early - X} />
    <HeadlineBox line1="30 June 1908" line2="Siberia" from={F.early - X} to={F.blast - X} />
    <HeadlineBox line1="Trees down across" line2="2,150 km²" from={F.blast - X} to={F.afterwards - X} />
    <HeadlineBox line1="Afterwards," line2="a glowing sky" from={F.afterwards - X} to={F.scientist - X} />
    <HeadlineBox line1="19 years later" line2="no crater" from={F.scientist - X} to={F.but - X} />
    <HeadlineBox line1="The clue:" line2="trees left standing" from={F.but - X} to={F.clues - X} />
    <HeadlineBox line1="NASA's account:" line2="an airburst" from={F.clues - X} to={F.lake - X} />
    <HeadlineBox line1="A crater" line2="after all?" from={F.lake - X} to={F.then - X} />
    <HeadlineBox line1="Proposed, 2020" line2="Did it ever land?" from={F.then - X} to={F.model - X} />
    <HeadlineBox line1="The skimmer" line2="a proposed model" from={F.model - X} to={F.explain - X} />
    <HeadlineBox line1="Two suspects" line2="one forest" from={F.explain - X} to={F.which - X} />
  </AbsoluteFill>
);

export const tunguska: Short = {
  slug: "tunguska",
  title: "Tunguska: the explosion that left no crater",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.25 },
    { at: F.hookBlast, name: "rumble", volume: 0.4 },
    { at: F.fireball - 6, name: "whoosh", volume: 0.2 },
    { at: F.flash, name: "rumble", volume: 0.35 },
    { at: F.blast, name: "thud", volume: 0.2 },
    { at: F.found, name: "thud", volume: 0.25 },
    { at: F.piece, name: "thud", volume: 0.25 },
    { at: F.air, name: "rumble", volume: 0.25 },
    { at: F.crater3, name: "pop", volume: 0.2 },
    { at: F.skimmed, name: "whoosh", volume: 0.25 },
    { at: F.flew, name: "whoosh", volume: 0.18 },
    { at: F.which, name: "pop", volume: 0.2 },
  ],
};
