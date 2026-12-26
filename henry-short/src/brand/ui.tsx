import React from "react";
import { Easing, interpolate, useCurrentFrame, useVideoConfig } from "remotion";
import type { CutWord } from "../edit";
import { CAPTION, MARKER } from "../fonts";
import { useLayout } from "../layout";
import { COLOR, MOTION, brand } from "./tokens";

// The Huhnestly frame furniture. Each piece is drawn over the whole frame in output px, so it goes in
// a short's `ui`. Positions given as props are output px too; sizes come from tokens.ts.

const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const out = Easing.out(Easing.cubic);

// Opacity for something shown from `from` until `to`, crossing over in `swap` frames at each end.
// `from <= 0` means it is there on frame 0 with no entrance at all.
const useWindow = (from: number, to: number, swap: number) => {
  const frame = useCurrentFrame();
  const inn = from <= 0 ? 1 : interpolate(frame, [from, from + swap], [0, 1], { ...clamp, easing: out });
  const outO = Number.isFinite(to) ? interpolate(frame, [to, to + swap], [1, 0], clamp) : 1;
  return Math.min(inn, outO);
};

/** White box, top left. Line 1 in ink, line 2 in red. On screen at frame 0 for the hook. */
export const HeadlineBox: React.FC<{ line1: string; line2?: string; from?: number; to?: number }> = ({
  line1,
  line2,
  from = 0,
  to = Infinity,
}) => {
  const L = useLayout();
  const h = brand(L).headline;
  const o = useWindow(from, to, MOTION.headlineSwap);
  const frame = useCurrentFrame();
  const dx = from <= 0 ? 0 : interpolate(frame, [from, from + MOTION.headlineSwap], [-24, 0], { ...clamp, easing: out });
  return (
    <div
      style={{
        position: "absolute",
        left: h.x,
        top: h.y,
        maxWidth: h.maxWidth,
        background: COLOR.white,
        padding: `${h.padY}px ${h.padX}px`,
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: h.fontSize,
        lineHeight: 1.08,
        letterSpacing: "-0.02em",
        color: COLOR.ink,
        opacity: o,
        translate: `${dx}px 0px`,
      }}
    >
      <div>{line1}</div>
      {line2 ? <div style={{ color: COLOR.red }}>{line2}</div> : null}
    </div>
  );
};

/**
 * A thin white line from a yellow dot on the subject (x1,y1) to a label at (x2,y2). The dot pops,
 * the line draws, then the label fades in. The label sits on the far side of (x2,y2) from the dot.
 */
export const Leader: React.FC<{
  from: number;
  to?: number;
  x1: number;
  y1: number;
  x2: number;
  y2: number;
  label: string;
  sub?: string;
}> = ({ from, to = Infinity, x1, y1, x2, y2, label, sub }) => {
  const frame = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const s = brand(useLayout()).label;
  const dot = interpolate(frame, [from, from + MOTION.dotPop], [0, 1], { ...clamp, easing: Easing.out(Easing.back(2)) });
  const t0 = from + MOTION.dotPop;
  const draw = interpolate(frame, [t0, t0 + MOTION.leaderDraw], [0, 1], { ...clamp, easing: out });
  const t1 = t0 + MOTION.leaderDraw - 2;
  const lab = interpolate(frame, [t1, t1 + MOTION.labelFade], [0, 1], clamp);
  const gone = Number.isFinite(to) ? interpolate(frame, [to, to + MOTION.labelFade], [1, 0], clamp) : 1;
  const right = x2 >= x1;
  const shadow = `0 2px 10px ${COLOR.labelShadow}, 0 0 2px ${COLOR.labelShadow}`;
  return (
    <div style={{ position: "absolute", inset: 0, opacity: gone }}>
      <svg width={width} height={height} style={{ position: "absolute", inset: 0 }}>
        <line
          x1={x1}
          y1={y1}
          x2={x1 + (x2 - x1) * draw}
          y2={y1 + (y2 - y1) * draw}
          stroke={COLOR.white}
          strokeWidth={s.line}
          strokeLinecap="round"
          style={{ filter: `drop-shadow(0 1px 4px ${COLOR.labelShadow})` }}
        />
        <circle cx={x1} cy={y1} r={s.dot * dot} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={s.line * 0.6} />
      </svg>
      <div
        style={{
          position: "absolute",
          top: y2 - s.fontSize * 1.1,
          ...(right ? { left: x2 + s.fontSize * 0.3 } : { right: width - x2 + s.fontSize * 0.3 }),
          textAlign: right ? "left" : "right",
          opacity: lab,
          color: COLOR.white,
          fontFamily: CAPTION,
          fontWeight: 900,
          textShadow: shadow,
          lineHeight: 1.1,
        }}
      >
        <div style={{ fontSize: s.fontSize, textTransform: "uppercase" }}>{label}</div>
        {sub ? <div style={{ fontSize: s.subSize, fontWeight: 900, opacity: 0.92 }}>{sub}</div> : null}
      </div>
    </div>
  );
};

/** The one fact that matters, on a yellow block, centred on (x, y). Wipes in left to right. */
export const HighlightTag: React.FC<{ from: number; to?: number; x: number; y: number; text: string }> = ({
  from,
  to = Infinity,
  x,
  y,
  text,
}) => {
  const frame = useCurrentFrame();
  const t = brand(useLayout()).tag;
  const w = interpolate(frame, [from, from + MOTION.tagWipe], [0, 100], { ...clamp, easing: out });
  const o = Number.isFinite(to) ? interpolate(frame, [to, to + MOTION.tagWipe], [1, 0], clamp) : 1;
  return (
    <div style={{ position: "absolute", left: x, top: y, translate: "-50% -50%", opacity: o }}>
      <div
        style={{
          clipPath: `inset(0 ${100 - w}% 0 0)`,
          background: COLOR.highlight,
          color: COLOR.ink,
          padding: `${t.padY}px ${t.padX}px`,
          fontFamily: CAPTION,
          fontWeight: 900,
          fontSize: t.fontSize,
          letterSpacing: "-0.01em",
          whiteSpace: "nowrap",
        }}
      >
        {text}
      </div>
    </div>
  );
};

/** Credit for a photo, map or CC BY asset: bottom right, above the captions. Never left out where a licence needs it (D1). No "3D illustration" / "not to scale" labels (owner, 2026-12-07). */
export const SmallPrint: React.FC<{ text: string; from?: number; to?: number }> = ({ text, from = 0, to = Infinity }) => {
  const s = brand(useLayout()).smallPrint;
  const o = useWindow(from, to, MOTION.labelFade);
  return (
    <div
      style={{
        position: "absolute",
        right: s.right,
        bottom: s.bottom,
        fontFamily: MARKER,
        fontSize: s.fontSize,
        color: COLOR.white,
        textShadow: `0 1px 6px ${COLOR.labelShadow}`,
        opacity: o,
      }}
    >
      {text}
    </div>
  );
};

/**
 * Captions in the brand: white caps over the scrim, the key word on a yellow block. Only drawn when a
 * short turns burned-in captions on — they are off by default (GUARDRAILS E5).
 */
export const BrandCaptions: React.FC<{ words: CutWord[] }> = ({ words }) => {
  const frame = useCurrentFrame();
  const { width } = useVideoConfig();
  const c = brand(useLayout()).captions;
  const pages = [...new Set(words.map((w) => w.page))];
  const current = pages.filter((p) => words.find((w) => w.page === p)!.start - 3 <= frame).pop();
  if (current === undefined) return null;
  const page = words.filter((w) => w.page === current);
  return (
    <div
      style={{
        position: "absolute",
        left: (width - c.maxWidth) / 2,
        right: (width - c.maxWidth) / 2,
        [c.anchor]: c.y,
        display: "flex",
        flexWrap: "wrap",
        justifyContent: "center",
        gap: "8px 16px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: c.fontSize,
        lineHeight: 1.15,
        letterSpacing: "-0.01em",
        textTransform: "uppercase",
      }}
    >
      {page.map((w, i) => {
        const on = frame >= w.start;
        const lit = w.key && on;
        return (
          <span
            key={i}
            style={{
              color: lit ? COLOR.ink : COLOR.white,
              background: lit ? COLOR.highlight : "transparent",
              padding: lit ? `0 ${c.keyPad}px` : 0,
              opacity: on ? 1 : 0.4,
              textShadow: lit ? "none" : `0 2px 12px ${COLOR.labelShadow}`,
            }}
          >
            {w.text}
          </span>
        );
      })}
    </div>
  );
};

/**
 * End card asking viewers to follow (owner's request, 2026-12-07). Sits in the headline position with
 * the "huh?" badge, and lists the channel on each platform under it. Wording is platform-neutral
 * ("Follow") because one file goes to YouTube, TikTok, Instagram and Facebook; YouTube viewers read it
 * as subscribe. The platform marks are simplified drawings for identification only, not the official
 * logo files. It stays to the last frame.
 */
export const PLATFORMS: { name: "youtube" | "tiktok" | "instagram" | "facebook"; handle: string }[] = [
  { name: "youtube", handle: "@huhnestly" },
  { name: "tiktok", handle: "@huhnestly" },
  { name: "instagram", handle: "@huhnestly_" },
  { name: "facebook", handle: "Huhnestly" },
];

const PlatformMark: React.FC<{ name: (typeof PLATFORMS)[number]["name"]; size: number }> = ({ name, size }) => (
  <svg width={size} height={size} viewBox="0 0 48 48">
    {name === "youtube" ? (
      <>
        <rect x="2" y="9" width="44" height="30" rx="9" fill="#FF0000" />
        <path d="M20 17 L32 24 L20 31 Z" fill="#fff" />
      </>
    ) : name === "tiktok" ? (
      <>
        <rect x="2" y="2" width="44" height="44" rx="11" fill="#010101" />
        <path d="M27 11 h5 c0.6 3.6 3 6 6.5 6.4 v5 c-2.5 0 -4.6 -0.8 -6.5 -2.1 v9.2 a8.5 8.5 0 1 1 -8.5 -8.5 v5.1 a3.4 3.4 0 1 0 3.5 3.4 Z" fill="#25F4EE" transform="translate(-1.2 -0.8)" />
        <path d="M27 11 h5 c0.6 3.6 3 6 6.5 6.4 v5 c-2.5 0 -4.6 -0.8 -6.5 -2.1 v9.2 a8.5 8.5 0 1 1 -8.5 -8.5 v5.1 a3.4 3.4 0 1 0 3.5 3.4 Z" fill="#FE2C55" transform="translate(1.2 0.8)" />
        <path d="M27 11 h5 c0.6 3.6 3 6 6.5 6.4 v5 c-2.5 0 -4.6 -0.8 -6.5 -2.1 v9.2 a8.5 8.5 0 1 1 -8.5 -8.5 v5.1 a3.4 3.4 0 1 0 3.5 3.4 Z" fill="#fff" />
      </>
    ) : name === "instagram" ? (
      <>
        <defs>
          <linearGradient id="igGrad" x1="0" y1="1" x2="1" y2="0">
            <stop offset="0" stopColor="#FEDA75" />
            <stop offset="0.35" stopColor="#FA7E1E" />
            <stop offset="0.6" stopColor="#D62976" />
            <stop offset="1" stopColor="#4F5BD5" />
          </linearGradient>
        </defs>
        <rect x="2" y="2" width="44" height="44" rx="12" fill="url(#igGrad)" />
        <rect x="11" y="11" width="26" height="26" rx="8" fill="none" stroke="#fff" strokeWidth="3.4" />
        <circle cx="24" cy="24" r="6.2" fill="none" stroke="#fff" strokeWidth="3.4" />
        <circle cx="32.3" cy="15.7" r="2" fill="#fff" />
      </>
    ) : (
      <>
        <circle cx="24" cy="24" r="22" fill="#1877F2" />
        <path d="M26.5 46 V30 h5 l0.8 -6 h-5.8 v-3.6 c0 -1.7 0.6 -2.9 3 -2.9 h3 v-5.3 c-0.6 -0.1 -2.4 -0.2 -4.4 -0.2 c-4.4 0 -7.4 2.7 -7.4 7.6 V24 h-5 v6 h5 v16 Z" fill="#fff" />
      </>
    )}
  </svg>
);

export const FollowCard: React.FC<{ from: number; line1?: string; line2?: string; platforms?: typeof PLATFORMS }> = ({
  from,
  line1 = "Follow for more",
  line2 = "science and history",
  platforms = PLATFORMS,
}) => {
  const L = useLayout();
  const h = brand(L).headline;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = interpolate(frame, [from, from + 8], [0, 1], { ...clamp, easing: out });
  const pop = interpolate(frame, [from + 4, from + 4 + fps * 0.25, from + 4 + fps * 0.45], [0.6, 1.12, 1], clamp);
  if (frame < from) return null;
  const badge = h.fontSize * 1.9;
  const icon = h.fontSize * 0.95;
  return (
    <div style={{ position: "absolute", left: h.x, top: h.y, opacity: k, translate: `${(1 - k) * -24}px 0px` }}>
      <div style={{ display: "flex", alignItems: "center", gap: h.padX * 0.7 }}>
        <div
          style={{
            width: badge,
            height: badge,
            borderRadius: "50%",
            background: COLOR.highlight,
            color: COLOR.ink,
            display: "flex",
            alignItems: "center",
            justifyContent: "center",
            fontFamily: CAPTION,
            fontWeight: 900,
            fontSize: h.fontSize * 0.62,
            letterSpacing: "-0.03em",
            scale: `${pop}`,
            boxShadow: "0 10px 30px rgba(0,0,0,0.35)",
            flexShrink: 0,
          }}
        >
          huh?
        </div>
        <div
          style={{
            background: COLOR.white,
            padding: `${h.padY}px ${h.padX}px`,
            fontFamily: CAPTION,
            fontWeight: 900,
            fontSize: h.fontSize * 0.78,
            lineHeight: 1.08,
            letterSpacing: "-0.02em",
            color: COLOR.ink,
            maxWidth: h.maxWidth - badge,
          }}
        >
          <div>{line1}</div>
          <div style={{ color: COLOR.red }}>{line2}</div>
        </div>
      </div>
      <div
        style={{
          marginTop: h.padY * 1.4,
          display: "grid",
          gridTemplateColumns: "1fr 1fr",
          columnGap: h.padX,
          rowGap: h.padY,
          background: "rgba(18,18,18,0.72)",
          padding: `${h.padY}px ${h.padX}px`,
          width: "fit-content",
        }}
      >
        {platforms.map((p, i) => {
          const pk = interpolate(frame, [from + 8 + i * 4, from + 16 + i * 4], [0, 1], { ...clamp, easing: out });
          return (
            <div key={p.name} style={{ display: "flex", alignItems: "center", gap: h.padX * 0.45, opacity: pk, translate: `0px ${(1 - pk) * 14}px` }}>
              <PlatformMark name={p.name} size={icon} />
              <span style={{ fontFamily: CAPTION, fontWeight: 800, fontSize: h.fontSize * 0.5, color: COLOR.white }}>{p.handle}</span>
            </div>
          );
        })}
      </div>
    </div>
  );
};
