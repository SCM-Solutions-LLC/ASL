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

/** Credit, "not to scale" or "3D illustration": bottom right, above the captions. Never left out (A6, D1). */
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
 * End card asking viewers to follow (owner's request, 2026-12-07). On screen only, never voiced, so the
 * closing question stays the last thing said (G2). Sits in the headline position with the "huh?" badge.
 * Wording is platform-neutral ("Follow") because one file goes to YouTube, TikTok, Instagram and
 * Facebook; YouTube viewers read it as subscribe. Keep `to` at the end of the short: it is the last frame.
 */
export const FollowCard: React.FC<{ from: number; line1?: string; line2?: string }> = ({
  from,
  line1 = "Follow for more science and history",
  line2 = "that makes you go huh?",
}) => {
  const L = useLayout();
  const h = brand(L).headline;
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const k = interpolate(frame, [from, from + 8], [0, 1], { ...clamp, easing: out });
  const pop = interpolate(frame, [from + 4, from + 4 + fps * 0.25, from + 4 + fps * 0.45], [0.6, 1.12, 1], clamp);
  if (frame < from) return null;
  const badge = h.fontSize * 1.9;
  return (
    <div
      style={{
        position: "absolute",
        left: h.x,
        top: h.y,
        display: "flex",
        alignItems: "center",
        gap: h.padX * 0.7,
        opacity: k,
        translate: `${(1 - k) * -24}px 0px`,
      }}
    >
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
  );
};
