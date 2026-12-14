import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION, MARKER } from "../../fonts";
import alignment from "../../generated/aztec-oxford.alignment.json";
import { Earth, projector } from "../../geo/earth";
import type { Short } from "../types";

// The Aztec capital vs Oxford. Told as the Mexica's story in order (owner, 2026-12-11: "it's about the
// story"): the wanderers, the sign, the island, the city; Oxford is held back until the reveal (G1).
// Pictures: Codex Boturini and Codex Mendoza (1500s), the 1524 Nuremberg map, and present-day photos
// of Xochimilco, the Zócalo, the Templo Mayor, Merton and Oriel (all labelled with when they are from;
// owner, 2026-12-07). Globe: Natural Earth via src/geo/earth.tsx. No headline box (owner, 2026-12-11).
// The recap card sits in a 3.2 s pause inserted into the VO before the closing question, so it can be
// screenshotted. VO: Qwen3-TTS channel voice from script/aztec-oxford.txt.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  across0: at("across", 0),
  teach0: at("teaching", 0),
  well: at("we'll"),
  they0: at("they", 0),
  their0: at("their", 0),
  eagle0: at("eagle", 0),
  had0: at("stories", 0),
  forest: at("forest"),
  lava: at("lava"),
  then0: at("then", 0),
  texcoco: at("texcoco"),
  finally: at("finally"),
  eagle1: at("eagle", 1),
  that0: at("that", 0),
  built: at("built"),
  piling: at("piling"),
  called1: at("called", 1),
  tenoch: at("tenochtitlan"),
  now: at("now"),
  oxford0: at("oxford", 0),
  theres: at("there's"),
  y1096: at("1096"),
  in1325: at("1325", 1),
  colleges: at("colleges"),
  oriel: at("oriel"),
  y1326: at("1326"),
  island2: at("island", 2),
  y1428: at("1428"),
  two0: at("two", 1),
  became: at("became"),
  aztec0: at("aztec", 0),
  when0: at("when", 0),
  hundred: at("hundred", 1),
  two2: at("two", 2),
  fell: at("fell"),
  mexico2: at("mexico", 2),
  and_ox: at("oxford", 2),
  so: at("so"),
  a1: at("oxford", 3) - 8, // "A, Oxford was teaching..." (a bare "A" would match the article)
  b1: at("b,"),
  follow: edit.words[edit.words.length - 1].end + 14,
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
const Fine: React.FC<{ text: string; from: number; to: number }> = ({ text, from, to }) => {
  const f = useCurrentFrame();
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


// ------------------------------------------------------------------ pictures

const I = {
  marsh: "img/aztec-oxford/xochimilco-overcast.jpg",
  boturini2: "img/aztec-oxford/boturini-2.jpg",
  boturini4: "img/aztec-oxford/boturini-4.jpg",
  mendoza: "img/aztec-oxford/mendoza-2r.jpg",
  map1524: "img/aztec-oxford/nuremberg-1524.jpg",
  flag: "img/aztec-oxford/flag-zocalo.jpg",
  canal: "img/aztec-oxford/xochimilco-canal.jpg",
  templo: "img/aztec-oxford/templo-mayor.jpg",
  merton: "img/aztec-oxford/merton-mob-quad.jpg",
  oriel: "img/aztec-oxford/oriel-front-quad.jpg",
  walls: "img/aztec-oxford/theodosian-walls.jpg",
};
const OLD = "sepia(0.15) contrast(1.12) brightness(1.06)";
const NOW = "contrast(1.06) saturate(1.08) brightness(1.02)";

const CREDIT = {
  marsh: "Xochimilco canal, Mexico City, 2006 · photo: Gael Simon (CC BY-SA 3.0, cropped)",
  boturini: "Codex Boturini, probably 1500s · public domain",
  mendoza: "Codex Mendoza, fol. 2r, about 1541 · scan: Bodleian Libraries · public domain",
  map1524: "Map of Tenochtitlan, Nuremberg, 1524 · Newberry Library · public domain",
  flag: "Zócalo, Mexico City · photo: Cvmontuy (CC BY 4.0, cropped)",
  canal: "Xochimilco · photo: LBM1948 (CC BY-SA 4.0, cropped)",
  templo: "Templo Mayor and the Metropolitan Cathedral · photo: Luisalvaz (CC BY-SA 4.0, cropped)",
  merton: "Mob Quad, Merton College · photo: Hadrianus1959 (CC BY-SA 4.0, cropped)",
  oriel: "Oriel College · photo: Andrew Shiva / Wikipedia (CC BY-SA 4.0, cropped)",
  walls: "Theodosian Walls, Istanbul · photo: Carole Raddato (CC BY-SA 2.0, cropped)",
  globe: "Globe: Natural Earth, today's borders",
};

// Places on the globe (lon, lat).
const TENOCH = [-99.13, 19.43] as const;
const OXFORD = [-1.26, 51.75] as const;

// The globe turning from the Valley of Mexico toward England. `q` shows "?" at Oxford (hook);
// `name` shows the OXFORD label (reveal).
const Globe: React.FC<{ a: number; b: number; turnFrom: number; turnTo: number; mark: "q" | "name"; markAt: number }> = ({ a, b, turnFrom, turnTo, mark, markAt }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const t = inOut(ramp(f, turnFrom, turnTo));
  const lon = TENOCH[0] + (OXFORD[0] + 8 - TENOCH[0]) * t * 0.92;
  const lat = 22 + 14 * t;
  const z = 1 + 0.08 * ramp(f, a, b);
  const r = 700 * z;
  const cx = W / 2;
  const cy = H * 0.5;
  const P = projector(cx, cy, r, lon, lat);
  const tp = P(TENOCH[0], TENOCH[1]);
  const op = P(OXFORD[0], OXFORD[1]);
  const k = useSpring(markAt, 11);
  const tk = useSpring(a, 12);
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 80% 60% at 50% 45%, #13203a, ${COLOR.night} 80%)` }}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Earth id="g" cx={cx} cy={cy} r={r} lon={lon} lat={lat} />
        {tp ? (
          <g opacity={1 - 0.6 * t}>
            <circle cx={tp[0]} cy={tp[1]} r={16 * tk} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={4} />
          </g>
        ) : null}
        {op && k > 0 ? (
          <g>
            <circle cx={op[0]} cy={op[1]} r={22 * k} fill={mark === "q" ? COLOR.white : COLOR.red} stroke={COLOR.ink} strokeWidth={4} />
            <circle cx={op[0]} cy={op[1]} r={22 + 50 * ((f - markAt) % 40) / 40} fill="none" stroke={COLOR.white} strokeOpacity={0.6 * (1 - ((f - markAt) % 40) / 40)} strokeWidth={4} />
            <text x={op[0]} y={op[1] - 50} fontSize={mark === "q" ? 150 : 96} fontFamily={CAPTION} fontWeight={900} fill={mark === "q" ? COLOR.white : COLOR.highlight} textAnchor="middle" stroke="rgba(0,0,0,0.8)" strokeWidth={10} paintOrder="stroke" opacity={Math.min(1, k)}>
              {mark === "q" ? "?" : "OXFORD"}
            </text>
          </g>
        ) : null}
      </svg>
      <Grain o={0.06} />
    </AbsoluteFill>
  );
};

// Two pictures stacked: 1325 on both sides of the ocean.
const Split: React.FC<{ a: number; b: number }> = ({ a, b }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const t = inOut(ramp(f, a - X, b + X));
  const k = useSpring(a, 14);
  const half = H / 2;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: half - 4, overflow: "hidden", translate: `${(1 - Math.min(1, k)) * -W}px 0` }}>
        <Img src={staticFile(I.map1524)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", objectPosition: "80% 48%", scale: `${2.3 + 0.2 * t}`, filter: OLD }} />
      </div>
      <div style={{ position: "absolute", left: 0, top: half + 4, width: W, height: half - 4, overflow: "hidden", translate: `${(1 - Math.min(1, k)) * W}px 0` }}>
        <Img src={staticFile(I.merton)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 40%", scale: `${1.15 + 0.1 * t}`, filter: NOW }} />
      </div>
      <div style={{ position: "absolute", left: 0, width: W, top: half - 70, textAlign: "center" }}>
        <span style={{ background: COLOR.ink, color: COLOR.highlight, fontFamily: CAPTION, fontWeight: 900, fontSize: 96, padding: "6px 34px", opacity: Math.min(1, k) }}>1325</span>
      </div>
    </AbsoluteFill>
  );
};

// The 1428 alliance: three city names joining over the dimmed 1524 map.
const Alliance: React.FC<{ a: number; b: number }> = ({ a, b }) => {
  const f = useCurrentFrame();
  const { W, H, fps } = useP();
  const names = ["TEXCOCO", "TENOCHTITLAN", "TLACOPAN"];
  const join = inOut(ramp(f, F.two0, F.became));
  return (
    <>
      <Photo src={I.map1524} a={a} b={b} z0={1.9} z1={2.2} x0={0.8} x1={0.8} y0={0.48} y1={0.5} tone={OLD} dim={0.55} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        {names.map((n, i) => {
          const k = f < a + i * 8 ? 0 : spring({ frame: f - a - i * 8, fps, config: { damping: 12 } });
          const y0 = H * 0.36 + i * 190;
          const x = W / 2 + (i - 1) * 90 * (1 - join);
          return (
            <g key={n} opacity={Math.min(1, k)}>
              <rect x={x - 330} y={y0 - 70} width={660} height={120} fill={i === 1 ? COLOR.highlight : COLOR.white} stroke={COLOR.ink} strokeWidth={5} />
              <text x={x} y={y0 + 12} fontSize={66} fontFamily={CAPTION} fontWeight={900} fill={COLOR.ink} textAnchor="middle">{n}</text>
            </g>
          );
        })}
        {join > 0 ? <rect x={W / 2 - 360} y={H * 0.36 - 100} width={720} height={560 * join} fill="none" stroke={COLOR.highlight} strokeWidth={8} /> : null}
      </svg>
    </>
  );
};

// The recap card, held in the silence before the closing question.
const Recap: React.FC<{ a: number }> = ({ a }) => {
  const f = useCurrentFrame();
  const { W, fps } = useP();
  const rows: [string, string][] = [
    ["1096", "Teaching at Oxford"],
    ["c. 1325", "The Mexica found Tenochtitlan"],
    ["1326", "Oriel College's royal charter"],
    ["1428–40", "Alliance with Texcoco and Tlacopan: the Aztec Empire begins"],
    ["1521", "Tenochtitlan falls"],
  ];
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 60% at 50% 40%, #1a2333, ${COLOR.night} 75%)` }}>
      <div style={{ position: "absolute", left: 70, top: 330, width: W - 140, fontFamily: CAPTION, fontWeight: 900, fontSize: 58, color: COLOR.white }}>SAVE THIS TIMELINE</div>
      {rows.map(([y, t], i) => {
        const k = f < a + i * 6 ? 0 : spring({ frame: f - a - i * 6, fps, config: { damping: 14 } });
        const ox = y === "1096" || y === "1326";
        return (
          <div key={y} style={{ position: "absolute", left: 70, top: 470 + i * 190, width: W - 140, display: "flex", alignItems: "center", gap: 30, opacity: Math.min(1, k), translate: `${(1 - Math.min(1, k)) * 80}px 0` }}>
            <div style={{ flex: "none", width: 280, textAlign: "center", background: ox ? COLOR.white : COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: y.length > 5 ? 50 : 62, padding: y.length > 5 ? "20px 0" : "14px 0" }}>{y}</div>
            <div style={{ fontFamily: CAPTION, fontWeight: 800, fontSize: 48, lineHeight: 1.1, color: COLOR.white }}>{t}</div>
          </div>
        );
      })}
    </AbsoluteFill>
  );
};

// A or B: two pictures stacked with the two options.
const Choice: React.FC<{ a: number }> = ({ a }) => {
  const f = useCurrentFrame();
  const { W, H } = useP();
  const half = H / 2;
  const ka = useSpring(F.a1, 13);
  const kb = useSpring(F.b1, 13);
  const t = ramp(f, a, F.follow);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <div style={{ position: "absolute", left: 0, top: 0, width: W, height: half - 4, overflow: "hidden", opacity: 0.35 + 0.65 * Math.min(1, ka) }}>
        <Img src={staticFile(I.merton)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 35%", scale: `${1.1 + 0.08 * t}`, filter: NOW }} />
      </div>
      <div style={{ position: "absolute", left: 0, top: half + 4, width: W, height: half - 4, overflow: "hidden", opacity: 0.35 + 0.65 * Math.min(1, kb) }}>
        <Img src={staticFile(I.walls)} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", objectPosition: "50% 40%", scale: `${1.1 + 0.08 * t}`, filter: NOW }} />
      </div>
      <Vignette k={0.4} />
    </AbsoluteFill>
  );
};

// ------------------------------------------------------------------ the cut

const Ui: React.FC = () => {
  const { H } = useP();
  return (
    <AbsoluteFill>
      {/* Hook: the marsh, then the globe with a "?" across the ocean */}
      <Shot a={0} b={F.across0}>
        <Photo src={I.marsh} a={0} b={F.across0} z0={1.35} z1={1.6} x0={0.45} x1={0.52} y0={0.55} y1={0.55} tone={`${NOW} brightness(0.9)`} />
      </Shot>
      <Shot a={F.across0} b={F.well}>
        <Globe a={F.across0} b={F.well} turnFrom={F.across0} turnTo={F.teach0} mark="q" markAt={F.teach0 - 10} />
      </Shot>
      {/* The wanderers: Codex Boturini footprints */}
      <Shot a={F.well} b={F.their0}>
        <Photo src={I.boturini2} a={F.well} b={F.their0} z0={1.6} z1={1.7} x0={0.2} x1={0.75} y0={0.55} y1={0.55} tone={OLD} />
      </Shot>
      {/* The sign, in the Codex Mendoza */}
      <Shot a={F.their0} b={F.had0}>
        <Photo src={I.mendoza} a={F.their0} b={F.had0} z0={1.0} z1={2.0} x0={0.5} x1={0.52} y0={0.5} y1={0.3} tone={OLD} contain />
      </Shot>
      {/* Temporary homes */}
      <Shot a={F.had0} b={F.then0}>
        <Photo src={I.boturini4} a={F.had0} b={F.then0} z0={1.55} z1={1.65} x0={0.1} x1={0.85} y0={0.5} y1={0.5} tone={OLD} />
      </Shot>
      {/* The island in Lake Texcoco, on the 1524 map, then the eagle again */}
      <Shot a={F.then0} b={F.eagle1}>
        <Photo src={I.map1524} a={F.then0} b={F.eagle1} z0={1.6} z1={2.6} x0={0.7} x1={0.8} y0={0.5} y1={0.48} tone={OLD} />
      </Shot>
      <Shot a={F.eagle1} b={F.that0}>
        <Photo src={I.mendoza} a={F.eagle1 - 20} b={F.that0} z0={2.4} z1={2.7} x0={0.52} x1={0.52} y0={0.3} y1={0.3} tone={OLD} />
      </Shot>
      {/* The flag today */}
      <Shot a={F.that0} b={F.built}>
        <Photo src={I.flag} a={F.that0} b={F.built} z0={1.05} z1={1.2} x0={0.5} x1={0.55} y0={0.3} y1={0.25} tone={NOW} />
      </Shot>
      {/* Building the city out of the lake */}
      <Shot a={F.built} b={F.called1}>
        <Photo src={I.canal} a={F.built} b={F.called1} z0={1.3} z1={1.5} x0={0.35} x1={0.6} y0={0.5} y1={0.55} tone={NOW} />
      </Shot>
      <Shot a={F.called1} b={F.now}>
        <Photo src={I.map1524} a={F.called1} b={F.now} z0={1.5} z1={1.7} x0={0.78} x1={0.8} y0={0.48} y1={0.48} tone={OLD} />
      </Shot>
      {/* The reveal */}
      <Shot a={F.now} b={F.theres}>
        <Globe a={F.now} b={F.theres} turnFrom={F.now} turnTo={F.oxford0 - 4} mark="name" markAt={F.oxford0} />
      </Shot>
      <Shot a={F.theres} b={F.in1325}>
        <Photo src={I.merton} a={F.theres} b={F.in1325} z0={1.15} z1={1.3} x0={0.4} x1={0.55} y0={0.7} y1={0.62} tone={NOW} />
      </Shot>
      <Shot a={F.in1325} b={F.oriel - 6}>
        <Split a={F.in1325} b={F.oriel} />
      </Shot>
      <Shot a={F.oriel - 6} b={F.island2}>
        <Photo src={I.oriel} a={F.oriel - 6} b={F.island2} z0={1.25} z1={1.4} x0={0.45} x1={0.55} y0={0.45} y1={0.42} tone={NOW} />
      </Shot>
      {/* The empire */}
      <Shot a={F.island2} b={F.when0}>
        <Alliance a={F.island2} b={F.when0} />
      </Shot>
      <Shot a={F.when0} b={F.two2}>
        <Photo src={I.map1524} a={F.when0} b={F.two2} z0={1.8} z1={3.0} x0={0.8} x1={0.8} y0={0.48} y1={0.46} tone={OLD} />
      </Shot>
      <Shot a={F.two2} b={F.and_ox - 4}>
        <Photo src={I.templo} a={F.two2} b={F.and_ox} z0={1.3} z1={1.45} x0={0.3} x1={0.45} y0={0.45} y1={0.4} tone={NOW} />
      </Shot>
      <Shot a={F.and_ox - 4} b={F.and_ox + 50}>
        <Photo src={I.merton} a={F.and_ox - 4} b={F.and_ox + 60} z0={1.2} z1={1.3} x0={0.55} x1={0.6} y0={0.65} y1={0.6} tone={NOW} />
      </Shot>
      <Shot a={F.and_ox + 50} b={F.so - 2}>
        <Recap a={F.and_ox + 50} />
      </Shot>
      <Shot a={F.so - 2} b={F.end}>
        <Choice a={F.so} />
      </Shot>

      {/* tags */}
      <Tag from={8} to={F.across0 - X} x={540} y={H * 0.3} text="1325" size={110} />
      <Tag from={20} to={F.across0 - X} x={540} y={H * 0.3 + 160} text="VALLEY OF MEXICO, MODERN PHOTO" size={40} tone="white" />
      <Tag from={F.teach0} to={F.well - X} x={540} y={H * 0.78} text="TEACHING FOR 200+ YEARS" size={54} />
      <Tag from={F.well + 6} to={F.their0 - X} x={540} y={H * 0.24} text="PROBABLY PAINTED IN THE 1500s" size={44} tone="white" />
      <Tag from={F.their0 + 6} to={F.eagle0 - X} x={540} y={H * 0.2} text="PAINTED ABOUT 1541" size={50} tone="white" />
      <Tag from={F.eagle0} to={F.had0 - X} x={540} y={H * 0.7} text="THE SIGN: AN EAGLE ON A CACTUS" size={46} />
      <Tag from={F.forest} to={F.then0 - X} x={540} y={H * 0.24} text="A FOREST: CHAPULTEPEC" size={50} />
      <Tag from={F.lava} to={F.then0 - X} x={540} y={H * 0.24 + 120} text="OLD LAVA: TIZAPAN" size={50} />
      <Tag from={F.then0 + 6} to={F.eagle1 - X} x={540} y={H * 0.2} text="PRINTED IN 1524, ABOUT 200 YEARS LATER" size={38} tone="white" />
      <Tag from={F.texcoco} to={F.eagle1 - X} x={540} y={H * 0.72} text="LAKE TEXCOCO" size={64} />
      <Tag from={F.that0 + 6} to={F.built - X} x={540} y={H * 0.72} text="MEXICO CITY TODAY" size={56} />
      <Tag from={F.built + 6} to={F.called1 - X} x={540} y={H * 0.2} text="XOCHIMILCO TODAY" size={50} tone="white" />
      <Tag from={F.tenoch} to={F.now - X} x={540} y={H * 0.72} text="TENOCHTITLAN" size={84} />
      <Tag from={F.y1096} to={F.in1325 - X} x={540} y={H * 0.68} text="TEACHING BY 1096" size={76} />
      <Tag from={F.theres + 6} to={F.in1325 - X} x={540} y={H * 0.2} text="MERTON COLLEGE TODAY" size={46} tone="white" />
      <Tag from={F.in1325 + 10} to={F.oriel - X} x={540} y={H * 0.08} text="MEXICA: BUILDING ISLANDS" size={44} tone="white" />
      <Tag from={F.colleges - 10} to={F.oriel - X} x={540} y={H * 0.86} text="OXFORD: ALREADY HAS COLLEGES" size={44} tone="white" />
      <Tag from={F.in1325 + 16} to={F.oriel - X} x={540} y={H * 0.08 + 90} text="MAP: 1524" size={34} />
      <Tag from={F.in1325 + 16} to={F.oriel - X} x={540} y={H * 0.86 - 90} text="MERTON TODAY" size={34} />
      <Tag from={F.y1326} to={F.island2 - X} x={540} y={H * 0.68} text="ORIEL: ROYAL CHARTER 1326" size={60} />
      <Tag from={F.oriel} to={F.island2 - X} x={540} y={H * 0.2} text="ORIEL COLLEGE TODAY" size={46} tone="white" />
      <Tag from={F.y1428} to={F.when0 - X} x={540} y={H * 0.2} text="1428–40" size={100} />
      <Tag from={F.aztec0} to={F.when0 - X} x={540} y={H * 0.8} text="THE AZTEC EMPIRE" size={72} tone="red" />
      <Tag from={F.hundred} to={F.two2 - X} x={540} y={H * 0.7} text="100,000+ PEOPLE BY 1519" size={64} />
      <Tag from={F.fell} to={F.and_ox - X} x={540} y={H * 0.2} text="1521" size={110} tone="red" />
      <Tag from={F.mexico2} to={F.and_ox - X} x={540} y={H * 0.72} text="TEMPLO MAYOR RUINS, TODAY" size={50} tone="white" />
      <Tag from={F.and_ox + 6} to={F.and_ox + 50} x={540} y={H * 0.7} text="STILL TEACHING" size={76} />
      <Tag from={F.a1} to={F.follow} x={540} y={H * 0.36} text="A: Oxford was teaching first" size={52} />
      <Tag from={F.b1} to={F.follow} x={540} y={H * 0.56} text="B: The Eastern Roman Empire was still standing" size={36} />
      <Tag from={F.b1 + 20} to={F.follow} x={540} y={H * 0.64} text="The Eastern Roman Empire lasted until 1453" size={36} tone="white" />

      {/* credits */}
      <Fine text={CREDIT.marsh} from={0} to={F.across0 - X} />
      <Fine text={CREDIT.globe} from={F.across0} to={F.well - X} />
      <Fine text={CREDIT.boturini} from={F.well} to={F.their0 - X} />
      <Fine text={CREDIT.mendoza} from={F.their0} to={F.had0 - X} />
      <Fine text={CREDIT.boturini} from={F.had0} to={F.then0 - X} />
      <Fine text={CREDIT.map1524} from={F.then0} to={F.eagle1 - X} />
      <Fine text={CREDIT.mendoza} from={F.eagle1} to={F.that0 - X} />
      <Fine text={CREDIT.flag} from={F.that0} to={F.built - X} />
      <Fine text={CREDIT.canal} from={F.built} to={F.called1 - X} />
      <Fine text={CREDIT.map1524} from={F.called1} to={F.now - X} />
      <Fine text={CREDIT.globe} from={F.now} to={F.theres - X} />
      <Fine text={CREDIT.merton} from={F.theres} to={F.oriel - X} />
      <Fine text={CREDIT.oriel} from={F.oriel} to={F.island2 - X} />
      <Fine text={CREDIT.map1524} from={F.island2} to={F.two2 - X} />
      <Fine text={CREDIT.templo} from={F.two2} to={F.and_ox - X} />
      <Fine text={CREDIT.merton} from={F.and_ox} to={F.and_ox + 50} />
      <Fine text={`${CREDIT.merton} · ${CREDIT.walls}`} from={F.so} to={F.follow} />
      <FollowCard from={F.follow} />
    </AbsoluteFill>
  );
};

export const aztecOxford: Short = {
  slug: "aztec-oxford",
  title: "The Aztec Capital Is Younger Than Something You Know",
  edit,
  looks: [{ id: "Story", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.2 },
    { at: F.across0, name: "whoosh", volume: 0.25 },
    { at: F.teach0 - 10, name: "pop", volume: 0.2 },
    { at: F.oxford0, name: "thud", volume: 0.35 },
    { at: F.y1096, name: "pop", volume: 0.2 },
    { at: F.y1428, name: "thud", volume: 0.25 },
    { at: F.fell, name: "rumble", volume: 0.3 },
    { at: F.and_ox + 50, name: "whoosh", volume: 0.2 },
    { at: F.a1, name: "pop", volume: 0.2 },
    { at: F.b1, name: "pop", volume: 0.2 },
  ],
};
