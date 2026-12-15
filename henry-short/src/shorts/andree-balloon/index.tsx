import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox as BrandHeadline } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER, SERIF } from "../../fonts";
import alignment from "../../generated/andree-balloon.alignment.json";
import type { Short } from "../types";

// Andrée's balloon, 1897: three men, a balloon bound for the North Pole, a march over drifting ice, and
// their film developed 33 years later. Told as their story in order (owner, 2026-12-11: "it's about the
// story"). Pictures: Nils Strindberg's own 1897 photographs (developed in 1930), the 11 July 1897 launch
// photo, and one Arctic map from the GEBCO seafloor grid with Natural Earth land
// (tools/andree_maps.py), on which every dot is a position the men wrote down (The Andrée Diaries, 1931).
// The balloon-on-the-ice photo is held back until the film is developed.
//
// VO: Qwen3-TTS channel voice (`npm run tts:qwen -- andree-balloon`) from script/andree-balloon.txt,
// fact-checked in factcheck/andree-balloon.json. No burned-in captions (E5). Credits on screen (A6).
// Built for 9:16; the 16:9 composition uses the same layout scaled and is not the posted cut.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  tookoff: at("flew"),
  vanished: at("home"),
  thirty: at("thirty-three", 0),
  then: at("then"),
  film0: at("film", 0),
  july: at("july"),
  salomon: at("salomon"),
  island0: at("island", 0),
  right: at("right"),
  lose: at("lose"),
  after0: at("stay"),
  frozen: at("frozen"),
  three00: at("hundred", 0),
  alive: at("alive"),
  walking: at("walking"),
  months: at("weeks"),
  kilos: at("kilos"),
  but: at("but", 1),
  march: at("march"),
  faster: at("faster"),
  october: at("october"),
  white: at("white"),
  camp: at("camp", 1),
  notes: at("notes"),
  y1930: at("1930"),
  free: at("free"),
  sealers: at("sealers"),
  two: at("two", 2),
  month: at("month"),
  tins: at("tins"),
  stockholm: at("stockholm"),
  twenty: at("twenty"),
  hauling: at("hauling"),
  tent: at("tent"),
  bear: at("bear", 0),
  balloon: at("balloon", 3),
  ended: at("ended"),
  day: at("day"),
  theories: at("theories"),
  parasites: at("parasites"),
  fumes: at("fumes"),
  attack: at("attack"),
  what: at("which"),
  follow: edit.words[edit.words.length - 1].end + 14, // the card comes up as the closing question ends; nothing is spoken over it
  end: edit.duration,
};

const X = 8; // shot cross-fade, frames
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, fps, v: H > W };
};
const useSpring = (a: number, damping = 14) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f < a ? 0 : spring({ frame: f - a, fps, config: { damping, mass: 0.8 } });
};

const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a - X || f > b + X) return null;
  const i = a <= 0 ? 1 : inOut(ramp(f, a - X, a + X));
  const o = inOut(ramp(f, b, b + X));
  return <AbsoluteFill style={{ opacity: i * (1 - o) }}>{children}</AbsoluteFill>;
};

const Grain: React.FC<{ o?: number }> = ({ o = 0.1 }) => {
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
const Vignette: React.FC<{ k?: number }> = ({ k = 0.55 }) => (
  <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 62% at 50% 50%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />
);

// Blowing snow over the dark cards.
const Snow: React.FC<{ o?: number }> = ({ o = 0.7 }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0, opacity: o }}>
      {Array.from({ length: 120 }, (_, i) => {
        const s = ((i + 3) * 7919) % 10007;
        const sp = 0.6 + (s % 7) / 6;
        const x = (((s % 1000) / 1000) * W - f * 3.2 * sp) % W;
        const y = ((((s * 13) % 1000) / 1000) * H + f * 1.6 * sp) % H;
        return <circle key={i} cx={x < 0 ? x + W : x} cy={y} r={1.2 + (s % 3)} fill="#fff" opacity={0.25 + (s % 5) / 10} />;
      })}
    </svg>
  );
};

const Dark: React.FC = () => <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 60% at 50% 40%, #1a2333, ${COLOR.night} 75%)` }} />;

// An old photograph filling the frame with a slow push and pan. `dev` > 0 runs a darkroom
// "developing" effect: the frame starts black and the picture comes up over `dev` frames from `a`.
const Photo: React.FC<{
  src: string;
  a: number;
  b: number;
  z0?: number;
  z1?: number;
  x0?: number;
  x1?: number;
  y0?: number;
  y1?: number;
  dev?: number;
  dim?: number;
  tone?: string;
  contain?: boolean;
}> = ({ contain = false, src, a, b, z0 = 1.05, z1 = 1.18, x0 = 0.5, x1 = 0.5, y0 = 0.5, y1 = 0.5, dev = 0, dim = 0, tone = "sepia(0.25) contrast(1.15) brightness(1.08)" }) => {
  const f = useCurrentFrame();
  const t = inOut(ramp(f, a - X, b + X));
  const z = z0 + (z1 - z0) * t;
  const d = dev ? inOut(ramp(f, a, a + dev)) : 1;
  return (
    <AbsoluteFill style={{ background: "#0b0a09", overflow: "hidden" }}>
      {contain ? <Img src={staticFile(src)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", scale: "1.2", filter: `${tone} blur(28px) brightness(${0.45 * d})` }} /> : null}
      <Img
        src={staticFile(src)}
        style={{
          position: "absolute",
          width: "100%",
          height: "100%",
          objectFit: contain ? "contain" : "cover",
          objectPosition: `${(x0 + (x1 - x0) * t) * 100}% ${(y0 + (y1 - y0) * t) * 100}%`,
          scale: `${z}`,
          filter: `${tone} brightness(${0.05 + 0.95 * d}) blur(${(1 - d) * 6}px)`,
        }}
      />
      {dev ? <AbsoluteFill style={{ background: "#7a1d12", mixBlendMode: "multiply", opacity: 0.55 * (1 - d) }} /> : null}
      <Vignette />
      <Grain o={0.09} />
      {dim > 0 ? <AbsoluteFill style={{ background: `rgba(0,0,0,${dim})` }} /> : null}
    </AbsoluteFill>
  );
};

// Small print credit, bottom left above the platform caption area.
// Saawan, 15 Dec 2026: no headline boxes and no on-screen credits (credits go in the captions;
// platform captions cover the bottom). Flip these to bring them back.
const SHOW_HEADLINES = false;
const SHOW_CREDITS = false;
const HeadlineBox: typeof BrandHeadline = (p) => (SHOW_HEADLINES ? <BrandHeadline {...p} /> : null);

const Fine: React.FC<{ text: string; from: number; to: number }> = ({ text, from, to }) => {
  const f = useCurrentFrame();
  if (!SHOW_CREDITS) return null;
  const o = Math.min(ramp(f, from - X, from + X), 1 - ramp(f, to, to + X));
  return (
    <div style={{ position: "absolute", left: 56, right: 180, bottom: 330, fontFamily: MARKER, fontSize: 30, lineHeight: 1.15, color: COLOR.white, opacity: 0.92 * o, textShadow: `0 1px 6px ${COLOR.labelShadow}, 0 0 2px ${COLOR.labelShadow}` }}>
      {text}
    </div>
  );
};

// A yellow tag that pops in.
const Tag: React.FC<{ from: number; to?: number; x: number; y: number; text: string; size?: number; tone?: "yellow" | "white" | "red" }> = ({ from, to = Infinity, x, y, text, size = 46, tone = "yellow" }) => {
  const f = useCurrentFrame();
  const k = useSpring(from, 12);
  if (f < from || f > to + X) return null;
  const o = 1 - ramp(f, to, to + X);
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% 0",
        background: tone === "yellow" ? COLOR.highlight : tone === "red" ? COLOR.red : COLOR.white,
        color: tone === "red" ? COLOR.white : COLOR.ink,
        padding: "12px 24px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1.05,
        textAlign: "center",
        whiteSpace: "nowrap",
        scale: `${0.7 + 0.3 * Math.min(1, k)}`,
        opacity: Math.min(1, k * 1.5) * o,
        boxShadow: "0 12px 40px rgba(0,0,0,0.45)",
      }}
    >
      {text}
    </div>
  );
};

// ------------------------------------------------------------------ the map

// public/img/andree-balloon/arctic.jpg is 4187 x 4600 px (Web Mercator, tools/andree_maps.py). Every
// position below was projected from longitude/latitude by that tool.
const MAP = { src: "img/andree-balloon/arctic.jpg", w: 4187, h: 4600 };
const P = {
  danes: [805.6, 3377.5],
  becalmed: [1274.4, 2054.0], // 82°N 16°E, 12-13 July (p. 88)
  landing: [2536.8, 1405.4], // 82°56'N 29°52'E, 14 July (p. 96, 125)
  march: [
    [2518.6, 1621.4], // 21 Jul
    [2475.8, 1808.3], // ~1 Aug
    [2412.1, 1751.1], // ~3 Aug
    [2464.9, 2091.8], // mid-Aug
    [2548.7, 2119.0],
    [2639.7, 2162.1], // 31°E 81°50'N, mid-Aug
  ],
  kvitoya: [2776.2, 3159.2],
  flora: [3900, 3150], // toward Cape Flora, Franz Josef Land (east-south-east), direction only
} as const;
type Pt = readonly [number, number] | number[];

// Camera on the map: centre (cx, cy) in map px and scale s (screen px per map px).
type Cam = { cx: number; cy: number; s: number };
const camAt = (f: number, keys: { f: number; c: Cam }[]): Cam => {
  if (f <= keys[0].f) return keys[0].c;
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i].f) {
      const t = inOut((f - keys[i - 1].f) / (keys[i].f - keys[i - 1].f));
      const a = keys[i - 1].c;
      const b = keys[i].c;
      const s = Math.exp(Math.log(a.s) + (Math.log(b.s) - Math.log(a.s)) * t);
      return { cx: a.cx + (b.cx - a.cx) * t, cy: a.cy + (b.cy - a.cy) * t, s };
    }
  }
  return keys[keys.length - 1].c;
};

const MapView: React.FC<{ cam: Cam; children?: (toS: (p: Pt) => [number, number], s: number) => React.ReactNode }> = ({ cam, children }) => {
  const { W, H } = useP();
  const toS = (p: Pt): [number, number] => [W / 2 + (p[0] - cam.cx) * cam.s, H / 2 + (p[1] - cam.cy) * cam.s];
  const [x0, y0] = toS([0, 0]);
  return (
    <AbsoluteFill style={{ background: "#0b1a33", overflow: "hidden" }}>
      <Img src={staticFile(MAP.src)} style={{ position: "absolute", left: x0, top: y0, width: MAP.w * cam.s, height: MAP.h * cam.s, maxWidth: "none", filter: "saturate(0.8) brightness(0.88)" }} />
      <AbsoluteFill style={{ background: "linear-gradient(rgba(5,10,20,0.55), transparent 28%, transparent 70%, rgba(5,10,20,0.6))" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
        {children ? children(toS, cam.s) : null}
      </svg>
    </AbsoluteFill>
  );
};

const Dot: React.FC<{ p: [number, number]; r?: number; k?: number; fill?: string }> = ({ p, r = 14, k = 1, fill = COLOR.highlight }) => (
  <circle cx={p[0]} cy={p[1]} r={r * k} fill={fill} stroke={COLOR.ink} strokeWidth={4} />
);
const Label: React.FC<{ p: [number, number]; text: string; sub?: string; dx?: number; dy?: number; o?: number; anchor?: "start" | "end" | "middle" }> = ({ p, text, sub, dx = 26, dy = 12, o = 1, anchor = "start" }) => (
  <g opacity={o} style={{ fontFamily: CAPTION, fontWeight: 900 }}>
    <text x={p[0] + dx} y={p[1] + dy} fontSize={44} fill="#fff" textAnchor={anchor} stroke="rgba(0,0,0,0.75)" strokeWidth={8} paintOrder="stroke">
      {text}
    </text>
    {sub ? (
      <text x={p[0] + dx} y={p[1] + dy + 44} fontSize={32} fill={COLOR.highlight} textAnchor={anchor} stroke="rgba(0,0,0,0.75)" strokeWidth={7} paintOrder="stroke">
        {sub}
      </text>
    ) : null}
  </g>
);

// Part of a polyline, drawn from 0 to t (0..1) of its length.
const partial = (pts: [number, number][], t: number): [number, number][] => {
  if (t <= 0) return [pts[0]];
  const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1]));
  const total = seg.reduce((a, b) => a + b, 0);
  let left = total * Math.min(1, t);
  const out: [number, number][] = [pts[0]];
  for (let i = 0; i < seg.length; i++) {
    if (left >= seg[i]) {
      out.push(pts[i + 1]);
      left -= seg[i];
    } else {
      const k = left / seg[i];
      out.push([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]);
      break;
    }
  }
  return out;
};
const path = (pts: [number, number][]) => pts.map((p, i) => `${i ? "L" : "M"} ${p[0].toFixed(1)} ${p[1].toFixed(1)}`).join(" ");
// A smooth curve through the flight's points (Catmull-Rom sampled).
const curve = (pts: [number, number][], n = 60): [number, number][] => {
  const out: [number, number][] = [];
  for (let i = 0; i < pts.length - 1; i++) {
    const p0 = pts[Math.max(0, i - 1)];
    const p1 = pts[i];
    const p2 = pts[i + 1];
    const p3 = pts[Math.min(pts.length - 1, i + 2)];
    for (let k = 0; k < n; k++) {
      const t = k / n;
      const t2 = t * t;
      const t3 = t2 * t;
      const c = (a: number, b: number, cc: number, d: number) => 0.5 * (2 * b + (-a + cc) * t + (2 * a - 5 * b + 4 * cc - d) * t2 + (-a + 3 * b - 3 * cc + d) * t3);
      out.push([c(p0[0], p1[0], p2[0], p3[0]), c(p0[1], p1[1], p2[1], p3[1])]);
    }
  }
  out.push(pts[pts.length - 1]);
  return out;
};

const MAP_CREDIT = "Map: GEBCO seafloor, Natural Earth land · positions from the men's own notes (The Andrée Diaries, 1931)";

// A balloon icon for the map.
const BalloonIcon: React.FC<{ p: [number, number]; s?: number; o?: number }> = ({ p, s = 1, o = 1 }) => (
  <g transform={`translate(${p[0]} ${p[1]}) scale(${s})`} opacity={o}>
    <ellipse cx={0} cy={-62} rx={34} ry={38} fill="#e9e3d6" stroke={COLOR.ink} strokeWidth={4} />
    <path d="M -22 -30 L -8 -6 M 22 -30 L 8 -6" stroke={COLOR.ink} strokeWidth={3} />
    <rect x={-10} y={-8} width={20} height={14} rx={3} fill="#6b4a2b" stroke={COLOR.ink} strokeWidth={3} />
  </g>
);

// ------------------------------------------------------------------ shots

// 1. The launch, 11 July 1897 (Swedenborg's photo), and the balloon fading into the fog.
const Launch: React.FC = () => {
  const f = useCurrentFrame();
  const fog = ramp(f, F.vanished - 4, F.vanished + 26);
  return (
    <>
      <Photo src="img/andree-balloon/launch-1897.jpg" a={0} b={F.thirty} z0={1.25} z1={1.75} x0={0.5} x1={0.52} y0={0.42} y1={0.4} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 60% 40% at 50% 42%, rgba(235,238,240,0.98), rgba(220,226,230,0.92) 70%)", opacity: fog }} />
      <Snow o={0.5 * fog} />
    </>
  );
};

// 2. Thirty-three years: a year counter from 1897 to 1930.
const Years: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const t = inOut(ramp(f, F.thirty, F.then - 6));
  const year = Math.round(1897 + 33 * t);
  return (
    <>
      <Dark />
      <Snow o={0.6} />
      <div style={{ position: "absolute", left: 0, width: W, top: H * 0.38, textAlign: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: 230, color: COLOR.white, letterSpacing: "-0.03em" }}>{year}</div>
      <div style={{ position: "absolute", left: 0, width: W, top: H * 0.38 + 250, textAlign: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: 52, color: COLOR.highlight }}>FATE UNKNOWN</div>
    </>
  );
};

// A strip of film. `img` frames show pictures once developed (dev 0..1); others stay black.
const FilmStrip: React.FC<{ frames: (string | null)[]; dev: number; y: number; shift: number; h?: number }> = ({ frames, dev, y, shift, h = 360 }) => {
  const { W } = useP();
  const fw = h * 1.38;
  return (
    <div style={{ position: "absolute", left: W / 2 - fw / 2 - shift, top: y, height: h + 90, display: "flex", gap: 18, padding: "45px 18px", background: "#16120d", borderRadius: 6, boxShadow: "0 30px 80px rgba(0,0,0,0.6)" }}>
      {frames.map((src, i) => (
        <div key={i} style={{ position: "relative", width: fw, height: h, background: "#050505", overflow: "hidden", flex: "none" }}>
          {src ? <Img src={staticFile(src)} style={{ width: "100%", height: "100%", objectFit: "cover", filter: `sepia(0.3) contrast(1.1) brightness(${0.02 + 0.98 * dev}) blur(${(1 - dev) * 5}px)` }} /> : null}
          <AbsoluteFill style={{ background: "#7a1d12", mixBlendMode: "multiply", opacity: src ? 0.5 * (1 - dev) : 0 }} />
        </div>
      ))}
      {[0, 1].map((r) => (
        <div key={r} style={{ position: "absolute", left: 0, right: 0, top: r ? undefined : 12, bottom: r ? 12 : undefined, height: 20, backgroundImage: "repeating-linear-gradient(90deg, transparent 0 18px, #d8d0c0 18px 40px, transparent 40px 58px)", opacity: 0.85 }} />
      ))}
    </div>
  );
};

// 3. The film, still undeveloped: black frames.
const Undeveloped: React.FC = () => {
  const f = useCurrentFrame();
  const { H } = useP();
  return (
    <>
      <Dark />
      <Snow o={0.4} />
      <FilmStrip frames={[null, null, null, null, null]} dev={0} y={H * 0.36} h={520} shift={(f - F.then) * 4} />
      <Tag from={F.film0} to={F.july - X} x={540} y={H * 0.36 + 700} text="UNDEVELOPED FILM" size={52} />
    </>
  );
};

// 4. The three men (portrait, before they left) and the start on Danes Island.
const Men: React.FC = () => (
  <>
    <Photo src="img/andree-balloon/portrait-trio.jpg" a={F.july} b={F.island0} z0={1.02} z1={1.12} y0={0.42} y1={0.4} tone="contrast(1.1) brightness(1.05)" />
    <AbsoluteFill style={{ background: "linear-gradient(transparent 60%, rgba(0,0,0,0.85) 86%)" }} />
  </>
);

// 5-6. Map: Danes Island, the flight north, the landing on the ice.
const Flight: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useP();
  const cam = camAt(f, [
    { f: F.island0 - X, c: { cx: 1300, cy: 3200, s: 0.62 } },
    { f: F.right, c: { cx: 1100, cy: 3150, s: 0.5 } },
    { f: F.after0, c: { cx: 1650, cy: 2450, s: 0.36 } },
    { f: F.three00 + 30, c: { cx: 2000, cy: 2100, s: 0.34 } },
  ]);
  const fly = inOut(ramp(f, F.after0, F.frozen));
  const route = curve([P.danes as unknown as [number, number], P.becalmed as unknown as [number, number], P.landing as unknown as [number, number]]);
  const hours = Math.round(65 * fly);
  return (
    <MapView cam={cam}>
      {(toS) => {
        const pts = partial(route.map(toS), fly);
        const head = pts[pts.length - 1];
        const land = toS(P.landing);
        const dk = springAt(f, F.island0, fps);
        const lk = springAt(f, F.frozen, fps);
        const km = ramp(f, F.three00 - 6, F.three00 + 10);
        return (
          <>
            <Dot p={toS(P.danes)} k={dk} />
            <Label p={toS(P.danes)} text="DANES ISLAND" sub="11 July 1897" dx={30} dy={70} anchor="start" o={dk} />
            {fly > 0 ? <path d={path(pts)} fill="none" stroke={COLOR.highlight} strokeWidth={7} strokeDasharray="18 14" strokeLinecap="round" /> : null}
            {fly > 0 && fly < 1 ? <BalloonIcon p={head} s={1.1} /> : null}
            {f >= F.frozen ? (
              <>
                <Dot p={land} k={lk} fill={COLOR.red} />
                <Label p={land} text="DOWN ON THE ICE" sub="14 July · 82°56′N" o={lk} dx={-30} dy={-40} anchor="end" />
              </>
            ) : null}
            {km > 0 ? (
              <g opacity={km}>
                <text x={land[0]} y={land[1] + 150} fontSize={40} fontFamily={CAPTION} fontWeight={900} fill={COLOR.highlight} textAnchor="middle" stroke="rgba(0,0,0,0.75)" strokeWidth={7} paintOrder="stroke">
                  300+ KM FROM LAND
                </text>
              </g>
            ) : null}
            {fly > 0 ? (
              <text x={head[0] + 60} y={head[1] - 40} fontSize={56} fontFamily={CAPTION} fontWeight={900} fill="#fff" stroke="rgba(0,0,0,0.8)" strokeWidth={8} paintOrder="stroke" opacity={1 - ramp(f, F.frozen + 20, F.frozen + 30)}>
                {hours} h
              </text>
            ) : null}
          </>
        );
      }}
    </MapView>
  );
};
const springAt = (f: number, a: number, fps: number) => (f < a ? 0 : spring({ frame: f - a, fps, config: { damping: 12, mass: 0.8 } }));

// 5. The drag ropes: two-thirds of them lost right after take-off (a diagram over the launch photo).
const Ropes: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const cut = inOut(ramp(f, F.lose + 4, F.lose + 34));
  const cx = W / 2;
  const full = 640;
  return (
    <>
      <Photo src="img/andree-balloon/launch-1897.jpg" a={F.right} b={F.after0} z0={1.4} z1={1.4} x0={0.52} x1={0.52} y0={0.45} y1={0.45} dim={0.45} />
      <Snow o={0.35} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {[0].map((dx, i) => {
          const y0 = H * 0.5;
          const keep = full / 3;
          const lostY = y0 + keep;
          return (
            <g key={i}>
              <line x1={cx + dx} y1={y0} x2={cx + dx + i * 4} y2={lostY} stroke={COLOR.highlight} strokeWidth={14} />
              <line x1={cx + dx + i * 4} y1={lostY + cut * 300} x2={cx + dx + i * 8} y2={y0 + full + cut * 300} stroke={COLOR.red} strokeWidth={14} opacity={1 - cut} strokeDasharray="20 10" />
            </g>
          );
        })}
      </svg>
      <Tag from={F.lose + 10} to={F.after0 - X} x={W / 2} y={H * 0.72} text="ABOUT 2/3 OF THE STEERING ROPES: LOST" size={42} tone="red" />
    </>
  );
};

// 7. The march begins (Strindberg's photos).
// 9-10. Map: the goal to the east-south-east, and the fixes drifting the other way.
const Drift: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useP();
  const cam = camAt(f, [
    { f: F.but - X, c: { cx: 2650, cy: 1850, s: 0.62 } },
    { f: F.faster + 20, c: { cx: 2600, cy: 1900, s: 0.68 } },
  ]);
  const goal = ramp(f, F.but + 4, F.but + 30);
  // Only the first three fixes (21 July to ~3 Aug), while they still marched toward Cape Flora; on 4 Aug
  // they changed course, so later fixes would not show drift against this arrow.
  const n = 3;
  return (
    <MapView cam={cam}>
      {(toS) => {
        const land = toS(P.landing);
        const g1 = toS(P.flora);
        const fixes = P.march.slice(0, 3).map((p) => toS(p));
        const shown = Math.floor(ramp(f, F.march, F.faster + 10) * n + 0.0001);
        const trail = [land, ...fixes.slice(0, shown)];
        const gk = springAt(f, F.march, fps);
        return (
          <>
            <Dot p={land} fill={COLOR.red} />
            <Label p={land} text="LANDING" dx={26} dy={-20} />
            {goal > 0 ? (
              <g opacity={goal}>
                <path d={path(partial([land, [land[0] + (g1[0] - land[0]) * 0.55, land[1] + (g1[1] - land[1]) * 0.55]], goal))} stroke="#7fe08f" strokeWidth={10} fill="none" strokeLinecap="round" strokeDasharray="4 18" />
                <text x={land[0] + (g1[0] - land[0]) * 0.55 - 10} y={land[1] + (g1[1] - land[1]) * 0.55 - 30} fontSize={40} fontFamily={CAPTION} fontWeight={900} fill="#7fe08f" textAnchor="end" stroke="rgba(0,0,0,0.75)" strokeWidth={7} paintOrder="stroke">
                  THEY WALK TOWARD LAND →
                </text>
              </g>
            ) : null}
            {trail.length > 1 ? <path d={path(trail)} stroke={COLOR.highlight} strokeWidth={6} fill="none" /> : null}
            {fixes.slice(0, shown).map((p, i) => (
              <circle key={i} cx={p[0]} cy={p[1]} r={11} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
            ))}
            {shown >= 3 ? (
              <g opacity={gk}>
                <text x={fixes[2][0] - 34} y={fixes[2][1] - 20} fontSize={42} fontFamily={CAPTION} fontWeight={900} fill={COLOR.highlight} textAnchor="end" stroke="rgba(0,0,0,0.75)" strokeWidth={7} paintOrder="stroke">
                  <tspan x={fixes[2][0] - 34}>WHERE THE ICE</tspan>
                  <tspan x={fixes[2][0] - 34} dy={50}>TOOK THEM →</tspan>
                </text>
              </g>
            ) : null}
          </>
        );
      }}
    </MapView>
  );
};

// 11. White Island, 5 October.
const Island: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useP();
  const cam = camAt(f, [
    { f: F.october - X, c: { cx: 2650, cy: 2300, s: 0.5 } },
    { f: F.white + 20, c: { cx: 2700, cy: 2950, s: 0.75 } },
  ]);
  const last = P.march[P.march.length - 1];
  const t = inOut(ramp(f, F.october, F.white));
  return (
    <MapView cam={cam}>
      {(toS) => {
        const a = toS(last);
        const b = toS(P.kvitoya);
        const k = springAt(f, F.white, fps);
        return (
          <>
            <path d={path(partial([a, [a[0] + 60, (a[1] + b[1]) / 2], b], t))} stroke={COLOR.highlight} strokeWidth={6} fill="none" strokeDasharray="14 12" />
            <circle cx={a[0]} cy={a[1]} r={11} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
            {f >= F.white ? (
              <>
                <Dot p={b} k={k} fill={COLOR.red} />
                <Label p={b} text="WHITE ISLAND" sub="5 October 1897" dx={-30} dy={90} anchor="end" o={k} />
              </>
            ) : null}
          </>
        );
      }}
    </MapView>
  );
};

// 12. The notes stop: the last entry's date, typed on paper.
const LastNote: React.FC = () => {
  const { W, H } = useP();
  const k = useSpring(F.camp + 6, 16);
  return (
    <>
      <Dark />
      <Snow o={0.5} />
      <div style={{ position: "absolute", left: W * 0.12, right: W * 0.12, top: H * 0.33, padding: "60px 56px", background: "#ece2cc", boxShadow: "0 30px 80px rgba(0,0,0,0.6)", rotate: "-2deg", opacity: Math.min(1, k * 1.4), translate: `0 ${(1 - Math.min(1, k)) * 60}px` }}>
        <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: 44, color: "#3b2a18", lineHeight: 1.3 }}>Their last dated note:</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 92, color: COLOR.red, marginTop: 22, lineHeight: 1 }}>17 Oct 1897</div>
        <div style={{ fontFamily: SERIF, fontSize: 40, color: "#3b2a18", marginTop: 26 }}>Then nothing.</div>
      </div>
      <Fine text="Strindberg's notes, as printed in The Andrée Diaries (1931)" from={F.camp + 6} to={F.y1930 - X} />
    </>
  );
};

// 13. 1930: the counter again, then the island on the map with the sea open.
const Found: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const cam = camAt(f, [
    { f: F.y1930 - X, c: { cx: 2776, cy: 3159, s: 1.0 } },
    { f: F.month, c: { cx: 2776, cy: 3159, s: 1.3 } },
  ]);
  return (
    <>
      <MapView cam={cam}>
        {(toS) => {
          const b = toS(P.kvitoya);
          return (
            <>
              <circle cx={b[0]} cy={b[1]} r={150 + 10 * Math.sin(f / 8)} fill="none" stroke={COLOR.highlight} strokeWidth={5} opacity={0.8} />
              <Label p={b} text="WHITE ISLAND" dx={0} dy={230} anchor="middle" />
            </>
          );
        }}
      </MapView>
      <Tag from={F.y1930} to={F.sealers - X} x={W / 2} y={H * 0.68} text="1930: THE SEA IS ALMOST ICE-FREE" size={40} />
      <Tag from={F.sealers} to={F.month - X} x={W / 2} y={H * 0.68} text="6 AUG: NORWEGIAN SEALERS LAND" size={40} tone="white" />
    </>
  );
};

// 14. The developing: a strip of black frames coming up as pictures.
const STRIP = ["img/andree-balloon/sledge-ridge.jpg", "img/andree-balloon/camp-tent.jpg", "img/andree-balloon/polar-bear.jpg", "img/andree-balloon/camp-breaking.jpg", "img/andree-balloon/sledge-boat.jpg"];
const Develop: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const dev = inOut(ramp(f, F.stockholm + 6, F.twenty + 20));
  return (
    <>
      <Dark />
      <FilmStrip frames={STRIP} dev={dev} y={H * 0.4} shift={(f - F.month) * 2.6 - 260} />
      <Tag from={F.month + 6} to={F.stockholm - X} x={W / 2} y={H * 0.4 + 480} text="5 SEPT: MORE GEAR, INCLUDING FILM" />
      <Tag from={F.twenty} to={F.hauling - X} x={W / 2} y={H * 0.4 + 480} text="192 FRAMES · ABOUT 20 CLEAR" size={42} />
    </>
  );
};

// ------------------------------------------------------------------ the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.thirty - X}><Launch /></Shot>
    <Shot a={F.thirty - X} b={F.then - X}><Years /></Shot>
    <Shot a={F.then - X} b={F.july - X}><Undeveloped /></Shot>
    <Shot a={F.july - X} b={F.island0 - X}><Men /></Shot>
    <Shot a={F.island0 - X} b={F.right - X}><Flight /></Shot>
    <Shot a={F.right - X} b={F.after0 - X}><Ropes /></Shot>
    <Shot a={F.after0 - X} b={F.alive - X}><Flight /></Shot>
    <Shot a={F.alive - X} b={F.months - X}><Photo src="img/andree-balloon/camp-breaking.jpg" a={F.alive} b={F.months} z0={1.05} z1={1.25} x0={0.35} x1={0.5} /></Shot>
    <Shot a={F.months - X} b={F.but - X}><Photo src="img/andree-balloon/sledge-ridge.jpg" a={F.months} b={F.but} z0={1.05} z1={1.3} x0={0.45} x1={0.55} y0={0.45} /></Shot>
    <Shot a={F.but - X} b={F.october - X}><Drift /></Shot>
    <Shot a={F.october - X} b={F.camp - X}><Island /></Shot>
    <Shot a={F.camp - X} b={F.y1930 - X}><LastNote /></Shot>
    <Shot a={F.y1930 - X} b={F.two + 10}><Found /></Shot>
    <Shot a={F.two + 10} b={F.month - X}><Photo src="img/andree-balloon/sledge-boat.jpg" a={F.two} b={F.month} z0={1.1} z1={1.25} x0={0.4} x1={0.55} /></Shot>
    <Shot a={F.month - X} b={F.hauling - X}><Develop /></Shot>
    <Shot a={F.hauling - X} b={F.tent - X}><Photo src="img/andree-balloon/sledge-ridge.jpg" a={F.hauling} b={F.tent} z0={1.0} z1={1.15} x0={0.4} x1={0.5} dev={14} /></Shot>
    <Shot a={F.tent - X} b={F.bear - X}><Photo src="img/andree-balloon/camp-tent.jpg" a={F.tent} b={F.bear} z0={1.0} z1={1.12} y0={0.5} dev={14} /></Shot>
    <Shot a={F.bear - X} b={F.balloon - X}><Photo src="img/andree-balloon/polar-bear.jpg" a={F.bear} b={F.balloon} z0={1.0} z1={1.15} x0={0.38} x1={0.45} dev={14} /></Shot>
    <Shot a={F.balloon - X} b={F.day - X}><Photo src="img/andree-balloon/eagle-down.jpg" a={F.balloon} b={F.day + 20} z0={1.0} z1={1.12} dev={24} contain /></Shot>
    <Shot a={F.day - X} b={F.end + 30}><Photo src="img/andree-balloon/polar-bear-andree.jpg" a={F.day} b={F.end} z0={1.05} z1={1.2} x0={0.55} x1={0.5} dim={0.35} /></Shot>

    {/* headline boxes */}
    <HeadlineBox line1="1897" line2="Bound for the North Pole" from={6} to={F.thirty - X} />
    <HeadlineBox line1="Three men," line2="one balloon" from={F.july - X} to={F.island0 - X} />
    <HeadlineBox line1="11 July 1897" line2="Lift-off" from={F.island0 - X} to={F.right - X} />
    <HeadlineBox line1="Something" line2="goes wrong" from={F.right - X} to={F.after0 - X} />
    <HeadlineBox line1="65 hours" line2="in the air" from={F.after0 - X} to={F.alive - X} />
    <HeadlineBox line1="All three" line2="alive" from={F.alive - X} to={F.months - X} />
    <HeadlineBox line1="On foot" line2="across the ice" from={F.months - X} to={F.but - X} />
    <HeadlineBox line1="The ice" line2="is moving" from={F.but - X} to={F.october - X} />
    <HeadlineBox line1="5 October" line2="Land at last" from={F.october - X} to={F.camp - X} />
    <HeadlineBox line1="33 years" line2="later" from={F.y1930 - X} to={F.two + 10} />
    <HeadlineBox line1="Their boat" line2="and sledge" from={F.two + 10} to={F.month - X} />
    <HeadlineBox line1="The film," line2="developed" from={F.stockholm - X} to={F.hauling - X} />
    <HeadlineBox line1="How did" line2="they die?" from={F.day - X} to={F.theories - X} />
    <HeadlineBox line1="3 theories" line2="for how they died" from={F.theories - X} to={F.follow} />

    {/* tags on the photos */}
    <Tag from={F.kilos - 4} to={F.but - X} x={540} y={1180} text="UP TO 200 KG PER SLEDGE" size={44} />
    <Tag from={F.two + 14} to={F.month - X} x={540} y={1180} text="PHOTO TAKEN ON THE ICE, 1897" size={36} tone="white" />
    <Tag from={F.ended - 6} to={F.day - X} x={540} y={1180} text="WHERE THE FLIGHT ENDED" size={44} />
    <Tag from={F.parasites} to={F.follow} x={540} y={760} text="1. Parasites in bear meat" size={50} tone="white" />
    <Tag from={F.fumes} to={F.follow} x={540} y={880} text="2. Carbon monoxide fumes" size={50} tone="white" />
    <Tag from={F.attack} to={F.follow} x={540} y={1000} text="3. A polar bear attack" size={50} tone="white" />
    <Tag from={F.what} to={F.follow} x={540} y={1150} text="Which one was it?" size={66} />

    {/* credits */}
    <Fine text="Örnen leaves Danes Island, 11 July 1897 · photo: G. V. E. Swedenborg · Grenna Museum (CC0)" from={0} to={F.thirty - X} />
    <Fine text="Studio portrait · Tekniska museet (CC BY 2.0)" from={F.july} to={F.island0 - X} />
    <Fine text={MAP_CREDIT} from={F.island0} to={F.right - X} />
    <Fine text={MAP_CREDIT} from={F.after0} to={F.alive - X} />
    <Fine text="Photos: the Andrée expedition, 1897 · Tekniska museet (CC BY 2.0)" from={F.alive} to={F.but - X} />
    <Fine text={MAP_CREDIT} from={F.but} to={F.camp - X} />
    <Fine text="Map: GEBCO seafloor, Natural Earth land" from={F.y1930} to={F.two + 10} />
    <Fine text="Photos: the Andrée expedition, 1897, developed 1930 · Tekniska museet (CC BY 2.0) and public domain" from={F.two + 10} to={F.end} />
    <FollowCard from={F.follow} />
  </AbsoluteFill>
);

export const andreeBalloon: Short = {
  slug: "andree-balloon",
  title: "The balloon that vanished over the Arctic",
  edit,
  looks: [{ id: "Story", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.2 },
    { at: F.vanished, name: "whoosh", volume: 0.25 },
    { at: F.film0, name: "pop", volume: 0.2 },
    { at: F.lose + 6, name: "thud", volume: 0.3 },
    { at: F.frozen, name: "thud", volume: 0.35 },
    { at: F.white, name: "pop", volume: 0.2 },
    { at: F.notes, name: "thud", volume: 0.2 },
    { at: F.balloon, name: "rumble", volume: 0.3 },
    { at: F.what, name: "pop", volume: 0.2 },
  ],
};
