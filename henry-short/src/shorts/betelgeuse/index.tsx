import React from "react";
import { useCurrentFrame } from "remotion";
import { makeEdit } from "../../edit";
import { SANS, SERIF } from "../../fonts";
import type { Layout } from "../../layout";
import alignment from "../../generated/betelgeuse.alignment.json";
import { Starfield } from "../../scenes/space";
import type { Short } from "../types";
import { ease, ramp } from "../altar-stone/shots";

// Betelgeuse, cut for retention: 27 shots, each opening on a punch-in and moving all the time, with a
// mid-shot change (a slam of text, a counter, a zoom) so something new lands every ~2 s. It opens mid-
// action on the boiling surface and the last shot zooms back into it, so the end loops into the start.
//
// VO: Kokoro (`npm run tts -- betelgeuse --speed 1.1 --trim 0.18`) from script/betelgeuse.txt,
// fact-checked in factcheck/betelgeuse.json. On-screen claims: review/betelgeuse.a6.md. Drawn rules
// from the SOURCES block: the dust covers part (about a quarter) of the star, in its southern half
// (NASA20, M21); no distance is given as one number (claim 9); both supernova flashes are labelled
// as imagined, not shown as fact; the companion, its orbit and the light curve are schematic.
const edit = makeEdit({
  alignment,
  maxWords: 4,
  keyPhrases: [["two-thirds"], ["explode?"], ["explode."], ["four", "hundred", "million", "Suns"], ["dust"], ["hundreds", "of", "years"], ["six", "years"], ["hidden", "companion", "star."], ["Siwarha,"], ["her", "bracelet."], ["wake."], ["boat"], ["hundred", "thousand", "years"], ["harm"], ["November", "2027."]],
  breakAfter: ["2019,", "February,", "explode?", "space,", "cycle,", "long,", "century,", "2024,", "star,", "predicted,", "Siwarha,", "2026,", "atmosphere,", "day,", "does,"],
});

const at = edit.at;
const F = {
  night: at("night"),
  fade: at("fade"),
  feb: at("by"),
  thirds: at("two-thirds"),
  people: at("people"),
  explode: at("explode"),
  wasnt: at("wasn't"),
  size: at("betelgeuse", 1),
  four: at("four"),
  hubble: at("hubble"),
  burst: at("burst"),
  out: at("out"),
  dust: at("dust"),
  blocked: at("blocked"),
  april: at("by", 1),
  normal: at("normal"),
  dimming: at("dimming"),
  far: at("betelgeuse", 2),
  hundreds: at("hundreds"),
  but: at("but"),
  slow: at("slow"),
  six: at("six"),
  century: at("for"),
  companion: at("companion"),
  y2024: at("2024"),
  glimpse: at("glimpse"),
  hugging: at("hugging"),
  named: at("named"),
  bracelet: at("bracelet"),
  y2026: at("2026"),
  wake: at("wake"),
  orbits: at("orbits"),
  like: at("like"),
  finally: at("finally"),
  soWill: at("will"),
  yes: at("yes"),
  study: at("but", 1),
  thousand: at("thousand"),
  when: at("when"),
  harm: at("harm"),
  scopes: at("telescopes", 1),
  november: at("november"),
  end: edit.duration,
};

const INK = "#f6efe6";
const DIM = "#b3a89a";
const GOLD = "#f1c74f";
const RED = "#ff6a3d";
const BLUE = "#9cc7ff";
const GREEN = "#8fe0a0";
const SHADOW = "0 3px 14px rgba(0,0,0,0.95), 0 0 30px rgba(0,0,0,0.75)";

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const D = Math.PI / 180;
const rnd = (i: number, k = 1) => {
  const s = Math.sin(i * 127.1 * k + k * 3.7) * 43758.5453;
  return s - Math.floor(s);
};

// ---------------------------------------------------------------- the star

// The convection blobs on the disc, seeded.
const CELLS = Array.from({ length: 16 }, (_, i) => ({ x: rnd(i, 1), y: rnd(i, 2), s: 0.16 + 0.16 * rnd(i, 3) }));

export const Betelgeuse: React.FC<{ x: number; y: number; r: number; dark: number; dust: number; f: number; aura: number }> = ({ x, y, r, dark, dust, f, aura }) => (
  <>
    {/* The extended outer atmosphere: the companion orbits inside it (NASA26). */}
    <div style={{ position: "absolute", left: x - r * 2.8, top: y - r * 2.8, width: r * 5.6, height: r * 5.6, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,120,60,${0.22 * aura}) 30%, rgba(255,90,40,${0.08 * aura}) 55%, transparent 72%)` }} />
    <div style={{ position: "absolute", left: x - r * 1.5, top: y - r * 1.5, width: r * 3, height: r * 3, borderRadius: "50%", background: `radial-gradient(circle, rgba(255,150,80,${0.35 * (1 - dark)}) 30%, transparent 68%)` }} />
    <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", background: "radial-gradient(circle at 42% 40%, #ffd9a0 0%, #ff9a4a 40%, #d2461f 78%, #6a1a0a 100%)" }}>
      {CELLS.map((c, i) => (
        <div key={i} style={{ position: "absolute", left: (c.x + 0.03 * Math.sin(f / 30 + i)) * 2 * r - c.s * r, top: (c.y + 0.02 * Math.cos(f / 37 + i)) * 2 * r - c.s * r, width: c.s * 2 * r, height: c.s * 2 * r, borderRadius: "50%", background: i % 3 ? "radial-gradient(circle, rgba(255,230,170,0.38), transparent 70%)" : "radial-gradient(circle, rgba(120,30,10,0.4), transparent 70%)" }} />
      ))}
      {/* The dust: a dark veil over the southern part of the disc. */}
      <div style={{ position: "absolute", inset: 0, background: `radial-gradient(ellipse 85% 60% at 40% 92%, rgba(25,10,6,${0.92 * dust}) 0%, rgba(25,10,6,${0.6 * dust}) 45%, transparent 75%)` }} />
      <div style={{ position: "absolute", inset: 0, background: `rgba(0,0,0,${dark})` }} />
    </div>
  </>
);

// ---------------------------------------------------------------- shared pieces

const Fill: React.FC<{ c: string; o?: number }> = ({ c, o = 1 }) => <div style={{ position: "absolute", left: -700, top: -800, width: 3320, height: 2800, background: c, opacity: o }} />;

// A word or two of kinetic text: slams in from 140 % to 100 % with a little overshoot.
const Slam: React.FC<{ t: number; x: number; y: number; size: number; color?: string; children: React.ReactNode; sub?: string }> = ({ t, x, y, size, color = INK, children, sub }) => {
  if (t < 0) return null;
  const k = Math.min(1, t / 6);
  const s = t < 6 ? lerp(1.45, 0.96, ease(k)) : lerp(0.96, 1, ease(Math.min(1, (t - 6) / 5)));
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", scale: String(s), opacity: Math.min(1, t / 3), textAlign: "center", whiteSpace: "pre" }}>
      <div style={{ fontFamily: SANS, fontWeight: 900, fontSize: size, lineHeight: 1, letterSpacing: "0.02em", textTransform: "uppercase", color, textShadow: SHADOW }}>{children}</div>
      {sub ? <div style={{ fontFamily: SERIF, fontStyle: "italic", fontSize: size * 0.32, color: DIM, marginTop: 10, textShadow: SHADOW }}>{sub}</div> : null}
    </div>
  );
};

const Tag: React.FC<{ x: number; y: number; text: string; o?: number; color?: string; size?: number }> = ({ x, y, text, o = 1, color = DIM, size = 26 }) =>
  o <= 0 ? null : <div style={{ position: "absolute", left: x, top: y, translate: "-50% 0", textAlign: "center", fontFamily: SANS, fontWeight: 700, fontSize: size, letterSpacing: "0.12em", textTransform: "uppercase", color, opacity: o, textShadow: SHADOW, whiteSpace: "pre" }}>{text}</div>;

// Orion, simplified: the seven bright stars. Betelgeuse is first.
const ORION = [
  { x: 0, y: 0, r: 9 },
  { x: 230, y: 25, r: 7 },
  { x: 92, y: 230, r: 5 },
  { x: 124, y: 218, r: 5 },
  { x: 156, y: 206, r: 5 },
  { x: 45, y: 430, r: 6 },
  { x: 255, y: 415, r: 8 },
];
const LINES = [[0, 1], [0, 2], [1, 4], [2, 3], [3, 4], [2, 5], [4, 6]];

// The night sky from the ground: Orion over a dark hill line. `bright` is Betelgeuse's brightness.
const Sky: React.FC<{ ox: number; oy: number; bright: number; scope?: number }> = ({ ox, oy, bright, scope = 0 }) => (
  <>
    <Fill c="linear-gradient(#050816 0%, #0b1534 55%, #1d1a3a 78%, #2a1d33 100%)" />
    <Starfield drift={0.02} />
    <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
      <g transform={`translate(${ox} ${oy})`}>
        {LINES.map(([a, c], i) => (
          <line key={i} x1={ORION[a].x} y1={ORION[a].y} x2={ORION[c].x} y2={ORION[c].y} stroke="rgba(200,210,255,0.22)" strokeWidth={2} />
        ))}
        {ORION.map((s, i) =>
          i === 0 ? (
            <g key={i}>
              <circle r={s.r * 4} fill="#ffb36b" opacity={0.25 * bright} />
              <circle r={s.r * (0.5 + 0.5 * bright)} fill="#ffb36b" opacity={0.35 + 0.65 * bright} />
            </g>
          ) : (
            <g key={i}>
              <circle cx={s.x} cy={s.y} r={s.r * 2.4} fill="#cfe0ff" opacity={0.18} />
              <circle cx={s.x} cy={s.y} r={s.r} fill="#e8efff" />
            </g>
          ),
        )}
      </g>
      {/* Hills and trees, in silhouette. */}
      <path d="M-700 860 C 0 780, 300 820, 620 790 S 1200 740, 1500 800 S 2300 760, 2700 820 L 2700 1900 L -700 1900 Z" fill="#05060c" />
      {Array.from({ length: 14 }, (_, i) => {
        const x = 380 + i * 95 + 30 * rnd(i, 5);
        const h = 50 + 70 * rnd(i, 6);
        return <path key={i} d={`M${x} ${805 - h} L${x - 22} ${812} L${x + 22} ${812} Z`} fill="#05060c" />;
      })}
      {scope > 0 ? (
        <g opacity={scope} transform="translate(1180 790)">
          <rect x={-10} y={-8} width={20} height={70} fill="#05060c" />
          <line x1={0} y1={0} x2={-40} y2={60} stroke="#05060c" strokeWidth={8} />
          <line x1={0} y1={0} x2={40} y2={60} stroke="#05060c" strokeWidth={8} />
          <rect x={-14} y={-150} width={34} height={170} rx={6} fill="#05060c" transform="rotate(-28)" />
        </g>
      ) : null}
    </svg>
  </>
);

// A supernova as people imagined it: a white flash and expanding rings. Always labelled "imagined".
const Boom: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) =>
  t < 0 ? null : (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        {[0, 7, 14].map((d) => {
          const k = Math.max(0, t - d);
          return k > 0 ? <circle key={d} cx={x} cy={y} r={60 + k * 34} fill="none" stroke={d ? "#ffd27a" : "#fff"} strokeWidth={Math.max(2, 26 - k)} opacity={Math.max(0, 1 - k / 26)} /> : null;
        })}
      </svg>
      <div style={{ position: "absolute", left: x - 700, top: y - 700, width: 1400, height: 1400, borderRadius: "50%", background: "radial-gradient(circle, rgba(255,255,255,0.95) 0%, rgba(255,220,150,0.6) 25%, transparent 60%)", opacity: Math.max(0, 1 - t / 18), scale: String(0.4 + t / 14) }} />
    </>
  );

const Meter: React.FC<{ x: number; y: number; w: number; v: number; label: string }> = ({ x, y, w, v, label }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y, width: w }}>
    <div style={{ fontFamily: SANS, fontWeight: 800, fontSize: 24, letterSpacing: "0.14em", color: DIM, textShadow: SHADOW, marginBottom: 10 }}>{label}</div>
    <div style={{ height: 30, borderRadius: 15, background: "rgba(40,30,40,0.9)", overflow: "hidden", boxShadow: "0 0 0 2px rgba(255,255,255,0.08)" }}>
      <div style={{ width: `${v * 100}%`, height: "100%", background: "linear-gradient(90deg, #d2461f, #ffb36b)" }} />
    </div>
  </div>
);

// ---------------------------------------------------------------- the shots

type Shot = { at: number; flash?: boolean; render: (t: number, len: number, L: Layout) => React.ReactNode };
const v = (L: Layout, a: number, b: number) => (L.vertical ? a : b);
const CX = 960;
const CY = 400;

// The near-limb particles of the outburst, seeded directions out of the southeast limb.
const BURST = Array.from({ length: 70 }, (_, i) => ({ a: (95 + 60 * rnd(i, 7)) * D, s: 0.5 + rnd(i, 8), z: 4 + 10 * rnd(i, 9) }));

const SHOTS: Shot[] = [
  // 1. Hook, mid-action: the boiling surface filling the frame.
  {
    at: 0,
    render: (t, len, L) => (
      <>
        <Fill c="#04030a" />
        <Betelgeuse x={CX + 120} y={CY + 980} r={1050} dark={0} dust={0} f={t * 2.2} aura={1} />
        <Slam t={t - 14} x={CX} y={v(L, -40, 120)} size={110} color={GOLD}>
          2019
        </Slam>
      </>
    ),
  },
  // 2. From the ground: Orion, and the shoulder star fading.
  {
    at: F.night,
    render: (t, len, L) => {
      const b = 1 - 0.75 * ease(ramp(t, F.fade - F.night, len));
      return (
        <>
          <Sky ox={v(L, 760, 700)} oy={v(L, 120, 160)} bright={b} />
          <Tag x={v(L, 790, 730)} y={v(L, 50, 90)} text="Betelgeuse" color="#ffb36b" size={30} />
        </>
      );
    },
  },
  // 3. Close: the star darkening, the meter dropping, "⅔ gone".
  {
    at: F.feb,
    render: (t, len, L) => {
      const b = 1 - 0.7 * ease(ramp(t, 0, F.thirds - F.feb + 14));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY - 20} r={300} dark={0.55 * (1 - b)} dust={(1 - b) / 0.7} f={t} aura={0.3} />
          <Meter x={CX} y={v(L, 760, 800)} w={v(L, 700, 820)} v={b} label="BRIGHTNESS · OCT 2019 → FEB 2020" />
          <Slam t={t - (F.thirds - F.feb)} x={CX} y={CY - 20} size={130} color={GOLD} sub="of its light, gone">
            ⅔
          </Slam>
        </>
      );
    },
  },
  // 4. What people imagined: the star swells, then a flash. Labelled "imagined".
  {
    at: F.people,
    render: (t, len, L) => {
      const k = F.explode - F.people;
      const swell = ease(ramp(t, 0, k));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY} r={260 + 70 * swell} dark={0.25} dust={0.5} f={t * 3} aura={swell} />
          <Boom x={CX} y={CY} t={t - k} />
          <Slam t={t - k - 4} x={CX} y={CY} size={v(L, 96, 140)} color={GOLD}>
            Supernova?
          </Slam>
          <Tag x={CX} y={v(L, -120, 40)} text="what people imagined" size={24} />
        </>
      );
    },
  },
  // 5. "It wasn't." Struck out, on black.
  {
    at: F.wasnt,
    render: (t, len, L) => (
      <>
        <Fill c="#000" />
        <Slam t={20} x={CX} y={CY} size={v(L, 96, 140)} color={DIM}>
          Supernova?
        </Slam>
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          <line x1={CX - 380} y1={CY + 50} x2={CX - 380 + 760 * ease(ramp(t, 2, 8))} y2={CY + 50 - 100 * ease(ramp(t, 2, 8))} stroke={RED} strokeWidth={22} strokeLinecap="round" />
        </svg>
      </>
    ),
  },
  // 6. Scale: from the Sun filling the frame out to Betelgeuse, the Sun at 1/750 of its radius.
  {
    at: F.size,
    render: (t, len, L) => {
      const e = ease(ramp(t, 6, len - 30));
      const s = Math.exp(lerp(0, Math.log(1 / 750), e)); // camera scale
      const rS = 280; // the Sun at s = 1
      const rB = rS * 750; // Betelgeuse in the same units
      // World: Betelgeuse at the origin, the Sun just off its limb.
      const sun = { x: rB + rS * 2.5, y: 0 };
      const look = { x: lerp(sun.x, 0, ease(ramp(t, len * 0.45, len - 20))), y: 0 };
      const sx = (wx: number) => CX + (wx - look.x) * s;
      const sy = (wy: number) => CY + (wy - look.y) * s;
      const sunR = Math.max(1.2, rS * s);
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.02} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <defs>
              <radialGradient id="bg-star" cx="42%" cy="40%" r="60%">
                <stop offset="0" stopColor="#ffd9a0" />
                <stop offset="0.45" stopColor="#ff9a4a" />
                <stop offset="0.85" stopColor="#d2461f" />
                <stop offset="1" stopColor="#6a1a0a" />
              </radialGradient>
              <radialGradient id="sun" cx="45%" cy="42%" r="60%">
                <stop offset="0" stopColor="#fffbe0" />
                <stop offset="0.6" stopColor="#ffe27a" />
                <stop offset="1" stopColor="#f2a03a" />
              </radialGradient>
            </defs>
            <circle cx={sx(0)} cy={sy(0)} r={rB * s} fill="url(#bg-star)" />
            <circle cx={sx(sun.x)} cy={sy(sun.y)} r={sunR} fill="url(#sun)" />
            {sunR < 40 ? <circle cx={sx(sun.x)} cy={sy(sun.y)} r={22} fill="none" stroke={GOLD} strokeWidth={4} /> : null}
          </svg>
          <Tag x={sx(sun.x)} y={sy(sun.y) + Math.max(sunR, 22) + 18} text={"The Sun\nto scale"} color={GOLD} size={26} />
          <Slam t={t - (F.four - F.size)} x={CX} y={v(L, 820, 840)} size={v(L, 64, 72)} color={GOLD} sub="Suns could fit inside">
            400,000,000+
          </Slam>
        </>
      );
    },
  },
  // 7. Hubble sees hot gas burst off the limb.
  {
    at: F.hubble,
    flash: true,
    render: (t, len, L) => {
      const k = t - (F.burst - F.hubble);
      const o = { x: CX - 150, y: CY + 330 };
      return (
        <>
          <Fill c="#04030a" />
          <Betelgeuse x={CX + 260} y={CY - 260} r={720} dark={0} dust={0} f={t * 2} aura={0.4} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            {k > 0
              ? BURST.map((p, i) => {
                  const d = k * p.s * 9;
                  return <circle key={i} cx={o.x + Math.cos(p.a) * d} cy={o.y + Math.sin(p.a) * d} r={p.z * (1 + k / 30)} fill={i % 4 ? "#ffe9a8" : "#fff"} opacity={Math.max(0, 0.95 - k / 90)} />;
                })
              : null}
          </svg>
          <Tag x={CX} y={v(L, -120, 40)} text="Hubble · Sept–Nov 2019" color={GOLD} size={28} />
          <Slam t={k} x={CX - 60} y={v(L, 720, 760)} size={86} color={GOLD}>
            Hot gas
          </Slam>
        </>
      );
    },
  },
  // 8. Out in space, it cools: gold to dark, gathering into dust.
  {
    at: F.out,
    render: (t, len, L) => {
      const cool = ease(ramp(t, 0, F.dust - F.out + 10));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.06} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            {BURST.map((p, i) => {
              const d = 220 + (60 + t) * p.s * 4;
              const x = CX - 140 + Math.cos(p.a - 40 * D) * d * 0.9 - t * 2;
              const y = CY - 100 + Math.sin(p.a - 40 * D) * d * 0.6;
              const c = `rgb(${Math.round(lerp(255, 70, cool))},${Math.round(lerp(225, 40, cool))},${Math.round(lerp(160, 30, cool))})`;
              return <circle key={i} cx={x} cy={y} r={p.z * lerp(1.2, 2.6, cool)} fill={c} opacity={0.9} />;
            })}
          </svg>
          <Slam t={t - (F.dust - F.out)} x={CX} y={v(L, 760, 800)} size={110} color={INK}>
            Dust
          </Slam>
        </>
      );
    },
  },
  // 9. Pulled back: the dust over the southern part of the star; it dims.
  {
    at: F.blocked,
    render: (t, len, L) => {
      const k = ease(ramp(t, 0, 16));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY - 20} r={lerp(360, 290, k)} dark={0.35 * k} dust={k} f={t} aura={0.3} />
          <Tag x={CX} y={CY + 300} text={"Dust cloud\nblocked ~¼ of the star"} color={INK} size={28} o={k} />
          <Meter x={CX} y={v(L, 800, 820)} w={v(L, 700, 820)} v={1 - 0.7 * k} label="BRIGHTNESS" />
        </>
      );
    },
  },
  // 10. Timelapse to April 2020: the months flip, the star recovers.
  {
    at: F.april,
    render: (t, len, L) => {
      const months = ["Dec 2019", "Jan 2020", "Feb 2020", "Mar 2020", "Apr 2020"];
      const k = ramp(t, 0, F.normal - F.april);
      const m = Math.min(4, Math.floor(k * 5));
      const b = m < 2 ? 0.3 + 0.1 * m : lerp(0.4, 1, ease((k - 0.4) / 0.6));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY - 20} r={290} dark={0.55 * (1 - b)} dust={(1 - b) / 0.7} f={t * 4} aura={0.3} />
          <Slam key={m} t={(t % (len / 5 + 0.01)) + 6} x={CX} y={v(L, -110, 70)} size={72} color={m === 4 ? GREEN : INK}>
            {months[m]}
          </Slam>
          <Meter x={CX} y={v(L, 800, 820)} w={v(L, 700, 820)} v={b} label="BRIGHTNESS" />
        </>
      );
    },
  },
  // 11. Pattern interrupt: "2019" crossed out, years rewinding to when the light left.
  {
    at: F.dimming,
    flash: true,
    render: (t, len) => {
      const k = ease(ramp(t, 8, len - 6));
      const year = Math.round(lerp(2019, 1400, k));
      return (
        <>
          <Fill c="#0a0612" />
          <Starfield drift={0.1} />
          <Slam t={20} x={CX} y={CY - 80} size={160} color={k > 0.02 ? GOLD : INK}>
            {k > 0.98 ? "~1300–1500" : String(year)}
          </Slam>
          <Tag x={CX} y={CY + 60} text={k > 0.98 ? "when that light left the star" : "rewinding"} color={DIM} size={28} />
          {t < 8 ? (
            <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
              <line x1={CX - 220} y1={CY - 60} x2={CX - 220 + 440 * ease(ramp(t, 0, 5))} y2={CY - 110} stroke={RED} strokeWidth={18} strokeLinecap="round" />
            </svg>
          ) : null}
        </>
      );
    },
  },
  // 12. Tracking a pulse of light from Betelgeuse to Earth, the stars streaming past.
  {
    at: F.far,
    render: (t, len, L) => {
      const k = ramp(t, 0, len);
      return (
        <>
          <Fill c="#03040a" />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            {Array.from({ length: 90 }, (_, i) => {
              const y = -200 + 1200 * rnd(i, 11);
              const x = ((2400 * rnd(i, 12) - t * (8 + 14 * rnd(i, 13))) % 2400 + 2400) % 2400 - 240;
              return <line key={i} x1={x} y1={y} x2={x + 40 + 60 * rnd(i, 14)} y2={y} stroke="#cdd6ff" strokeWidth={2} opacity={0.5} />;
            })}
            <circle cx={CX} cy={CY} r={70} fill={GOLD} opacity={0.18} />
            <circle cx={CX} cy={CY} r={22} fill="#fff6c8" />
            <line x1={CX - 500} y1={CY} x2={CX - 30} y2={CY} stroke={GOLD} strokeWidth={6} opacity={0.5} />
            {/* Betelgeuse falling behind, Earth arriving. */}
            <circle cx={lerp(CX - 300, CX - 1400, k)} cy={CY} r={60} fill="#ff9a4a" />
            <circle cx={lerp(CX + 1500, CX + 260, ease(ramp(t, len * 0.55, len)))} cy={CY} r={46} fill="#5aa2ff" />
          </svg>
          <Tag x={CX} y={CY + 80} text="a pulse of its light" color={GOLD} size={26} />
          <Slam t={t - (F.hundreds - F.far)} x={CX} y={v(L, 760, 800)} size={v(L, 64, 72)} color={INK} sub="estimates: 530 to 725 light-years">
            Hundreds of years
          </Slam>
        </>
      );
    },
  },
  // 13. Pattern interrupt: mystery #2.
  {
    at: F.but,
    flash: true,
    render: (t, len, L) => (
      <>
        <Fill c="#0b0714" />
        <Slam t={t} x={CX} y={CY - 40} size={v(L, 130, 150)} color={GOLD} sub="the star had a second one">
          {"Mystery\n#2"}
        </Slam>
      </>
    ),
  },
  // 14. The slow cycle, drawn across the frame as the camera pans along it.
  {
    at: F.slow,
    render: (t, len, L) => {
      const pan = t * 3.2;
      const W = 2600;
      const path = Array.from({ length: 200 }, (_, i) => {
        const x = 300 + (W * i) / 199 - pan;
        const y = CY + 60 + 90 * Math.sin((i / 199) * 2 * Math.PI * 2.5) + 18 * Math.sin((i / 199) * 2 * Math.PI * 22);
        return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
      }).join(" ");
      const per = W / 2.5;
      return (
        <>
          <Fill c="#06050c" />
          <Starfield drift={0.02} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <path d={path} fill="none" stroke="#ffb36b" strokeWidth={8} strokeDasharray={6000} strokeDashoffset={6000 * (1 - ease(ramp(t, 0, len * 0.7)))} />
            <g opacity={ramp(t, F.six - F.slow - 4, F.six - F.slow + 6)}>
              <line x1={300 + per * 0.6 - pan} y1={CY + 220} x2={300 + per * 1.6 - pan} y2={CY + 220} stroke={GOLD} strokeWidth={6} />
            </g>
          </svg>
          <Tag x={300 + per * 1.1 - pan} y={CY + 236} text="~6 years" color={GOLD} size={34} o={ramp(t, F.six - F.slow - 4, F.six - F.slow + 6)} />
          <Tag x={CX} y={v(L, -120, 40)} text="brightness · schematic" color={DIM} size={24} />
        </>
      );
    },
  },
  // 15. Old suspicion, in sepia: a dashed orbit and a question mark.
  {
    at: F.century,
    render: (t, len, L) => {
      const th = (120 - t * 0.8) * D;
      return (
        <div style={{ filter: "sepia(0.85) contrast(1.05)", position: "absolute", inset: 0 }}>
          <Fill c="#0a0806" />
          <Starfield drift={0.02} />
          <Betelgeuse x={CX} y={CY} r={170} dark={0.1} dust={0} f={t} aura={0.6} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <circle cx={CX} cy={CY} r={330} fill="none" stroke={INK} strokeWidth={4} strokeDasharray="14 14" opacity={0.6} />
            <text x={CX + 330 * Math.cos(th)} y={CY + 330 * Math.sin(th) + 24} textAnchor="middle" fontFamily={SANS} fontWeight={900} fontSize={72} fill={INK}>
              ?
            </text>
          </svg>
          <Slam t={t - (F.companion - F.century)} x={CX} y={v(L, 820, 840)} size={60} color={INK} sub="suspected for about a century">
            {"A hidden\ncompanion?"}
          </Slam>
        </div>
      );
    },
  },
  // 16. Through the telescope: a blurred star in the eyepiece, Gemini North, 2024.
  {
    at: F.y2024,
    flash: true,
    render: (t, len, L) => {
      const z = lerp(1, 1.4, ease(ramp(t, 0, len)));
      return (
        <>
          <Fill c="#000" />
          <div style={{ position: "absolute", left: CX - 380, top: CY - 380, width: 760, height: 760, borderRadius: "50%", overflow: "hidden", background: "#05040a", boxShadow: "0 0 0 10px #1c1c22, 0 0 80px rgba(0,0,0,0.9)" }}>
            <div style={{ position: "absolute", left: 380 - 160 * z, top: 380 - 160 * z, width: 320 * z, height: 320 * z, borderRadius: "50%", background: "radial-gradient(circle, #ffe2b0 0%, #ff9a4a 35%, rgba(210,70,31,0.5) 60%, transparent 75%)", filter: "blur(6px)" }} />
            {Array.from({ length: 40 }, (_, i) => (
              <div key={i} style={{ position: "absolute", left: 380 + (rnd(i, 21) - 0.5) * 300 * z, top: 380 + (rnd(i, 22) - 0.5) * 300 * z, width: 6, height: 6, borderRadius: "50%", background: "#ffd9a0", opacity: 0.3 * rnd(i + Math.floor(t / 3), 23) }} />
            ))}
          </div>
          <Tag x={CX} y={v(L, -120, 30)} text={"Gemini North telescope · 2024"} color={GOLD} size={28} />
        </>
      );
    },
  },
  // 17. Zoom in: a faint dot, blinking, "likely".
  {
    at: F.glimpse,
    render: (t) => {
      const blink = 0.55 + 0.45 * Math.sin(t / 3);
      const dot = { x: CX - 120, y: CY + 230 };
      return (
        <>
          <Fill c="#000" />
          <div style={{ position: "absolute", left: CX - 420, top: CY - 420, width: 840, height: 840, borderRadius: "50%", overflow: "hidden", background: "#05040a", boxShadow: "0 0 0 10px #1c1c22" }}>
            <div style={{ position: "absolute", left: 420 - 260, top: 420 - 260, width: 520, height: 520, borderRadius: "50%", background: "radial-gradient(circle, #ffe2b0 0%, #ff9a4a 35%, rgba(210,70,31,0.5) 60%, transparent 75%)", filter: "blur(5px)" }} />
          </div>
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <circle cx={dot.x} cy={dot.y} r={9} fill="#dfeaff" opacity={blink} />
            <circle cx={dot.x} cy={dot.y} r={34 + 4 * Math.sin(t / 4)} fill="none" stroke={BLUE} strokeWidth={4} opacity={ramp(t, 4, 10)} />
          </svg>
          <Slam t={t - 8} x={dot.x} y={dot.y + 90} size={54} color={BLUE} sub="a likely glimpse">
            A faint star?
          </Slam>
        </>
      );
    },
  },
  // 18. Hugging the edge: tighter still, the dot at the giant's limb.
  {
    at: F.hugging,
    render: (t, len, L) => {
      const th = (128 - t * 0.15) * D;
      const r = 300;
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY} r={r} dark={0} dust={0} f={t} aura={1} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <circle cx={CX + r * 1.25 * Math.cos(th)} cy={CY + r * 1.25 * Math.sin(th)} r={10} fill="#e6f0ff" />
            <circle cx={CX + r * 1.25 * Math.cos(th)} cy={CY + r * 1.25 * Math.sin(th)} r={30} fill={BLUE} opacity={0.25} />
          </svg>
          <Tag x={CX} y={v(L, 790, 800)} text="hugging the edge of the giant" color={BLUE} size={28} />
        </>
      );
    },
  },
  // 19. The name, in big type: SIWARHA, "her bracelet", a bead circling like one.
  {
    at: F.named,
    flash: true,
    render: (t, len, L) => {
      const th = t * 4 * D;
      return (
        <>
          <Fill c="#070512" />
          <Starfield drift={0.03} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <ellipse cx={CX} cy={CY} rx={380} ry={120} fill="none" stroke={BLUE} strokeWidth={3} opacity={0.4} />
            <circle cx={CX + 380 * Math.cos(th)} cy={CY + 120 * Math.sin(th)} r={14} fill="#e6f0ff" />
          </svg>
          <Slam t={t - 6} x={CX} y={CY - 10} size={v(L, 130, 150)} color={BLUE}>
            Siwarha
          </Slam>
          <Slam t={t - (F.bracelet - F.named) + 4} x={CX} y={CY + 120} size={56} color={INK}>
            “her bracelet”
          </Slam>
        </>
      );
    },
  },
  // 20. Top-down: the orbit, and the wake growing behind it. Reported 2026.
  {
    at: F.y2026,
    render: (t, len, L) => {
      const r = 150;
      const orbit = 1.9 * r;
      const th = (110 - t * 0.9) * D;
      const grow = ease(ramp(t, F.wake - F.y2026 - 20, F.wake - F.y2026 + 10));
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={CX} y={CY} r={r} dark={0} dust={0} f={t} aura={1} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <circle cx={CX} cy={CY} r={orbit} fill="none" stroke={BLUE} strokeWidth={2} strokeDasharray="6 12" opacity={0.4} />
            {Array.from({ length: 30 }, (_, i) => {
              const a = th + (i + 1) * 5 * D;
              const rr = orbit + i * 2.6;
              return <circle key={i} cx={CX + rr * Math.cos(a)} cy={CY + rr * Math.sin(a)} r={6 + i * 1.8} fill="#8a2412" opacity={grow * 0.55 * (1 - i / 30)} />;
            })}
            <circle cx={CX + orbit * Math.cos(th)} cy={CY + orbit * Math.sin(th)} r={22} fill={BLUE} opacity={0.3} />
            <circle cx={CX + orbit * Math.cos(th)} cy={CY + orbit * Math.sin(th)} r={8} fill="#e6f0ff" />
          </svg>
          <Tag x={CX} y={v(L, -120, 30)} text={"Hubble + ground telescopes · reported 2026"} color={DIM} size={24} />
          <Slam t={t - (F.wake - F.y2026)} x={CX} y={v(L, 790, 810)} size={90} color="#ff9b84">
            Its wake
          </Slam>
        </>
      );
    },
  },
  // 21. Riding along: the companion close up, ploughing through glowing layers of atmosphere.
  {
    at: F.orbits,
    render: (t, len, L) => (
      <>
        <Fill c="linear-gradient(160deg, #2a0d08 0%, #5a1a0c 45%, #1a0605 100%)" />
        <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
          {Array.from({ length: 6 }, (_, j) => (
            <path key={j} d={`M-600 ${150 + j * 150} C 400 ${60 + j * 150 + 30 * Math.sin(t / 20 + j)}, 1500 ${230 + j * 150}, 2600 ${120 + j * 150}`} fill="none" stroke="#ff8a50" strokeWidth={60 - j * 6} opacity={0.08 + 0.03 * j} transform={`translate(${-((t * (6 + j * 2)) % 400)} 0)`} />
          ))}
          {Array.from({ length: 24 }, (_, i) => (
            <circle key={i} cx={CX - 60 - i * 34} cy={CY + Math.sin(i / 3) * (6 + i * 3)} r={14 + i * 4} fill="#2a0905" opacity={0.6 * (1 - i / 24)} />
          ))}
          <circle cx={CX} cy={CY} r={70} fill={BLUE} opacity={0.25} />
          <circle cx={CX} cy={CY} r={30} fill="#e6f0ff" />
        </svg>
        <Tag x={CX} y={v(L, -120, 30)} text={"inside the giant's outer atmosphere"} color={INK} size={26} />
        <Tag x={CX} y={CY + 90} text="Siwarha" color={BLUE} size={32} />
      </>
    ),
  },
  // 22. Like a boat through water: the same V-shaped wake, side by side.
  {
    at: F.like,
    flash: true,
    render: (t, len, L) => {
      const half = v(L, 0, 1);
      const W = { x: CX, y: half ? CY : CY - 230 };
      const S = { x: CX, y: half ? CY : CY + 230 };
      const boatX = half ? CX - 420 : CX;
      const starX = half ? CX + 420 : CX;
      const wake = (x: number, y: number, c: string) => (
        <g>
          {Array.from({ length: 6 }, (_, i) => {
            const d = ((t * 3 + i * 28) % 170) + 20;
            return <path key={i} d={`M${x - d * 1.4} ${y - d * 0.6} L${x - 30} ${y} L${x - d * 1.4} ${y + d * 0.6}`} fill="none" stroke={c} strokeWidth={5} opacity={Math.max(0, 1 - d / 190)} />;
          })}
        </g>
      );
      return (
        <>
          <Fill c="#04030a" />
          <div style={{ position: "absolute", left: boatX - 300, top: W.y - 170, width: 600, height: 340, borderRadius: 24, background: "linear-gradient(#1d4f7a, #0d2d4d)" }} />
          <div style={{ position: "absolute", left: starX - 300, top: S.y - 170, width: 600, height: 340, borderRadius: 24, background: "radial-gradient(circle at 70% 50%, #6a2410, #2a0a06)" }} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            {wake(boatX + 120, W.y, "#d8f0ff")}
            <path d={`M${boatX + 60} ${W.y - 22} L${boatX + 190} ${W.y - 22} L${boatX + 220} ${W.y} L${boatX + 190} ${W.y + 22} L${boatX + 60} ${W.y + 22} Z`} fill="#f4f0e8" />
            {wake(starX + 120, S.y, "#ff9b84")}
            <circle cx={starX + 140} cy={S.y} r={22} fill="#e6f0ff" />
          </svg>
          <Tag x={boatX} y={W.y + 180} text="boat · water" color={DIM} size={24} />
          <Tag x={starX} y={S.y + 180} text="Siwarha · atmosphere" color={DIM} size={24} />
        </>
      );
    },
  },
  // 23. Orbit and cycle together: one lap, one dip.
  {
    at: F.finally,
    render: (t, len, L) => {
      const ph = (t / len) * 2 * Math.PI;
      const ox = CX + v(L, 0, -300);
      const oy = CY - v(L, 120, 0);
      const r = 90;
      const cx = CX + v(L, -330, 120);
      const cy = CY + v(L, 330, 60);
      const w = v(L, 660, 620);
      const pts = Array.from({ length: 120 }, (_, i) => `${i ? "L" : "M"}${(cx + (w * i) / 119).toFixed(1)},${(cy - 50 * Math.cos((i / 119) * 2 * Math.PI)).toFixed(1)}`).join(" ");
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={ox} y={oy} r={r} dark={0} dust={0} f={t} aura={1} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <circle cx={ox} cy={oy} r={r * 1.9} fill="none" stroke={BLUE} strokeWidth={2} strokeDasharray="6 10" opacity={0.5} />
            <circle cx={ox + r * 1.9 * Math.cos(ph - Math.PI / 2)} cy={oy + r * 1.9 * Math.sin(ph - Math.PI / 2)} r={8} fill="#e6f0ff" />
            <path d={pts} fill="none" stroke="#ffb36b" strokeWidth={6} />
            <circle cx={cx + (w * ph) / (2 * Math.PI)} cy={cy - 50 * Math.cos(ph)} r={12} fill={GOLD} />
          </svg>
          <Slam t={t - 4} x={CX} y={v(L, -110, 60)} size={44} color={GOLD} sub="schematic">
            One lap ≈ one cycle?
          </Slam>
        </>
      );
    },
  },
  // 24. "Will it explode? One day, yes." The imagined flash again, labelled.
  {
    at: F.soWill,
    flash: true,
    render: (t, len, L) => {
      const k = F.yes - F.soWill;
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.04} />
          <Betelgeuse x={CX} y={CY} r={260} dark={0} dust={0} f={t * 2} aura={0.6} />
          <Boom x={CX} y={CY} t={t - k + 6} />
          <Slam t={t - k + 2} x={CX} y={CY} size={v(L, 130, 150)} color={GOLD}>
            One day
          </Slam>
          <Tag x={CX} y={v(L, -120, 30)} text="supernova · imagined" size={24} />
        </>
      );
    },
  },
  // 25. When? A counter rolling up to ~100,000 years, one study.
  {
    at: F.study,
    render: (t, len, L) => {
      const k = ease(ramp(t, F.thousand - F.study - 16, F.thousand - F.study + 8)); // a quick roll, so no passing number reads as a claim
      const n = Math.round(lerp(0, 100000, k) / 1000) * 1000;
      return (
        <>
          <Fill c="#08060e" />
          <Starfield drift={0.05} />
          <Slam t={20} x={CX} y={CY - 40} size={v(L, 130, 150)} color={GOLD} sub="one detailed study (Joyce et al. 2020)">
            {`~${n.toLocaleString("en-US")}`}
          </Slam>
          <Tag x={CX} y={CY + 120} text="years away" color={INK} size={40} o={ramp(t, 6, 12)} />
        </>
      );
    },
  },
  // 26. Earth, safe: too far away to harm us.
  {
    at: F.when,
    render: (t, len, L) => {
      const k = ease(ramp(t, 0, len));
      return (
        <>
          <Fill c="#03040a" />
          <Starfield drift={0.03} />
          <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
            <defs>
              <radialGradient id="earth" cx="40%" cy="38%" r="62%">
                <stop offset="0" stopColor="#9fd3ff" />
                <stop offset="0.5" stopColor="#2f73c9" />
                <stop offset="1" stopColor="#0b2346" />
              </radialGradient>
            </defs>
            <circle cx={CX + v(L, 0, 300)} cy={CY + v(L, 150, 40)} r={lerp(240, 200, k)} fill="url(#earth)" />
            <circle cx={CX - v(L, 250, 520) - 80 * k} cy={CY - v(L, 300, 120)} r={10} fill="#ffb36b" />
            <line x1={CX - v(L, 230, 500) - 80 * k} y1={CY - v(L, 290, 110)} x2={CX + v(L, -60, 140)} y2={CY + v(L, -60, 20)} stroke={DIM} strokeWidth={3} strokeDasharray="8 10" />
          </svg>
          <Tag x={CX - v(L, 250, 520) - 80 * k} y={CY - v(L, 270, 90)} text="Betelgeuse" color="#ffb36b" size={24} />
          <Slam t={t - 20} x={CX} y={v(L, 800, 830)} size={v(L, 62, 70)} color={GREEN}>
            Too far to harm us
          </Slam>
        </>
      );
    },
  },
  // 27. Back to the sky, a telescope on the hill; November 2027; then into the star, to loop.
  {
    at: F.scopes,
    render: (t, len, L) => {
      const dive = ease(ramp(t, len - 24, len));
      return (
        <>
          <div style={{ position: "absolute", inset: 0, scale: String(1 + 5 * dive * dive), transformOrigin: `${v(L, 760, 700)}px ${v(L, 120, 160)}px` }}>
            <Sky ox={v(L, 760, 700)} oy={v(L, 120, 160)} bright={1} scope={1} />
          </div>
          <Slam t={t - (F.november - F.scopes)} x={CX} y={v(L, 560, 560)} size={v(L, 68, 96)} color={GOLD} sub="Siwarha's next good view · through telescopes">
            November 2027
          </Slam>
          <Fill c="#ff9a4a" o={dive * dive} />
        </>
      );
    },
  },
];

const Scene: React.FC<{ L: Layout }> = ({ L }) => {
  const f = useCurrentFrame();
  const i = Math.max(0, SHOTS.findIndex((s, j) => f >= s.at && (j === SHOTS.length - 1 || f < SHOTS[j + 1].at)));
  const shot = SHOTS[i];
  const t = f - shot.at;
  const len = (SHOTS[i + 1]?.at ?? F.end) - shot.at;
  // Every cut lands on a punch-in, then the camera keeps creeping forward.
  const punch = t < 7 ? lerp(1.12, 1, ease(t / 7)) : 1;
  const creep = 1 + 0.05 * Math.min(1, t / len); // a slow push, capped so long shots never crop their labels
  const flash = shot.flash ? Math.max(0, 1 - t / 5) : 0;
  return (
    <>
      <div style={{ position: "absolute", left: -700, top: -800, width: 3320, height: 2800, background: "#04030a" }} />
      <div style={{ position: "absolute", left: 0, top: 0, width: 1920, height: 1080, scale: String(punch * creep), transformOrigin: `${CX}px ${CY}px` }}>{shot.render(t, len, L)}</div>
      {flash > 0 ? <Fill c="#fff" o={flash * 0.85} /> : null}
      <div style={{ position: "absolute", ...(L.vertical ? { left: 1395, top: -196 } : { left: 1900, top: 16 }), translate: "-100% 0", textAlign: "right", fontFamily: SERIF, fontStyle: "italic", fontSize: 22, color: DIM, opacity: 0.8, whiteSpace: "pre" }}>
        Illustration
      </div>
    </>
  );
};

export const betelgeuse: Short = {
  slug: "betelgeuse",
  title: "Is Betelgeuse about to explode?",
  edit,
  looks: [{ id: "Space", Set: () => null, cast: () => [] }],
  props: (L) => <Scene L={L} />,
  music: "space",
  sfx: [
    { at: F.thirds, name: "thud", volume: 0.3 },
    { at: F.explode, name: "rumble", volume: 0.35 },
    { at: F.wasnt, name: "flick", volume: 0.3 },
    { at: F.size, name: "whoosh", volume: 0.2 },
    { at: F.four, name: "thud", volume: 0.25 },
    { at: F.burst, name: "whoosh", volume: 0.22 },
    { at: F.dust, name: "thud", volume: 0.2 },
    { at: F.dimming, name: "flick", volume: 0.25 },
    { at: F.but, name: "thud", volume: 0.25 },
    { at: F.y2024, name: "whoosh", volume: 0.2 },
    { at: F.glimpse, name: "sparkle", volume: 0.25 },
    { at: F.named, name: "pop", volume: 0.3 },
    { at: F.wake, name: "whoosh", volume: 0.2 },
    { at: F.like, name: "flick", volume: 0.2 },
    { at: F.yes, name: "rumble", volume: 0.3 },
    { at: F.thousand, name: "tap", volume: 0.3 },
    { at: F.harm, name: "pop", volume: 0.25 },
    { at: F.november, name: "sparkle", volume: 0.3 },
  ],
};
