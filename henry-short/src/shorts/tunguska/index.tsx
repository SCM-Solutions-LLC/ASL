import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, random, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { HeadlineBox, HighlightTag, Leader, SmallPrint } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/tunguska.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";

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
  early: at("early"),
  flash: at("flash"),
  blast: at("blast"),
  thousand: at("thousand"),
  afterwards: at("afterwards"),
  europe: at("europe"),
  scientist: at("scientist"),
  y1927: at("1927"),
  kulik: at("kulik"),
  found: at("found", 0),
  piece: at("piece", 0),
  but: at("but"),
  centre: at("centre"),
  standing: at("standing"),
  telegraph: at("telegraph"),
  clues: at("clues"),
  air: at("air"),
  ten: at("ten", 0),
  nasa: at("nasa's", 0),
  exploded: at("exploded"),
  lake: at("lake"),
  crater3: at("crater", 2),
  dispute: at("dispute"),
  then: at("then", 1),
  y2020: at("2020"),
  stranger: at("stranger"),
  what: at("what"),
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

// An old photograph, in two layers for depth: a blurred, darkened fill behind, and the sharp print in
// front with its own slow camera move (zoom z0→z1, drifting from (x0,y0) to (x1,y1) as fractions).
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
  fill?: number; // fraction of the frame width the print covers
  top?: number; // print centre as a fraction of H
  dim?: number;
  shade?: number; // darkens the top of the print so white labels read over a bright sky
}> = ({ src, aspect, a, b, z0 = 1, z1 = 1.12, x0 = 0.5, x1 = 0.5, y0 = 0.5, y1 = 0.5, fill = 1.0, top = 0.5, dim = 0, shade = 0 }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const t = inOut(ramp(f, a, b));
  const z = z0 + (z1 - z0) * t;
  const ox = x0 + (x1 - x0) * t;
  const oy = y0 + (y1 - y0) * t;
  const [w, h] = box(W, H, v, aspect, fill);
  const sepia = "sepia(0.55) contrast(1.08) brightness(0.95)";
  return (
    <AbsoluteFill style={{ background: "#0c0a08" }}>
      <Img
        src={staticFile(src)}
        style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${sepia} blur(28px) brightness(0.45)`, scale: `${1.1 + 0.06 * t}` }}
      />
      <div
        style={{
          position: "absolute",
          left: W / 2 - w / 2,
          top: H * top - h / 2,
          width: w,
          height: h,
          overflow: "hidden",
          boxShadow: "0 30px 90px rgba(0,0,0,0.6)",
          WebkitMaskImage: "linear-gradient(to bottom, transparent, black 7%, black 93%, transparent), linear-gradient(to right, transparent, black 6%, black 94%, transparent)",
          WebkitMaskComposite: "source-in",
          maskImage: "linear-gradient(to bottom, transparent, black 7%, black 93%, transparent)",
        }}
      >
        <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: sepia, transformOrigin: `${ox * 100}% ${oy * 100}%`, scale: `${z}` }} />
        {shade > 0 ? <AbsoluteFill style={{ background: `linear-gradient(to bottom, rgba(0,0,0,${shade}), transparent 55%)` }} /> : null}
      </div>
      <Vignette />
      <Grain />
      {dim > 0 ? <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} /> : null}
    </AbsoluteFill>
  );
};

// The print's box: in 9:16 the full width and half the height (the picture is cropped to fill it); in
// 16:9 a framed print at its own aspect.
const box = (W: number, H: number, v: boolean, aspect: number, fill: number) =>
  (v ? [W * fill, H * 0.5 * fill] : [W * fill * 0.62, (W * fill * 0.62) / aspect]) as [number, number];

// Where a point (u, v as fractions of the picture) lands on screen at zoom 1, for leader lines.
const photoPoint = (W: number, H: number, v: boolean, aspect: number, u: number, vv: number, fill = 1, top = 0.5) => {
  const [w, h] = box(W, H, v, aspect, fill);
  const k = Math.max(w / aspect, h); // cover: the picture's drawn height
  const iw = k * aspect;
  const ih = k;
  return [W / 2 - iw / 2 + u * iw, H * top - ih / 2 + vv * ih] as const;
};

// ---------------------------------------------------------------- 1. Hook: the felled forest

const FELLED = "img/tunguska/kulik-felled-trees.jpg"; // 684×455
const STANDING = "img/tunguska/kulik-telegraph-trees.jpg"; // 544×433

const Hook: React.FC = () => (
  <>
    <Photo src={FELLED} aspect={684 / 455} a={0} b={F.early} z0={1.0} z1={1.18} x0={0.5} x1={0.62} top={0.55} fill={1} />
    <SmallPrint text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
  </>
);

// ---------------------------------------------------------------- 2. 30 June 1908: a globe, a fireball, a flash

// Orthographic projection about (lon0, lat0), radius r, centre (cx, cy). Returns null on the far side.
const ortho = (lon: number, lat: number, lon0: number, lat0: number, r: number, cx: number, cy: number) => {
  const d = Math.PI / 180;
  const cosc = Math.sin(lat0 * d) * Math.sin(lat * d) + Math.cos(lat0 * d) * Math.cos(lat * d) * Math.cos((lon - lon0) * d);
  if (cosc < 0) return null;
  const x = r * Math.cos(lat * d) * Math.sin((lon - lon0) * d);
  const y = r * (Math.cos(lat0 * d) * Math.sin(lat * d) - Math.sin(lat0 * d) * Math.cos(lat * d) * Math.cos((lon - lon0) * d));
  return [cx + x, cy - y] as const;
};

const PIN = { lon: 101.9, lat: 60.9 }; // Kulikovskii forestfall centre, 60°53' N, 101°54' E

const Globe: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const r = v ? W * 0.44 : H * 0.36;
  const cx = W * (v ? 0.5 : 0.58);
  const cy = H * (v ? 0.52 : 0.55);
  const lon0 = 70 + 26 * inOut(ramp(f, F.early - X, F.flash));
  const lat0 = 40 + 14 * inOut(ramp(f, F.early - X, F.flash));
  const line = (pts: (readonly [number, number] | null)[]) => {
    let d = "";
    let pen = false;
    for (const p of pts) {
      if (!p) { pen = false; continue; }
      d += `${pen ? "L" : "M"} ${p[0].toFixed(1)} ${p[1].toFixed(1)} `;
      pen = true;
    }
    return d;
  };
  const merid = Array.from({ length: 12 }, (_, i) => line(Array.from({ length: 61 }, (_, k) => ortho(i * 30, -90 + k * 3, lon0, lat0, r, cx, cy))));
  const paral = [-60, -30, 0, 30, 60].map((la) => line(Array.from({ length: 121 }, (_, k) => ortho(-180 + k * 3, la, lon0, lat0, r, cx, cy))));
  const pin = ortho(PIN.lon, PIN.lat, lon0, lat0, r, cx, cy) ?? [cx, cy];
  // The fireball: a streak that falls toward the pin, ending on "flash".
  const tf = inOut(ramp(f, F.early + 6, F.flash));
  const sx = pin[0] - W * 0.55 * (1 - tf);
  const sy = pin[1] - H * 0.32 * (1 - tf);
  const flash = interpolate(f, [F.flash, F.flash + 4, F.flash + 26], [0, 1, 0], clamp);
  const ring = ramp(f, F.flash, F.flash + 40);
  return (
    <>
      <Night />
      <Stars vx={-0.25} />
      <Svg>
        <defs>
          <radialGradient id="tgGlobe" cx="40%" cy="35%" r="70%">
            <stop offset="0" stopColor="#24406e" />
            <stop offset="1" stopColor="#0a1426" />
          </radialGradient>
          <radialGradient id="tgFire">
            <stop offset="0" stopColor="#fff6d8" />
            <stop offset="0.35" stopColor="#ffc35a" stopOpacity="0.9" />
            <stop offset="1" stopColor="#ff6a2a" stopOpacity="0" />
          </radialGradient>
        </defs>
        <circle cx={cx} cy={cy} r={r * 1.04} fill="#4d8fe0" opacity={0.18} />
        <circle cx={cx} cy={cy} r={r} fill="url(#tgGlobe)" />
        <g stroke="#9fc2ff" strokeOpacity={0.28} strokeWidth={1.6} fill="none">
          {merid.map((d, i) => <path key={`m${i}`} d={d} />)}
          {paral.map((d, i) => <path key={`p${i}`} d={d} />)}
        </g>
        {f >= F.early + 6 && f < F.flash + 2 ? (
          <g>
            <line x1={sx - W * 0.18} y1={sy - H * 0.105} x2={sx} y2={sy} stroke="#ffd27a" strokeWidth={10} strokeLinecap="round" opacity={0.35} />
            <line x1={sx - W * 0.09} y1={sy - H * 0.052} x2={sx} y2={sy} stroke="#fff1c4" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
            <circle cx={sx} cy={sy} r={34} fill="url(#tgFire)" />
          </g>
        ) : null}
        {f >= F.flash ? <circle cx={pin[0]} cy={pin[1]} r={20 + r * 0.5 * ring} fill="none" stroke="#ffd27a" strokeWidth={4} opacity={1 - ring} /> : null}
      </Svg>
      <Leader from={F.early + 4} x1={pin[0]} y1={pin[1]} x2={pin[0] + (v ? -150 : 220)} y2={pin[1] + (v ? 330 : -120)} label="Tunguska, Siberia" sub="30 June 1908, ~7:15 a.m. local time" />
      <AbsoluteFill style={{ background: "#fffbe8", opacity: flash }} />
      <SmallPrint text="Globe simplified" />
    </>
  );
};

// ---------------------------------------------------------------- 3. The fallen area, from above

// A butterfly-ish outline about (0,0), unit size; the area where trees fell, simplified.
const wing = (a: number) => 1 + 0.32 * Math.cos(2 * a - 0.5) + 0.12 * Math.cos(4 * a);
const TREES = (() => {
  const out: { x: number; y: number; d: number; a: number }[] = [];
  for (let i = 0; i < 520; i++) {
    const a = random(`a${i}`) * Math.PI * 2;
    const d = Math.sqrt(random(`d${i}`)) * wing(a) * 0.98;
    out.push({ x: Math.cos(a) * d, y: Math.sin(a) * d, d, a });
  }
  return out;
})();

const Area: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const s = v ? W * 0.34 : H * 0.36;
  const cx = W * 0.5;
  const cy = H * (v ? 0.52 : 0.56);
  const wave = ramp(f, F.blast, F.blast + 50) * 1.45; // the shock front, in shape units
  const tilt = 52 + 6 * ramp(f, F.blast - X, F.afterwards); // a slow 3D tilt of the ground plane
  const rot = -8 + 14 * ramp(f, F.blast - X, F.afterwards);
  const outline = Array.from({ length: 181 }, (_, k) => {
    const a = (k / 180) * Math.PI * 2;
    return `${k ? "L" : "M"} ${(Math.cos(a) * wing(a) * s).toFixed(1)} ${(Math.sin(a) * wing(a) * s).toFixed(1)}`;
  }).join(" ");
  const draw = ramp(f, F.thousand - 10, F.thousand + 20);
  return (
    <>
      <Night warm />
      <Stars vx={-0.1} o={0.5} />
      <div style={{ position: "absolute", inset: 0, perspective: 1600 }}>
        <div style={{ position: "absolute", inset: 0, transform: `rotateX(${tilt}deg) rotateZ(${rot}deg)`, transformOrigin: `${cx}px ${cy}px` }}>
          <Svg>
            <g transform={`translate(${cx} ${cy})`}>
              <circle r={s * 1.55} fill="#1a2418" opacity={0.6} />
              {TREES.map((t, i) => {
                const hit = t.d < wave;
                const fall = hit && t.d > 0.16 ? ease(ramp(wave, t.d, t.d + 0.12)) : 0;
                const len = 22;
                const x = t.x * s;
                const y = t.y * s;
                return fall > 0 ? (
                  <line key={i} x1={x} y1={y} x2={x + Math.cos(t.a) * len * fall} y2={y + Math.sin(t.a) * len * fall} stroke={hit ? "#c9b48a" : "#5e7a52"} strokeWidth={3} strokeLinecap="round" />
                ) : (
                  <circle key={i} cx={x} cy={y} r={4} fill={t.d <= 0.16 && hit ? "#c9b48a" : "#5e7a52"} />
                );
              })}
              {wave > 0 && wave < 1.45 ? <circle r={wave * s} fill="none" stroke="#ffd27a" strokeWidth={4} opacity={0.6 * (1 - wave / 1.45)} /> : null}
              <path d={outline} fill="none" stroke={COLOR.highlight} strokeWidth={5} strokeDasharray="6000" strokeDashoffset={6000 * (1 - draw)} />
            </g>
          </Svg>
        </div>
      </div>
      <HighlightTag from={F.thousand} x={W * 0.5} y={H * (v ? 0.76 : 0.86)} text="2,150 km²" />
      <Txt x={W * 0.5} y={H * (v ? 0.76 : 0.86) + (v ? 50 : 40)} size={v ? 38 : 30} align="center" o={ramp(f, F.thousand + 6, F.thousand + 14)}>
        Area where trees fell
      </Txt>
      <SmallPrint text="Shape simplified" />
    </>
  );
};

// ---------------------------------------------------------------- 4. Europe's glowing night sky

const Glow: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const g = ramp(f, F.afterwards, F.europe + 30);
  const sway = Math.sin(f / 30) * 0.03;
  // A low skyline of roofs and a church spire, as a silhouette (illustration).
  const ground = H * (v ? 0.7 : 0.74);
  const roofs = Array.from({ length: 14 }, (_, i) => {
    const w = W / 12;
    const x = (i - 1) * w + ((f * 0.25) % w);
    const h = 60 + random(`r${i}`) * 90;
    return `M ${x} ${ground} L ${x} ${ground - h} L ${x + w * 0.5} ${ground - h - 50} L ${x + w} ${ground - h} L ${x + w} ${ground}`;
  }).join(" ");
  return (
    <>
      <AbsoluteFill
        style={{
          background: `linear-gradient(to top, rgba(255,170,90,${0.15 + 0.55 * g}) 0%, rgba(240,120,150,${0.1 + 0.35 * g}) ${30 + sway * 100}%, rgba(60,80,150,${0.2 + 0.3 * g}) 60%, ${COLOR.night} 100%)`,
        }}
      />
      <Stars vx={-0.15} o={1 - 0.6 * g} />
      <Svg>
        <path d={roofs} fill="#07080c" />
        <rect x={0} y={ground} width={W} height={H - ground} fill="#07080c" />
        <path d={`M ${W * 0.7} ${ground} L ${W * 0.7} ${ground - 200} L ${W * 0.715} ${ground - 330} L ${W * 0.73} ${ground - 200} L ${W * 0.73} ${ground}`} fill="#07080c" />
      </Svg>
      <Leader from={F.europe} x1={W * 0.32} y1={ground - (v ? 330 : 240)} x2={W * 0.5} y2={H * (v ? 0.34 : 0.3)} label="Sky glowed over Europe" />
      <SmallPrint text="Illustration" />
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
      <Photo src={FELLED} aspect={684 / 455} a={F.scientist - X} b={F.but} z0={1.25} z1={1.05} x0={0.3} x1={0.45} y0={0.6} y1={0.5} top={0.58} fill={1} />
      <HighlightTag from={F.y1927} x={W * 0.5} y={H * (v ? 0.2 : 0.3)} text="1927" />
      <Txt x={W * 0.5} y={H * (v ? 0.2 : 0.3) + (v ? 55 : 45)} size={v ? 44 : 34} align="center" o={ramp(f, F.kulik, F.kulik + 8)}>
        Leonid Kulik
      </Txt>
      <Txt x={W * 0.5} y={H * (v ? 0.2 : 0.3) + (v ? 108 : 86)} size={v ? 34 : 26} align="center" o={ramp(f, F.kulik + 4, F.kulik + 12)}>
        First expedition to reach the site
      </Txt>
      {stamp(k1, H * (v ? 0.45 : 0.56), "No crater")}
      {stamp(k2, H * (v ? 0.55 : 0.72), "No fragments")}
      <SmallPrint text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
    </>
  );
};

// ---------------------------------------------------------------- 6. The clue: trees left standing

const Standing: React.FC = () => {
  const { W, H, v } = useP();
  const asp = 544 / 433;
  const [px, py] = photoPoint(W, H, v, asp, 0.42, 0.42, 1.0, 0.52);
  return (
    <>
      <Photo src={STANDING} aspect={asp} a={F.but - X} b={F.clues} z0={1.0} z1={1.15} x0={0.42} x1={0.42} y0={0.42} y1={0.42} top={0.52} fill={1.0} shade={0.75} />
      <Leader from={F.centre} x1={px} y1={py} x2={px + (v ? 140 : 260)} y2={py - (v ? 260 : 200)} label="Epicentre" sub="Trees left standing" />
      <HighlightTag from={F.telegraph} x={W * 0.5} y={H * (v ? 0.8 : 0.86)} text="LIKE TELEGRAPH POLES" />
      <SmallPrint text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
    </>
  );
};

// ---------------------------------------------------------------- 7. Airburst, side view

const SIDE = Array.from({ length: 18 }, (_, i) => ({ u: (i + 0.5) / 18 - 0.5, h: 0.8 + random(`h${i}`) * 0.4 }));

const Airburst: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const ground = H * (v ? 0.72 : 0.8);
  const bx = W * 0.5;
  const by = H * (v ? 0.36 : 0.3);
  const boom = F.air;
  const shock = ramp(f, boom, boom + 45);
  const R = (ground - by) * 2.2 * shock;
  const pan = 1 + 0.06 * ramp(f, F.clues - X, F.lake);
  return (
    <>
      <Night warm />
      <Stars vx={-0.12} o={0.6} />
      <AbsoluteFill style={{ scale: `${pan}`, transformOrigin: `50% ${(ground / H) * 100}%` }}>
        <Svg>
          <defs>
            <radialGradient id="tgBurst">
              <stop offset="0" stopColor="#fff8e0" />
              <stop offset="0.4" stopColor="#ffb54a" stopOpacity="0.85" />
              <stop offset="1" stopColor="#ff5a20" stopOpacity="0" />
            </radialGradient>
          </defs>
          <rect x={0} y={ground} width={W} height={H - ground} fill="#141a12" />
          {/* altitude marker */}
          <line x1={W * 0.12} y1={by} x2={W * 0.12} y2={ground} stroke="#fff" strokeWidth={3} strokeDasharray="10 10" opacity={ramp(f, F.ten - 6, F.ten + 6)} />
          <line x1={W * 0.1} y1={by} x2={W * 0.14} y2={by} stroke="#fff" strokeWidth={3} opacity={ramp(f, F.ten - 6, F.ten + 6)} />
          {f >= boom ? <circle cx={bx} cy={by} r={R} fill="none" stroke="#ffd27a" strokeWidth={6} opacity={0.7 * (1 - shock)} /> : null}
          {f >= boom ? <circle cx={bx} cy={by} r={60 + 160 * Math.min(1, shock * 2)} fill="url(#tgBurst)" opacity={1 - 0.7 * shock} /> : null}
          {f < boom ? <circle cx={bx - (W * 0.4) * (1 - ramp(f, F.clues - X, boom))} cy={by - H * 0.2 * (1 - ramp(f, F.clues - X, boom))} r={18} fill="#ffcf7a" /> : null}
          {SIDE.map((t, i) => {
            const x = bx + t.u * W * 0.98;
            const dist = Math.hypot(x - bx, ground - by);
            const reached = R >= dist;
            const near = Math.abs(t.u) < 0.1;
            const fall = reached && !near ? ease(ramp(f, boom + (dist / ((ground - by) * 2.2)) * 45, boom + (dist / ((ground - by) * 2.2)) * 45 + 10)) : 0;
            const ang = Math.sign(t.u) * 88 * fall;
            const th = (v ? 150 : 110) * t.h;
            const stripped = reached && near;
            return (
              <g key={i} transform={`translate(${x} ${ground}) rotate(${ang})`}>
                <line x1={0} y1={0} x2={0} y2={-th} stroke="#8a7458" strokeWidth={7} />
                {!stripped ? <path d={`M ${-26} ${-th * 0.35} L 0 ${-th - 20} L 26 ${-th * 0.35} Z`} fill="#3f6a3a" /> : null}
              </g>
            );
          })}
        </Svg>
      </AbsoluteFill>
      <Leader from={F.air} x1={bx} y1={by} x2={bx + (v ? 140 : 260)} y2={by - (v ? 200 : 120)} label="Airburst" sub="~10 km up" />
      <SmallPrint text="Diagram, not to scale" />
    </>
  );
};

// ---------------------------------------------------------------- 8. Lake Cheko

const Lake: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const cx = W * 0.5;
  const cy = H * (v ? 0.56 : 0.66);
  const km = v ? 56 : 48; // px per km
  // Azimuth ~348° (clockwise from north), ~9 km.
  const az = (348 * Math.PI) / 180;
  const lx = cx + Math.sin(az) * 9 * km;
  const ly = cy - Math.cos(az) * 9 * km;
  const z = 1 + 0.1 * inOut(ramp(f, F.lake - X, F.then));
  const scale = ramp(f, F.lake + 10, F.lake + 30);
  return (
    <>
      <Night warm />
      <AbsoluteFill style={{ scale: `${z}`, transformOrigin: `${(lx / W) * 100}% ${(ly / H) * 100}%` }}>
        <Svg>
          <defs>
            <radialGradient id="tgLand" cx="50%" cy="55%" r="65%">
              <stop offset="0" stopColor="#24301f" />
              <stop offset="1" stopColor="#0d120c" />
            </radialGradient>
          </defs>
          <rect width={W} height={H} fill="url(#tgLand)" opacity={0.9} />
          {Array.from({ length: 7 }, (_, i) => (
            <circle key={i} cx={cx} cy={cy} r={(i + 1) * km * 2} fill="none" stroke="#fff" strokeOpacity={0.06} strokeWidth={2} />
          ))}
          <path d={`M ${lx - 34} ${ly} q 10 -26 38 -22 q 30 6 26 26 q -6 22 -34 20 q -26 -2 -30 -24 Z`} fill="#3d7fc2" stroke="#9fd0ff" strokeWidth={3} />
          <g transform={`translate(${cx} ${cy})`}>
            <circle r={14} fill={COLOR.highlight} />
            <circle r={30} fill="none" stroke={COLOR.highlight} strokeWidth={3} opacity={0.6} />
          </g>
          {/* scale bar, 9 km, drawn along the line to the lake */}
          <line x1={cx} y1={cy} x2={cx + (lx - cx) * scale} y2={cy + (ly - cy) * scale} stroke="#fff" strokeWidth={4} strokeDasharray="12 10" />
        </Svg>
        <Txt x={cx + 40} y={cy + 10} size={v ? 36 : 30} o={ramp(f, F.lake - X, F.lake + 6)}>Epicentre</Txt>
      </AbsoluteFill>
      <Leader from={F.lake} x1={lx} y1={ly} x2={lx + (v ? 140 : 260)} y2={ly - (v ? 220 : 140)} label="Lake Cheko" sub="~9 km from the centre" />
      <HighlightTag from={F.crater3} x={W * 0.5} y={H * (v ? 0.8 : 0.86)} text="CRATER?" to={F.dispute} />
      <HighlightTag from={F.dispute} x={W * 0.5} y={H * (v ? 0.8 : 0.86)} text="DISPUTED" />
      <SmallPrint text="Map simplified" />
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
        <Leader from={F.iron} to={F.dipping - 4} x1={rx} y1={ry} x2={W * 0.55} y2={H * 0.3} label="Iron asteroid" />
        <HighlightTag from={F.fifteen} to={F.flew} x={W * 0.5} y={H * (v ? 0.3 : 0.28)} text="LOWEST POINT: 10–15 KM" />
        <HighlightTag from={F.flew} to={F.orbit - 4} x={W * 0.6} y={H * (v ? 0.3 : 0.28)} text="BACK OUT TO SPACE" />
      </AbsoluteFill>
      <Orbit o={out} />
      <SmallPrint text="3D illustration, not to scale. Earth: NASA / Apollo 17" />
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
      <SmallPrint text="Earth: NASA / Apollo 17" />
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
      <svg width={v ? 260 : 220} height={v ? 260 : 220} viewBox="-100 -100 200 200">{icon}</svg>
      <div>
        <div style={{ fontSize: v ? 58 : 46, textTransform: "uppercase" }}>{title}</div>
        <div style={{ fontSize: v ? 34 : 28, opacity: 0.85, marginTop: 8 }}>{sub}</div>
      </div>
    </div>
  );
  const burst = (
    <g>
      <line x1={-90} y1={70} x2={90} y2={70} stroke="#fff" strokeWidth={4} />
      <circle cx={0} cy={-30} r={34 + 6 * Math.sin(f / 6)} fill="#ffb54a" opacity={0.9} />
      <circle cx={0} cy={-30} r={60} fill="none" stroke="#ffd27a" strokeWidth={4} opacity={0.6} />
    </g>
  );
  const pass = (
    <g>
      <path d="M -95 -70 Q 0 120 95 -70" fill="none" stroke={COLOR.highlight} strokeWidth={5} strokeDasharray="12 10" strokeDashoffset={-f * 1.5} />
      <line x1={-90} y1={70} x2={90} y2={70} stroke="#fff" strokeWidth={4} />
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
      <SmallPrint text="Photo: Leonid Kulik expedition, 1920s (via NASA)" />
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

    <HeadlineBox line1="Millions of trees down." line2="Where's the crater?" from={0} to={F.early - X} />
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
    { at: F.early + 6, name: "whoosh", volume: 0.2 },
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
