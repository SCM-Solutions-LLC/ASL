import React from "react";
import { AbsoluteFill, Easing, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/history-overlaps-1.alignment.json";
import type { Short } from "../types";

// History Overlaps, Part 1: five "these happened at the same time" facts in about 40 s (owner, 2026-12-30:
// a time-warp facts list for a younger, short-attention audience; get to the point fast; no video made
// only of pictures panning back and forth; labels off faces and eyes). Every fact is a "VS" card pair
// or a timeline that draws itself, with years that roll like a time machine, number badges, punch-ins
// and pops. Everything important sits above y 1450, clear of the owner's captions (2026-12-24).
// Pictures: real, credited on screen (GUARDRAILS A6); pictures not from the time they show say when
// they are from. No Star Wars imagery (copyright): 1977 is a drawn cinema ticket.
const edit = makeEdit({ alignment, outro: 100 });
const at = edit.at;

const F = {
  time: at("time"),
  last: at("last", 0),
  oxford: at("oxford"),
  y1096: at("1096"),
  aztec: at("aztec"),
  y1325: at("1325"),
  france: at("france's"),
  guillotine: at("guillotine"),
  y1977: at("1977"),
  star: at("star"),
  nintendo: at("nintendo"),
  y1889: at("1889"),
  ottoman: at("ottoman"),
  sultan: at("sultan"),
  thirty: at("thirtythree"),
  people: at("people"),
  writing: at("writing"),
  thousand: at("thousand"),
  mammoths: at("mammoths"),
  five: at("five", 1),
  trex: at("trex", 0),
  sixtyeight: at("sixtyeight"),
  steg: at("stegosaurus", 0),
  fifty: at("fifty"),
  so: at("so", 0),
  closer: at("closer"),
  you: at("you", 0),
  steg2: at("stegosaurus", 1),
  which: at("which"),
  follow: edit.words[edit.words.length - 1].end + 12,
};

const X = 6; // cross-fade, frames
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const ramp = (f: number, a: number, b: number) => interpolate(f, [a, b], [0, 1], clamp);
const ease = (t: number) => Easing.out(Easing.cubic)(Math.max(0, Math.min(1, t)));
const useK = (a: number, damping = 13) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f < a ? 0 : spring({ frame: f - a, fps, config: { damping, mass: 0.7 } });
};
// A quick zoom kick on a beat, settling back: 0 → 1 → 0.
const kick = (f: number, a: number, len = 14) => (f < a || f > a + len ? 0 : Math.sin(Math.PI * ((f - a) / len)));

const W = 1080;

// ------------------------------------------------------------------ pictures

const I = {
  merton: "img/aztec-oxford/merton-mob-quad.jpg",
  map1524: "img/aztec-oxford/nuremberg-1524.jpg",
  guillotine: "img/history-overlaps-1/guillotine.jpg",
  nintendo: "img/history-overlaps-1/nintendo.jpg",
  sultan: "img/history-overlaps-1/mehmed-vi.jpg",
  tablet: "img/history-overlaps-1/cuneiform.jpg",
  mammoth: "img/history-overlaps-1/mammoth.jpg",
  trex: "img/history-overlaps-1/trex.jpg",
  steg: "img/history-overlaps-1/stegosaurus.jpg",
};
const CREDIT: Record<keyof typeof I, string> = {
  merton: "Merton College, Oxford, photographed today · Hadrianus1959 (CC BY-SA 4.0)",
  map1524: "Tenochtitlan, Nuremberg map, 1524 · Newberry Library · public domain",
  guillotine: "Guillotine, Geneva · MHM55 (CC BY-SA 4.0)",
  nintendo: "Nintendo hanafuda cards in a museum case · fuzzcat (CC BY 2.0)",
  sultan: "Mehmed VI, 1918 · Bain News Service · public domain",
  tablet: "Cuneiform school tablet · The Met (CC0)",
  mammoth: "Woolly mammoth skeleton, Field Museum · Jonathan Chen (CC BY-SA 4.0)",
  trex: "T. rex skeleton cast, Kerala · Athulvis (CC BY-SA 4.0)",
  steg: "Stegosaurus skeleton, AMNH · Vicpeters (CC BY 4.0)",
};
// How each picture sits in its card: focus point (0..1) and zoom.
const FIT: Record<keyof typeof I, { x: number; y: number; z: number }> = {
  merton: { x: 0.5, y: 0.45, z: 1.1 },
  map1524: { x: 0.8, y: 0.48, z: 2.2 },
  guillotine: { x: 0.3, y: 0.2, z: 1.0 },
  nintendo: { x: 0.5, y: 0.55, z: 1.15 },
  sultan: { x: 0.5, y: 0.14, z: 1.0 },
  tablet: { x: 0.5, y: 0.5, z: 1.0 },
  mammoth: { x: 0.5, y: 0.45, z: 1.0 },
  trex: { x: 0.28, y: 0.45, z: 1.6 },
  steg: { x: 0.55, y: 0.55, z: 1.0 },
};

// ------------------------------------------------------------------ pieces

const Backdrop: React.FC = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{ background: `radial-gradient(ellipse 90% 70% at 50% ${38 + 4 * Math.sin(f / 50)}%, #1d2740, ${COLOR.night} 72%)` }}>
      <svg width={W} height={1920} style={{ position: "absolute", inset: 0, opacity: 0.12 }}>
        {Array.from({ length: 13 }, (_, i) => (
          <line key={i} x1={0} x2={W} y1={((i * 160 + f * 1.2) % 2080) - 80} y2={((i * 160 + f * 1.2) % 2080) - 80} stroke={COLOR.white} strokeWidth={2} />
        ))}
      </svg>
    </AbsoluteFill>
  );
};

// A scene that is on screen from a to b, with a short cross-fade.
const Scene: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a - X || f > b + X) return null;
  const o = Math.min(a <= 0 ? 1 : ramp(f, a - X, a + X), 1 - ramp(f, b, b + X));
  return <AbsoluteFill style={{ opacity: o }}>{children}</AbsoluteFill>;
};

// A photo card that slides in from one side, drifts slowly and punches in on `punch`.
const Card: React.FC<{
  img: keyof typeof I;
  a: number;
  b: number;
  top: number;
  h: number;
  from?: "left" | "right" | "up";
  punch?: number[];
  dim?: number;
  credit?: boolean;
  tone?: string;
  contain?: boolean;
}> = ({ img, a, b, top, h, from = "left", punch = [], dim = 0, credit = true, tone = "contrast(1.08) saturate(1.05)", contain = false }) => {
  const f = useCurrentFrame();
  const k = useK(a, 15);
  const fit = FIT[img];
  const drift = ramp(f, a, b + 20);
  const z = fit.z * (1 + 0.06 * drift + 0.05 * punch.reduce((s, p) => s + kick(f, p, 12), 0));
  const off = (1 - Math.min(1, k)) * (from === "left" ? -1 : 1) * (W + 40);
  const offY = from === "up" ? (1 - Math.min(1, k)) * 300 : 0;
  const left = 40;
  const w = W - 80;
  return (
    <>
      <div
        style={{
          position: "absolute",
          left,
          top,
          width: w,
          height: h,
          borderRadius: 28,
          overflow: "hidden",
          translate: from === "up" ? `0 ${offY}px` : `${off}px 0`,
          opacity: from === "up" ? Math.min(1, k * 1.4) : 1,
          boxShadow: "0 24px 60px rgba(0,0,0,0.55)",
          border: `5px solid ${COLOR.white}`,
          background: "#000",
        }}
      >
        {contain ? <Img src={staticFile(I[img])} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", scale: "1.2", filter: `${tone} blur(26px) brightness(0.45)` }} /> : null}
        <Img
          src={staticFile(I[img])}
          style={{
            position: "absolute",
            width: "100%",
            height: "100%",
            objectFit: contain ? "contain" : "cover",
            objectPosition: `${fit.x * 100}% ${fit.y * 100}%`,
            scale: `${z}`,
            transformOrigin: `${fit.x * 100}% ${fit.y * 100}%`,
            filter: `${tone} brightness(${1 - dim})`,
          }}
        />
      </div>
      {credit && CREDIT[img] ? (
        <div
          style={{
            position: "absolute",
            left: left + 18,
            top: top + h - 46,
            right: left + 18,
            translate: from === "up" ? `0 ${offY}px` : `${off}px 0`,
            fontFamily: CAPTION,
            fontWeight: 600,
            fontSize: 22,
            color: COLOR.white,
            textShadow: "0 1px 4px rgba(0,0,0,0.9), 0 0 2px rgba(0,0,0,0.9)",
            opacity: 0.9,
          }}
        >
          {CREDIT[img]}
        </div>
      ) : null}
    </>
  );
};

// A pill that pops in. Sits on card edges, never over a face.
const Tag: React.FC<{ from: number; to?: number; x?: number; y: number; text: string; size?: number; tone?: "yellow" | "white" | "red" | "ink" }> = ({ from, to = Infinity, x = W / 2, y, text, size = 46, tone = "yellow" }) => {
  const f = useCurrentFrame();
  const k = useK(from, 11);
  if (f < from || f > to + X) return null;
  const o = Number.isFinite(to) ? 1 - ramp(f, to, to + X) : 1;
  const bg = { yellow: COLOR.highlight, white: COLOR.white, red: COLOR.red, ink: COLOR.ink }[tone];
  const fg = tone === "red" || tone === "ink" ? COLOR.white : COLOR.ink;
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        background: bg,
        color: fg,
        padding: "10px 26px",
        borderRadius: 14,
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: size,
        lineHeight: 1.05,
        textAlign: "center",
        whiteSpace: "nowrap",
        scale: `${0.6 + 0.4 * Math.min(1.08, k)}`,
        rotate: `${(1 - Math.min(1, k)) * -6}deg`,
        opacity: Math.min(1, k * 1.6) * o,
        boxShadow: "0 12px 34px rgba(0,0,0,0.5)",
      }}
    >
      {text}
    </div>
  );
};

// A year that rolls from `start` to `year` like a time machine dial, then slams.
const Year: React.FC<{ from: number; to?: number; start: number; year: number; y: number; x?: number; size?: number; prefix?: string; suffix?: string; tone?: "yellow" | "white" | "red"; roll?: number }> = ({
  from,
  to = Infinity,
  start,
  year,
  y,
  x = W / 2,
  size = 150,
  prefix = "",
  suffix = "",
  tone = "yellow",
  roll = 16,
}) => {
  const f = useCurrentFrame();
  if (f < from || f > to + X) return null;
  const t = ease(ramp(f, from, from + roll));
  const v = Math.round(start + (year - start) * t);
  const slam = f < from + roll ? 1.08 : 1 + 0.12 * kick(f, from + roll, 10);
  const o = Math.min(ramp(f, from, from + 4), Number.isFinite(to) ? 1 - ramp(f, to, to + X) : 1);
  const color = { yellow: COLOR.highlight, white: COLOR.white, red: COLOR.red }[tone];
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: size,
        letterSpacing: "-0.04em",
        color,
        scale: `${slam}`,
        opacity: o,
        WebkitTextStroke: `${size / 22}px ${COLOR.ink}`,
        paintOrder: "stroke fill",
        textShadow: "0 14px 40px rgba(0,0,0,0.6)",
        whiteSpace: "nowrap",
        filter: f < from + roll ? `blur(${(1 - t) * 3}px)` : "none",
      }}
    >
      {prefix}
      {v}
      {suffix}
    </div>
  );
};

// Fact number, top left: "2/5".
const Badge: React.FC<{ n: number; a: number; b: number }> = ({ n, a, b }) => {
  const f = useCurrentFrame();
  const k = useK(a, 10);
  if (f < a || f > b + X) return null;
  const o = 1 - ramp(f, b, b + X);
  return (
    <div style={{ position: "absolute", left: 60, top: 150, display: "flex", alignItems: "baseline", gap: 6, opacity: o, scale: `${Math.min(1.15, k)}`, transformOrigin: "0 50%" }}>
      <div style={{ width: 120, height: 120, borderRadius: "50%", background: COLOR.highlight, color: COLOR.ink, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: 84, boxShadow: "0 10px 30px rgba(0,0,0,0.5)" }}>{n}</div>
      <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 44, color: COLOR.white, textShadow: "0 2px 8px rgba(0,0,0,0.7)" }}>/5</div>
    </div>
  );
};

// A horizontal timeline that draws itself: ticks, and spans that fill.
type Span = { from: number; a: number; b: number; color: string; label?: string; labelY?: number };
const Timeline: React.FC<{
  y: number;
  t0: number; // value at the left end
  t1: number; // value at the right end
  ticks: { v: number; text: string }[];
  spans: Span[];
  a: number;
  fmt?: (v: number) => string;
}> = ({ y, t0, t1, ticks, spans, a }) => {
  const f = useCurrentFrame();
  const L = 90;
  const R = W - 90;
  const xOf = (v: number) => L + ((v - t0) / (t1 - t0)) * (R - L);
  const draw = ease(ramp(f, a, a + 14));
  return (
    <svg width={W} height={1920} style={{ position: "absolute", inset: 0, overflow: "visible" }}>
      <line x1={L} x2={L + (R - L) * draw} y1={y} y2={y} stroke={COLOR.white} strokeWidth={8} strokeLinecap="round" />
      {ticks.map((t, i) => {
        const o = ramp(f, a + 6 + i * 3, a + 12 + i * 3);
        return (
          <g key={t.text} opacity={o}>
            <line x1={xOf(t.v)} x2={xOf(t.v)} y1={y - 18} y2={y + 18} stroke={COLOR.white} strokeWidth={6} />
            <text x={xOf(t.v)} y={y + 64} fontSize={36} fontFamily={CAPTION} fontWeight={800} fill={COLOR.white} textAnchor="middle" stroke={COLOR.ink} strokeWidth={6} paintOrder="stroke">
              {t.text}
            </text>
          </g>
        );
      })}
      {spans.map((s, i) => {
        const p = ease(ramp(f, s.from, s.from + 18));
        if (p <= 0) return null;
        const x0 = xOf(s.a);
        const x1 = x0 + (xOf(s.b) - x0) * p;
        const ly = s.labelY ?? y - 60;
        return (
          <g key={i}>
            <rect x={Math.min(x0, x1)} y={y - 16} width={Math.abs(x1 - x0)} height={32} rx={16} fill={s.color} stroke={COLOR.ink} strokeWidth={4} />
            {s.label ? (
              <text x={(x0 + xOf(s.b)) / 2} y={ly} fontSize={38} fontFamily={CAPTION} fontWeight={900} fill={s.color} textAnchor="middle" stroke={COLOR.ink} strokeWidth={9} paintOrder="stroke" opacity={ramp(f, s.from + 10, s.from + 18)}>
                {s.label}
              </text>
            ) : null}
          </g>
        );
      })}
    </svg>
  );
};

// 1977, drawn: a cinema ticket stub over a starfield (no film imagery).
const Ticket: React.FC<{ a: number; top: number }> = ({ a, top }) => {
  const f = useCurrentFrame();
  const k = useK(a, 12);
  const stars = Array.from({ length: 70 }, (_, i) => ({ x: (i * 397) % 1000, y: (i * 233) % 380, r: 1 + (i % 3), tw: 0.5 + 0.5 * Math.sin(f / 6 + i) }));
  return (
    <div style={{ position: "absolute", left: 40, top, width: W - 80, height: 380, borderRadius: 28, overflow: "hidden", background: "#05060c", border: `5px solid ${COLOR.white}`, translate: `${(1 - Math.min(1, k)) * (W + 40)}px 0`, boxShadow: "0 24px 60px rgba(0,0,0,0.55)" }}>
      <svg width={1000} height={380} style={{ position: "absolute", inset: 0 }}>
        {stars.map((s, i) => (
          <circle key={i} cx={(s.x + f * (0.6 + (i % 4) * 0.4)) % 1000} cy={s.y} r={s.r} fill={COLOR.white} opacity={0.3 + 0.7 * s.tw} />
        ))}
      </svg>
      <div style={{ position: "absolute", left: "50%", top: "50%", translate: "-50% -50%", rotate: `${-4 + 4 * (1 - Math.min(1, k))}deg`, width: 600, height: 270, background: "#f3e3b8", borderRadius: 18, display: "flex", flexDirection: "column", alignItems: "center", justifyContent: "center", boxShadow: "0 18px 50px rgba(0,0,0,0.6)", border: "4px dashed #8a6a2a" }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 40, color: "#8a1d12", letterSpacing: "0.12em" }}>ADMIT ONE</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 92, color: COLOR.ink, lineHeight: 1 }}>STAR WARS</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 800, fontSize: 40, color: COLOR.ink }}>IN CINEMAS · MAY 1977</div>
      </div>
    </div>
  );
};

// A round picture on a timeline point.
const Disc: React.FC<{ img: keyof typeof I; a: number; x: number; y: number; r?: number; ring?: string }> = ({ img, a, x, y, r = 150, ring = COLOR.white }) => {
  const k = useK(a, 11);
  const fit = FIT[img];
  return (
    <div style={{ position: "absolute", left: x - r, top: y - r, width: 2 * r, height: 2 * r, borderRadius: "50%", overflow: "hidden", border: `7px solid ${ring}`, scale: `${Math.min(1.1, k)}`, boxShadow: "0 16px 40px rgba(0,0,0,0.55)", background: "#000" }}>
      <Img src={staticFile(I[img])} style={{ width: "100%", height: "100%", objectFit: "cover", objectPosition: `${fit.x * 100}% ${fit.y * 100}%`, scale: `${fit.z}`, transformOrigin: `${fit.x * 100}% ${fit.y * 100}%` }} />
    </div>
  );
};

// Small credit line for scenes made of round pictures, kept just above the caption band.
const Credits: React.FC<{ a: number; b: number; text: string }> = ({ a, b, text }) => {
  const f = useCurrentFrame();
  const o = Math.min(ramp(f, a, a + X), 1 - ramp(f, b, b + X));
  return (
    <div style={{ position: "absolute", left: 60, right: 60, top: 1410, textAlign: "center", fontFamily: CAPTION, fontWeight: 600, fontSize: 22, color: COLOR.white, opacity: 0.85 * o, textShadow: "0 1px 4px rgba(0,0,0,0.9)" }}>
      {text}
    </div>
  );
};

const You: React.FC<{ a: number; x: number; y: number }> = ({ a, x, y }) => {
  const k = useK(a, 10);
  return (
    <div style={{ position: "absolute", left: x - 110, top: y - 110, width: 220, height: 220, borderRadius: "50%", background: COLOR.highlight, border: `7px solid ${COLOR.white}`, display: "flex", alignItems: "center", justifyContent: "center", scale: `${Math.min(1.12, k)}`, boxShadow: "0 16px 40px rgba(0,0,0,0.55)", fontFamily: CAPTION, fontWeight: 900, fontSize: 64, color: COLOR.ink }}>
      YOU
    </div>
  );
};

// ------------------------------------------------------------------ the cut

const HOOK = ["merton", "guillotine", "nintendo", "mammoth"] as const;

const Ui: React.FC = () => {
  const f = useCurrentFrame();
  // Fact 5 timeline, millions of years ago (left = older).
  const T0 = -160;
  const T1 = 0;
  const L = 90;
  const R = W - 90;
  const xOf = (v: number) => L + ((v - T0) / (T1 - T0)) * (R - L);
  const TY = 1220;
  const shake = 6 * (kick(f, F.y1977 + 16, 8) + kick(f, F.closer, 8));
  return (
    <AbsoluteFill style={{ translate: `${shake * Math.sin(f * 2.3)}px ${shake * Math.cos(f * 1.7)}px` }}>
      <Backdrop />

      {/* Hook: four quick flashes, then a dark mystery card for "the last one" */}
      <Scene a={0} b={F.last}>
        {HOOK.map((img, i) => {
          const s = (F.last / HOOK.length) * i;
          const e = (F.last / HOOK.length) * (i + 1);
          return (
            <Scene key={img} a={s} b={e}>
              <Card img={img} a={s} b={e} top={300} h={1080} from={i % 2 ? "right" : "left"} credit />
            </Scene>
          );
        })}
        <Tag from={4} to={F.last} y={230} text="5 HISTORY FACTS" size={64} />
      </Scene>
      <Scene a={F.last} b={F.oxford}>
        <Card img="trex" a={F.last} b={F.oxford} top={300} h={1080} from="up" dim={0.72} tone="grayscale(1) contrast(1.3)" credit={false} />
        <Tag from={F.last + 6} to={F.oxford} y={840} text="?" size={260} tone="ink" />
        <Tag from={F.last + 2} to={F.oxford} y={230} text="THE LAST ONE IS WILD" size={56} tone="red" />
      </Scene>

      {/* 1. Oxford vs the Aztec capital */}
      <Badge n={1} a={F.oxford} b={F.france} />
      <Scene a={F.oxford} b={F.france}>
        <Card img="merton" a={F.oxford} b={F.france} top={300} h={540} from="left" punch={[F.y1096]} />
        <Card img="map1524" a={F.aztec} b={F.france} top={900} h={540} from="right" punch={[F.y1325]} tone="sepia(0.15) contrast(1.12)" />
        <Tag from={F.oxford + 4} to={F.france} y={330} x={300} text="TEACHING AT OXFORD BY" size={40} tone="white" />
        <Year from={F.y1096 - 6} to={F.france} start={1500} year={1096} y={700} x={760} size={130} />
        <Tag from={F.aztec + 4} to={F.france} y={930} x={360} text="AZTEC CAPITAL" size={48} tone="white" />
        <Year from={F.y1325 - 6} to={F.france} start={900} year={1325} prefix="c. " y={1300} x={720} size={120} tone="red" />
      </Scene>

      {/* 2. The last guillotine execution and a 1977 film */}
      <Badge n={2} a={F.france} b={F.nintendo} />
      <Scene a={F.france} b={F.nintendo}>
        <Card img="guillotine" a={F.france} b={F.nintendo} top={300} h={1120} from="left" punch={[F.y1977]} />
        <Tag from={F.guillotine} to={F.nintendo} y={330} x={W / 2} text="FRANCE'S LAST GUILLOTINE EXECUTION" size={36} tone="white" />
        <Year from={F.y1977 - 4} to={F.nintendo} start={1792} year={1977} y={900} x={300} size={160} roll={22} />
        <Ticket a={F.star - 6} top={1050} />
      </Scene>

      {/* 3. Nintendo vs the Ottoman sultanate */}
      <Badge n={3} a={F.nintendo} b={F.people} />
      <Scene a={F.nintendo} b={F.people}>
        <Card img="nintendo" a={F.nintendo} b={F.people} top={300} h={470} from="left" punch={[F.y1889]} />
        <Card img="sultan" a={F.ottoman - 4} b={F.people} top={820} h={420} from="right" />
        <Tag from={F.nintendo + 4} to={F.people} y={330} x={330} text="NINTENDO" size={48} tone="red" />
        <Year from={F.y1889 - 6} to={F.people} start={1700} year={1889} y={700} x={790} size={110} />
        <Tag from={F.ottoman} to={F.people} y={1212} x={W / 2} text="THE LAST OTTOMAN SULTAN" size={40} tone="white" />
        <Timeline
          y={1330}
          t0={1880}
          t1={1930}
          a={F.sultan}
          ticks={[
            { v: 1889, text: "1889" },
            { v: 1922, text: "1922" },
          ]}
          spans={[{ from: F.thirty - 6, a: 1889, b: 1922, color: COLOR.highlight, label: "33 YEARS", labelY: 1290 }]}
        />
      </Scene>

      {/* 4. Writing and woolly mammoths */}
      <Badge n={4} a={F.people} b={F.five} />
      <Scene a={F.people} b={F.five}>
        <Card img="tablet" a={F.people - 2} b={F.five} top={300} h={420} from="left" />
        <Card img="mammoth" a={F.mammoths - 14} b={F.five} top={760} h={420} from="right" />
        <Tag from={F.people + 6} to={F.five} y={330} x={W / 2} text="WRITING BEGINS c. 3200 BC" size={42} tone="white" />
        <Tag from={F.people + 14} to={F.five} y={640} x={W - 250} text="THIS TABLET: c. 2000–1500 BC" size={26} tone="ink" />
        <Tag from={F.mammoths - 8} to={F.five} y={790} x={W / 2} text="LAST MAMMOTHS c. 2000 BC" size={42} tone="white" />
        <Timeline
          y={1320}
          t0={-3500}
          t1={-1500}
          a={F.people + 4}
          ticks={[
            { v: -3200, text: "3200 BC" },
            { v: -2000, text: "2000 BC" },
          ]}
          spans={[
            { from: F.writing, a: -3200, b: -1500, color: COLOR.white },
            { from: F.thousand - 4, a: -3200, b: -2000, color: COLOR.highlight, label: "1,000+ YEARS OVERLAP", labelY: 1258 },
          ]}
        />
      </Scene>

      {/* 5. T. rex is closer to you than to Stegosaurus */}
      <Badge n={5} a={F.five} b={F.which} />
      <Scene a={F.five} b={F.which}>
        <Tag from={F.five} to={F.trex} y={700} text="THE WILD ONE" size={90} tone="red" />
        <Timeline
          y={TY}
          t0={T0}
          t1={T1}
          a={F.trex - 6}
          ticks={[
            { v: -150, text: "150M" },
            { v: -67, text: "66–68M" },
            { v: 0, text: "NOW" },
          ]}
          spans={[
            { from: F.so, a: -150, b: -67, color: COLOR.red, label: "~80 MILLION YRS", labelY: TY + 140 },
            { from: F.closer, a: -67, b: 0, color: COLOR.highlight, label: "66–68 MILLION YRS", labelY: TY + 140 },
          ]}
        />
        <Disc img="trex" a={F.trex} x={xOf(-67)} y={TY - 260} r={170} ring={COLOR.highlight} />
        <Tag from={F.trex + 6} to={F.which} y={TY - 470} x={xOf(-67)} text="T. REX" size={52} />
        <Disc img="steg" a={F.steg} x={xOf(-150) + 80} y={TY - 470} r={140} ring={COLOR.red} />
        <Tag from={F.steg + 6} to={F.which} y={TY - 650} x={xOf(-150) + 110} text="STEGOSAURUS" size={44} tone="red" />
        <You a={F.you - 4} x={xOf(0) - 40} y={TY - 470} />
        <Tag from={F.trex} to={F.which} y={300} x={W / 2} text="MILLIONS OF YEARS AGO" size={36} tone="white" />
        <Credits a={F.trex} b={F.which} text={`${CREDIT.trex} · ${CREDIT.steg}`} />
        <Tag from={F.closer} to={F.which} y={470} x={W / 2} text="T. REX IS CLOSER TO YOU" size={62} />
      </Scene>

      {/* Question: all five, pick one */}
      <Scene a={F.which} b={F.follow}>
        {(["merton", "guillotine", "nintendo", "mammoth", "trex"] as const).map((img, i) => {
          const col = i % 2;
          const row = Math.floor(i / 2);
          const cx = i === 4 ? W / 2 : 290 + col * 500;
          const cy = 430 + row * 380;
          return (
            <React.Fragment key={img}>
              <Disc img={img} a={F.which + i * 4} x={cx} y={cy} r={160} ring={COLOR.highlight} />
              <Tag from={F.which + i * 4 + 4} y={cy + 150} x={cx + 120} text={`${i + 1}`} size={60} />
            </React.Fragment>
          );
        })}
        <Tag from={F.which + 24} y={1340} text="COMMENT 1–5" size={64} tone="red" />
        <Credits a={F.which} b={F.follow} text="Photos: Hadrianus1959, Kleon3, fuzzcat, Jonathan Chen, Athulvis (CC BY / BY-SA)" />
      </Scene>
      <FollowCard from={F.follow} />
    </AbsoluteFill>
  );
};

export const historyOverlaps1: Short = {
  slug: "history-overlaps-1",
  title: "History Overlaps, Part 1",
  edit,
  looks: [{ id: "Story", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.25 },
    ...HOOK.map((_, i) => ({ at: Math.round((F.last / HOOK.length) * i) + 1, name: "flick", volume: 0.25 })),
    { at: F.last, name: "rumble", volume: 0.3 },
    { at: F.oxford, name: "whoosh", volume: 0.25 },
    { at: F.y1096 + 10, name: "pop", volume: 0.25 },
    { at: F.aztec, name: "whoosh", volume: 0.2 },
    { at: F.y1325 + 10, name: "pop", volume: 0.25 },
    { at: F.france, name: "whoosh", volume: 0.25 },
    { at: F.y1977 + 16, name: "thud", volume: 0.4 },
    { at: F.star - 6, name: "whoosh", volume: 0.2 },
    { at: F.nintendo, name: "whoosh", volume: 0.25 },
    { at: F.y1889 + 10, name: "pop", volume: 0.25 },
    { at: F.ottoman - 4, name: "whoosh", volume: 0.2 },
    { at: F.thirty - 6, name: "tap", volume: 0.3 },
    { at: F.people, name: "whoosh", volume: 0.25 },
    { at: F.mammoths - 14, name: "whoosh", volume: 0.2 },
    { at: F.thousand, name: "pop", volume: 0.25 },
    { at: F.five, name: "rumble", volume: 0.35 },
    { at: F.trex, name: "pop", volume: 0.25 },
    { at: F.steg, name: "pop", volume: 0.25 },
    { at: F.so, name: "whoosh", volume: 0.2 },
    { at: F.closer, name: "thud", volume: 0.4 },
    { at: F.which, name: "sparkle", volume: 0.25 },
  ],
};
