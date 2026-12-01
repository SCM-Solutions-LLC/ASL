import React from "react";
import {
  AbsoluteFill,
  Easing,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_IN_OUT, EASE_OUT, INK, Kinetic, pop, ramp } from "./fx";
import { CONE } from "./retina";

// The opening and the close: a colour wheel (SOURCES 12). Hue runs around it; saturation grows from
// white at the centre to the most saturated colours at the rim. olo is a hollow ring past the rim in
// the blue-green direction: more saturated than any colour there (Fong 2025: matching it took
// adding white, i.e. moving it inward). The wheel is a screen approximation and labelled so; olo is
// never filled with a colour.
const TEAL_ANG = 315; // where the teal hue sits: upper left, room for olo outside
const HUE0 = TEAL_ANG - 170; // conic offset so hue 170 (teal) lands at TEAL_ANG
const STOPS = Array.from(
  { length: 25 },
  (_, i) => `hsl(${i * 15} 70% 52%)`,
).join(", ");

const polar = (cx: number, cy: number, r: number, deg: number) => ({
  x: cx + r * Math.sin((deg * Math.PI) / 180),
  y: cy - r * Math.cos((deg * Math.PI) / 180),
});

export const ColourWheel: React.FC<{
  size: number; // full width of the drawing area
  reveal: number;
  ring: number;
  labels: number;
  ringNote?: number;
  laser?: number;
  teal?: number;
  /** Scales the olo label (the cover uses it larger); the ring is unaffected. */
  noteScale?: number;
}> = ({ size, reveal, ring, labels, ringNote = 0, laser = 0, teal = 0, noteScale = 1 }) => {
  const f = useCurrentFrame();
  const R = size * 0.33;
  const cx = size / 2 + size * 0.04;
  const cy = size / 2 + size * 0.05;
  const olo = polar(cx, cy, R + size * 0.12, TEAL_ANG);
  const tealDot = polar(cx, cy, R * 0.86, TEAL_ANG);
  const glow = 1 + 0.05 * Math.sin(f * 0.12);
  const sweep = 360 * reveal;
  const ticks = Array.from({ length: 72 }, (_, i) => i * 5);
  return (
    <div style={{ position: "relative", width: size, height: size }}>
      {/* The wheel: hue around, white at the centre, revealed by a sweep. */}
      <div
        style={{
          position: "absolute",
          left: cx - R,
          top: cy - R,
          width: 2 * R,
          height: 2 * R,
          borderRadius: "50%",
          background: `radial-gradient(circle closest-side, rgba(242,238,230,0.96) 0%, rgba(242,238,230,0.6) 32%, rgba(242,238,230,0) 78%), conic-gradient(from ${HUE0}deg, ${STOPS})`,
          maskImage: `conic-gradient(#000 ${sweep}deg, transparent ${sweep}deg)`,
          WebkitMaskImage: `conic-gradient(#000 ${sweep}deg, transparent ${sweep}deg)`,
          boxShadow: "0 0 120px rgba(0,0,0,0.6)",
          scale: `${0.96 + 0.04 * reveal}`,
        }}
      />
      <svg
        width={size}
        height={size}
        style={{ position: "absolute", inset: 0, overflow: "visible" }}
      >
        <defs>
          <filter id="wglow" x="-80%" y="-80%" width="260%" height="260%">
            <feGaussianBlur stdDeviation="9" />
          </filter>
        </defs>
        {/* Instrument ticks round the rim. */}
        <g opacity={0.55 * labels}>
          <circle
            cx={cx}
            cy={cy}
            r={R + 16}
            fill="none"
            stroke={INK.paper}
            strokeWidth={1.2}
          />
          {ticks.map((a) => {
            const long = a % 30 === 0;
            const p1 = polar(cx, cy, R + 16, a);
            const p2 = polar(cx, cy, R + (long ? 34 : 24), a);
            return (
              <line
                key={a}
                x1={p1.x}
                y1={p1.y}
                x2={p2.x}
                y2={p2.y}
                stroke={INK.paper}
                strokeWidth={long ? 1.6 : 1}
              />
            );
          })}
        </g>

        {/* Saturation axis toward olo: the stand-in teal at the rim, olo further out. */}
        {teal > 0 ? (
          <>
            <line
              x1={tealDot.x}
              y1={tealDot.y}
              x2={olo.x}
              y2={olo.y}
              stroke={INK.paper}
              strokeOpacity={0.7 * teal}
              strokeWidth={2}
              strokeDasharray="7 8"
            />
            <g
              transform={`translate(${tealDot.x} ${tealDot.y}) scale(${teal})`}
            >
              <circle r={22} fill="none" stroke={INK.ground} strokeWidth={6} />
              <circle
                r={17}
                fill="hsl(170 70% 52%)"
                stroke={INK.paper}
                strokeWidth={3}
              />
            </g>
          </>
        ) : null}

        {/* Laser: a thin green beam that reaches the ring. */}
        {laser > 0 && laser < 1 ? (
          <g opacity={Math.sin(Math.PI * laser)}>
            <line
              x1={-200}
              y1={olo.y}
              x2={olo.x - 44}
              y2={olo.y}
              stroke="#7dff9a"
              strokeWidth={12}
              opacity={0.55}
              filter="url(#wglow)"
            />
            <line
              x1={-200}
              y1={olo.y}
              x2={olo.x - 44}
              y2={olo.y}
              stroke="#eafff0"
              strokeWidth={2}
            />
          </g>
        ) : null}

        {/* olo: a hollow ring beyond the rim, never filled with a colour. */}
        {ring > 0 ? (
          <g
            transform={`translate(${olo.x} ${olo.y}) scale(${ring * glow})`}
            opacity={Math.min(1, ring * 1.4)}
          >
            <circle
              r={36}
              fill="none"
              stroke={CONE.M}
              strokeWidth={14}
              opacity={0.55 + 0.4 * laser}
              filter="url(#wglow)"
            />
            <circle
              r={36}
              fill="none"
              stroke="#e9fff3"
              strokeWidth={4}
              strokeDasharray="8 9"
            />
            <g transform={`scale(${noteScale})`}>
            <text
              x={-40}
              y={-124}
              fontFamily={DISPLAY}
              fontStyle="italic"
              fontSize={80}
              fill={INK.paper}
            >
              olo
            </text>
            <text
              x={-38}
              y={-86}
              fontFamily={MONO}
              fontSize={34}
              letterSpacing={1.5}
              fill={INK.paper}
              opacity={0.85}
            >
              BEYOND THE EDGE
            </text>
            <text
              x={-38}
              y={-48}
              fontFamily={MONO}
              fontSize={34}
              letterSpacing={1.5}
              fill={INK.accent}
              opacity={ringNote}
            >
              NO SCREEN CAN SHOW IT
            </text>
            </g>
          </g>
        ) : null}

        <text
          x={cx}
          y={cy + R + 88}
          textAnchor="middle"
          fontFamily={MONO}
          fontSize={38}
          letterSpacing={2}
          fill={INK.paper}
          opacity={labels}
        >
          COLOURS YOU NORMALLY SEE
        </text>
        <text
          x={cx}
          y={cy + R + 128}
          textAnchor="middle"
          fontFamily={MONO}
          fontSize={27}
          letterSpacing={1.5}
          fill={INK.paper}
          opacity={0.6 * labels}
        >
          SCHEMATIC · SCREEN APPROXIMATION · NONE IS OLO
        </text>
      </svg>
    </div>
  );
};

const Cite: React.FC<{ top: number; opacity: number }> = ({ top, opacity }) => (
  <div
    style={{
      position: "absolute",
      left: 0,
      right: 0,
      top,
      textAlign: "center",
      opacity,
    }}
  >
    <div
      style={{
        fontFamily: DISPLAY,
        fontStyle: "italic",
        fontSize: 76,
        color: INK.paper,
      }}
    >
      Made with a laser
    </div>
    <div
      style={{
        fontFamily: MONO,
        fontSize: 26,
        letterSpacing: 1.5,
        color: INK.paper,
        opacity: 0.8,
        marginTop: 16,
      }}
    >
      FONG ET AL. · SCIENCE ADVANCES · 2025
    </div>
  </div>
);

export const Swatch: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const size = width;

  // ---------------------------------------------------------------- opening
  if (f < F.laser + 32) {
    const out = ramp(f, F.laser + 8, F.laser + 30, Easing.in(Easing.quad));
    const push = 1 + 0.04 * ramp(f, 0, F.laser + 30);
    return (
      <AbsoluteFill style={{ opacity: 1 - out }}>
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: height * 0.07,
          }}
        >
          <Kinetic
            text={"There's a colour\nyour eyes can see"}
            at={F.colour - 14}
            out={F.study - 2}
            size={92}
            accent={{ words: ["colour"], color: INK.accent }}
          />
        </div>
        <div
          style={{
            position: "absolute",
            left: 0,
            top: height * 0.46 - size / 2,
            scale: `${push}`,
          }}
        >
          <ColourWheel
            size={size}
            reveal={ramp(f, 0, 30, EASE_OUT)}
            ring={pop(f, F.colour + 2, 14, 120)}
            labels={ramp(f, 12, 26)}
            ringNote={ramp(f, F.screen, F.screen + 10)}
            laser={ramp(f, F.laser - 14, F.laser + 14, EASE_IN_OUT)}
          />
        </div>
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: height * 0.77,
          }}
        >
          <Kinetic
            text={"You'll never see it\nin everyday life."}
            at={F.never - 6}
            out={F.study - 2}
            size={92}
            accent={{ words: ["never"], color: INK.accent }}
          />
        </div>
        <Cite top={height * 0.79} opacity={ramp(f, F.study, F.study + 12)} />
      </AbsoluteFill>
    );
  }

  // ---------------------------------------------------------------- close
  const closeIn = ramp(f, F.so - 10, F.so + 8, EASE_IN_OUT);
  if (closeIn <= 0) return null;
  // At the question the wheel steps back and up, so the question owns the frame.
  const back = ramp(f, F.what - 12, F.what + 8, EASE_IN_OUT);
  const notT =
    ramp(f, F.not - 2, F.not + 12) * (1 - ramp(f, F.what - 12, F.what));
  return (
    <AbsoluteFill style={{ opacity: closeIn }}>
      <AbsoluteFill style={{ background: INK.ground, opacity: 0.88 }} />
      <div
        style={{
          position: "absolute",
          left: 0,
          top: height * (0.34 - 0.1 * back) - size / 2,
          scale: `${1 - 0.35 * back}`,
          opacity: 1 - 0.2 * back,
        }}
      >
        <ColourWheel
          size={size}
          reveal={1}
          ring={1}
          labels={1 - back}
          teal={pop(f, F.so + 14, 14, 140)}
        />
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: height * 0.66,
          textAlign: "center",
          opacity: notT,
        }}
      >
        <div
          style={{
            fontFamily: MONO,
            fontSize: 28,
            letterSpacing: 1.5,
            color: INK.paper,
            opacity: 0.85,
          }}
        >
          THE TEAL ON YOUR SCREEN
        </div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 112,
            color: INK.paper,
            lineHeight: 1.05,
            marginTop: 14,
          }}
        >
          Not{" "}
          <span style={{ fontStyle: "italic", color: INK.accent }}>olo.</span>
        </div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontStyle: "italic",
            fontSize: 72,
            color: INK.paper,
            marginTop: 10,
            opacity: ramp(f, F.standIn - 4, F.standIn + 10),
          }}
        >
          Only a stand-in.
        </div>
      </div>
      <div
        style={{ position: "absolute", left: 0, right: 0, top: height * 0.5 }}
      >
        <Kinetic
          text={"What other colours\nare we missing?"}
          at={F.what}
          size={112}
          accent={{ words: ["colours"], color: INK.accent }}
        />
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: height * 0.72,
          display: "flex",
          justifyContent: "center",
          alignItems: "center",
          gap: 18,
          opacity: ramp(f, F.tell, F.tell + 12),
        }}
      >
        <div
          style={{
            width: 48 * ramp(f, F.tell, F.tell + 16, EASE_OUT),
            height: 1.5,
            background: INK.paper,
          }}
        />
        <div
          style={{
            fontFamily: MONO,
            fontSize: 32,
            letterSpacing: 2,
            color: INK.paper,
          }}
        >
          TELL ME IN THE COMMENTS
        </div>
        <div
          style={{
            width: 48 * ramp(f, F.tell, F.tell + 16, EASE_OUT),
            height: 1.5,
            background: INK.paper,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
