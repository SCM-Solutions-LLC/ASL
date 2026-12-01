import React from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { DISPLAY, MONO } from "../../fonts";

// The olo short's documentary look, in one place: an editorial serif for titles revealed by a mask
// wipe (no bounce, no blur-in), quiet mono labels, hairline panels instead of glass cards, a warm
// near-black ground, a film grade, grain and halation. Motion is slow and eased.
export const EASE_OUT = Easing.bezier(0.22, 1, 0.36, 1);
export const EASE_IN_OUT = Easing.bezier(0.65, 0, 0.35, 1);
export const ramp = (
  f: number,
  a: number,
  b: number,
  easing = (t: number) => t,
) =>
  interpolate(f, [a, b], [0, 1], {
    extrapolateLeft: "clamp",
    extrapolateRight: "clamp",
    easing,
  });
// A well-damped spring: settles without the cartoon overshoot.
export const pop = (f: number, at: number, damping = 13, stiffness = 150) =>
  f < at
    ? 0
    : spring({
        frame: f - at,
        fps: 30,
        config: {
          damping: Math.max(damping, 22),
          stiffness: Math.min(stiffness, 120),
          mass: 1,
        },
      });
export const span = (f: number, from: number, to: number, d = 10) =>
  ramp(f, from, from + d, EASE_OUT) * (1 - ramp(f, to - d, to));

export const INK = {
  ground: "#0b0a09",
  paper: "#efe9df",
  dim: "#a9a297",
  accent: "#e8b46a",
};

// Titles: each word rises out of a mask, one after another, in the editorial serif. Accent words
// set in italic. Sentence case is the caller's job.
export const Kinetic: React.FC<{
  text: string;
  at: number;
  out?: number;
  size: number;
  color?: string;
  accent?: { words: string[]; color: string };
  stagger?: number;
  weight?: number;
  font?: string;
  spacing?: number;
}> = ({
  text,
  at,
  out,
  size,
  color = INK.paper,
  accent,
  stagger = 2.5,
  font = DISPLAY,
  spacing = -0.5,
}) => {
  const f = useCurrentFrame();
  const leave = out === undefined ? 0 : ramp(f, out - 10, out, EASE_IN_OUT);
  if (f < at || leave >= 1) return null;
  let n = 0;
  return (
    <div
      style={{
        textAlign: "center",
        lineHeight: 1.02,
        fontFamily: font,
        fontWeight: 400,
        fontSize: size,
        letterSpacing: spacing,
        color,
        opacity: 1 - leave,
      }}
    >
      {text.split("\n").map((line, li) => (
        <div key={li}>
          {line.split(" ").map((w, wi) => {
            const t = ramp(
              f,
              at + n * stagger,
              at + n++ * stagger + 18,
              EASE_OUT,
            );
            const hot = accent?.words.includes(
              w.replace(/[^A-Za-z0-9·–'-]/g, ""),
            );
            return (
              <span
                key={wi}
                style={{
                  display: "inline-block",
                  overflow: "hidden",
                  verticalAlign: "top",
                  padding: `0 ${size * 0.11}px ${size * 0.08}px`,
                }}
              >
                <span
                  style={{
                    display: "inline-block",
                    translate: `0 ${(1 - t) * 110 - leave * 30}%`,
                    fontStyle: hot ? "italic" : undefined,
                    color: hot ? accent!.color : undefined,
                    textShadow: "0 4px 40px rgba(0,0,0,0.5)",
                  }}
                >
                  {w}
                </span>
              </span>
            );
          })}
        </div>
      ))}
    </div>
  );
};

// A quiet instrument label in mono, fading in with a short hairline rule before it.
export const Hud: React.FC<{
  text: string;
  at: number;
  out: number;
  size?: number;
  color?: string;
  style?: React.CSSProperties;
}> = ({ text, at, out, size = 22, color = INK.dim, style }) => {
  const f = useCurrentFrame();
  const t = span(f, at, out, 12);
  if (t <= 0) return null;
  return (
    <div
      style={{
        position: "absolute",
        display: "flex",
        alignItems: "center",
        gap: 14,
        fontFamily: MONO,
        fontSize: size,
        letterSpacing: 1.5,
        color,
        opacity: t,
        textTransform: "uppercase",
        whiteSpace: "pre",
        ...style,
      }}
    >
      <div style={{ width: 36 * t, height: 1, background: color }} />
      {text}
    </div>
  );
};

// Fine film grain.
export const Grain: React.FC<{ opacity?: number }> = ({ opacity = 0.1 }) => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  return (
    <svg
      width={width}
      height={height}
      style={{
        position: "absolute",
        inset: 0,
        opacity,
        mixBlendMode: "overlay",
        pointerEvents: "none",
      }}
    >
      <filter id="olo-grain">
        <feTurbulence
          type="fractalNoise"
          baseFrequency="1.1"
          numOctaves={2}
          seed={f % 97}
          stitchTiles="stitch"
        />
        <feColorMatrix type="saturate" values="0" />
      </filter>
      <rect width="100%" height="100%" filter="url(#olo-grain)" />
    </svg>
  );
};

export const Vignette: React.FC<{ strength?: number }> = ({
  strength = 0.7,
}) => (
  <AbsoluteFill
    style={{
      background: `radial-gradient(ellipse 75% 65% at 50% 46%, transparent 45%, rgba(0,0,0,${strength}) 100%)`,
      pointerEvents: "none",
    }}
  />
);

// The grade: warm highlights, cool shadows, and lifted blacks, laid over every scene.
export const Grade: React.FC = () => (
  <>
    <AbsoluteFill
      style={{
        background:
          "linear-gradient(160deg, rgba(255,190,120,0.07), rgba(0,0,0,0) 45%, rgba(70,95,140,0.10))",
        mixBlendMode: "soft-light",
        pointerEvents: "none",
      }}
    />
    <AbsoluteFill
      style={{
        background: "rgba(20,16,12,0.06)",
        mixBlendMode: "lighten",
        pointerEvents: "none",
      }}
    />
  </>
);

// A soft warm flare across a transition, screened.
export const Leak: React.FC<{
  at: number;
  dur?: number;
  hue?: "warm" | "cool";
}> = ({ at, dur = 34 }) => {
  const f = useCurrentFrame();
  const p = (f - at) / dur;
  if (p <= 0 || p >= 1) return null;
  const a = Math.sin(Math.PI * p);
  return (
    <AbsoluteFill
      style={{
        mixBlendMode: "screen",
        pointerEvents: "none",
        opacity: a * 0.55,
      }}
    >
      <AbsoluteFill
        style={{
          background: `radial-gradient(ellipse 60% 40% at ${-10 + 120 * p}% 40%, rgba(255,175,110,0.8) 0%, rgba(255,175,110,0) 60%)`,
        }}
      />
    </AbsoluteFill>
  );
};

// A documentary panel: a dark scrim with a single hairline rule on top and small corner ticks.
// Replaces the glass cards.
export const Glass: React.FC<{
  t: number;
  children: React.ReactNode;
  style?: React.CSSProperties;
}> = ({ t, children, style }) =>
  t <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        background:
          "linear-gradient(180deg, rgba(12,11,10,0.82), rgba(12,11,10,0.66))",
        borderTop: "1px solid rgba(239,233,223,0.45)",
        opacity: Math.min(1, t * 1.2),
        translate: `0 ${(1 - t) * 40}px`,
        ...style,
      }}
    >
      <div
        style={{
          position: "absolute",
          left: 0,
          bottom: 0,
          width: 18,
          height: 18,
          borderLeft: "1px solid rgba(239,233,223,0.4)",
          borderBottom: "1px solid rgba(239,233,223,0.4)",
        }}
      />
      <div
        style={{
          position: "absolute",
          right: 0,
          bottom: 0,
          width: 18,
          height: 18,
          borderRight: "1px solid rgba(239,233,223,0.4)",
          borderBottom: "1px solid rgba(239,233,223,0.4)",
        }}
      />
      {children}
    </div>
  );
