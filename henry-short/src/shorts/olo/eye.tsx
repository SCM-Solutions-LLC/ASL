import React from "react";
import {
  AbsoluteFill,
  Easing,
  useCurrentFrame,
  useVideoConfig,
} from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_OUT, Kinetic, pop, ramp } from "./fx";
import { CONE } from "./retina";

// Where the cones are (script claim 2): a schematic eye in cross-section draws itself on, light
// focuses onto the retina at the back, the retina is named, and the camera dives into it, landing
// on the cone mosaic. Labelled schematic (A6): proportions are illustrative.
export const Eye: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const start = F.laser + 30;
  const diveA = F.six - 6;
  const diveB = F.six + 20;
  if (f < start || f > diveB + 2) return null;

  const R = Math.min(width, height) * 0.34;
  const cx = width / 2 - R * 0.15;
  const cy = height * 0.5;
  const back = { x: cx + R, y: cy };
  const draw = ramp(f, start, start + 26, EASE_OUT);
  const lens = ramp(f, start + 10, start + 30, EASE_OUT);
  const rays = ramp(f, start + 22, start + 40, EASE_OUT);
  const retina = ramp(f, F.retina - 4, F.retina + 12, EASE_OUT);
  const glow = 0.6 + 0.4 * Math.sin(f * 0.18);
  // The dive: scale about the back of the eye until the retina fills the frame, then hand off.
  const dive = ramp(f, diveA, diveB, Easing.bezier(0.7, 0, 0.84, 0));
  const zoom = 1 + 13 * dive;

  const arc = (a0: number, a1: number, r: number) => {
    const p = (a: number) => [
      cx + r * Math.cos((a * Math.PI) / 180),
      cy + r * Math.sin((a * Math.PI) / 180),
    ];
    const [x0, y0] = p(a0);
    const [x1, y1] = p(a1);
    return `M ${x0} ${y0} A ${r} ${r} 0 ${Math.abs(a1 - a0) > 180 ? 1 : 0} 1 ${x1} ${y1}`;
  };
  const front = cx - R;

  return (
    <AbsoluteFill
      style={{
        opacity: 1 - ramp(f, diveB - 8, diveB + 2),
        transformOrigin: `${back.x}px ${back.y}px`,
        scale: `${zoom}`,
        filter: `blur(${dive * 6}px)`,
      }}
    >
      <svg width={width} height={height}>
        <defs>
          <filter id="eglow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="9" />
          </filter>
          <linearGradient id="ray" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#fff6d8" stopOpacity={0} />
            <stop offset="0.3" stopColor="#fff6d8" stopOpacity={0.35} />
            <stop offset="1" stopColor="#ffffff" stopOpacity={0.75} />
          </linearGradient>
          <radialGradient id="vitreous" cx="0.45" cy="0.45" r="0.6">
            <stop offset="0" stopColor="#1b2a5c" stopOpacity={0.6} />
            <stop offset="1" stopColor="#0a1030" stopOpacity={0.2} />
          </radialGradient>
        </defs>

        {/* Eyeball, drawn on. */}
        <circle cx={cx} cy={cy} r={R} fill="url(#vitreous)" opacity={draw} />
        <path
          d={arc(-178, 178, R)}
          pathLength={1}
          strokeDasharray={1}
          strokeDashoffset={1 - draw}
          fill="none"
          stroke="#e8f0ff"
          strokeWidth={5}
        />
        {/* Cornea bulge and the lens behind the pupil. */}
        <path
          d={`M ${front + 18} ${cy - R * 0.42} Q ${front - R * 0.32} ${cy} ${front + 18} ${cy + R * 0.42}`}
          fill="none"
          stroke="#bfe0ff"
          strokeWidth={4}
          opacity={draw}
        />
        <ellipse
          cx={front + R * 0.3}
          cy={cy}
          rx={R * 0.11 * lens}
          ry={R * 0.3 * lens}
          fill="rgba(190,225,255,0.25)"
          stroke="#d6ecff"
          strokeWidth={3}
        />
        <line
          x1={front + R * 0.2}
          x2={front + R * 0.2}
          y1={cy - R * 0.5}
          y2={cy - R * 0.2}
          stroke="#8fb6ff"
          strokeWidth={7}
          opacity={draw}
        />
        <line
          x1={front + R * 0.2}
          x2={front + R * 0.2}
          y1={cy + R * 0.2}
          y2={cy + R * 0.5}
          stroke="#8fb6ff"
          strokeWidth={7}
          opacity={draw}
        />

        {/* Light enters, is focused by the lens, and lands on the back of the eye. */}
        {rays > 0 ? (
          <g opacity={rays}>
            <polygon
              points={`${front - R * 0.9},${cy - R * 0.22} ${front + R * 0.3},${cy - R * 0.2} ${front + R * 0.3},${cy + R * 0.2} ${front - R * 0.9},${cy + R * 0.22}`}
              fill="url(#ray)"
              opacity={0.5}
            />
            <polygon
              points={`${front + R * 0.3},${cy - R * 0.2} ${back.x - 4},${cy - 3} ${back.x - 4},${cy + 3} ${front + R * 0.3},${cy + R * 0.2}`}
              fill="url(#ray)"
            />
            <circle
              cx={back.x}
              cy={back.y}
              r={26}
              fill="#ffffff"
              opacity={0.7 * glow}
              filter="url(#eglow)"
            />
          </g>
        ) : null}

        {/* The retina: a glowing band lining the back, speckled with all three cone types mixed
            together (Fong 2025 shows a mixed mosaic, not bands). Dash pattern ~ L:M:S 60:32:8. */}
        <path d={arc(-62, 62, R - 10)} fill="none" stroke="#ffd9c8" strokeWidth={18 * retina} opacity={0.35 * retina} filter="url(#eglow)" />
        {[
          { c: CONE.L, dash: "5 3", off: 0 },
          { c: CONE.M, dash: "3 6", off: 2 },
          { c: CONE.S, dash: "1 11", off: 7 },
        ].map((d) => (
          <path key={d.c} d={arc(-62, 62, R - 10)} fill="none" stroke={d.c} strokeWidth={10} strokeDasharray={d.dash} strokeDashoffset={d.off} opacity={retina} />
        ))}
        {/* Optic nerve leaving the back. */}
        <path
          d={`M ${back.x - 6} ${cy + R * 0.16} L ${back.x + R * 0.36} ${cy + R * 0.3}`}
          stroke="#e8f0ff"
          strokeWidth={22}
          strokeLinecap="round"
          opacity={0.25 * draw}
        />

        {/* Leader and label for the retina. */}
        {retina > 0 ? (
          <g opacity={retina}>
            <line
              x1={back.x + 12}
              y1={cy - R * 0.56}
              x2={back.x - R * 0.12}
              y2={cy - R * 0.84}
              stroke="#ffffff"
              strokeWidth={2.5}
            />
            <circle cx={back.x + 12} cy={cy - R * 0.56} r={6} fill="#ffffff" />
          </g>
        ) : null}
        <text
          x={width / 2}
          y={height - 380}
          textAnchor="middle"
          fontFamily={MONO}
          fontSize={22}
          letterSpacing={1.5}
          fill="rgba(200,220,255,0.55)"
          opacity={draw}
        >
          SCHEMATIC · NOT TO SCALE
        </text>
      </svg>
      <div
        style={{
          position: "absolute",
          left: back.x - R * 0.9,
          top: cy - R * 0.84 - 150,
          width: R * 1.6,
          textAlign: "center",
          opacity: retina,
          translate: `0 ${(1 - pop(f, F.retina - 2, 14, 160)) * 30}px`,
        }}
      >
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 400,
            fontSize: 76,
            color: "#ffffff",
            letterSpacing: 2,
            textShadow: "0 6px 30px rgba(0,0,0,0.6)",
          }}
        >
          Retina
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontSize: 26,
            letterSpacing: 1.5,
            color: "#b9d4ff",
          }}
        >
          BACK OF THE EYE
        </div>
      </div>
      <div
        style={{ position: "absolute", left: 0, right: 0, top: height * 0.1 }}
      >
        <Kinetic
          text="Where colour starts"
          at={start + 6}
          out={F.retina + 30}
          size={64}
          color="#cfe0ff"
          spacing={2}
        />
      </div>
    </AbsoluteFill>
  );
};

// "nearly five million light-sensing cells called cones": a count-up to Curcio 1990's average of
// 4.6 million cones per retina, over the freshly revealed mosaic.
export const SixMillion: React.FC = () => {
  const f = useCurrentFrame();
  const { height } = useVideoConfig();
  const at = F.six + 20;
  const out = F.cones + 6;
  const s = pop(f, at, 14, 150);
  const leave = ramp(f, out - 8, out);
  if (s <= 0 || leave >= 1) return null;
  const n = Math.round(
    4_600_000 * ramp(f, at, at + 26, Easing.out(Easing.cubic)),
  );
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top: height * 0.1,
        textAlign: "center",
        opacity: Math.min(1, s * 1.4) * (1 - leave),
        translate: `0 ${(1 - s) * 50}px`,
      }}
    >
      <div
        style={{
          fontFamily: MONO,
          fontSize: 28,
          letterSpacing: 1.5,
          color: "#b9d4ff",
        }}
      >
        ON AVERAGE
      </div>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 400,
          fontSize: 132,
          color: "#ffffff",
          fontVariantNumeric: "tabular-nums",
          letterSpacing: -2,
          textShadow: "0 8px 40px rgba(0,0,0,0.6)",
        }}
      >
        {n.toLocaleString("en-US")}
      </div>
      <div
        style={{
          fontFamily: DISPLAY,
          fontWeight: 400,
          fontSize: 64,
          color: "#ffd36b",
          letterSpacing: 1.5,
          opacity: ramp(f, F.conesWord - 4, F.conesWord + 6),
          textShadow: "0 0 30px #ffd36b88",
        }}
      >
        cones
      </div>
      <div
        style={{
          fontFamily: MONO,
          fontSize: 24,
          letterSpacing: 1.5,
          color: "#9fb9e8",
          marginTop: 6,
          opacity: ramp(f, F.conesWord, F.conesWord + 10),
        }}
      >
        LIGHT-SENSING CELLS · PER RETINA
      </div>
    </div>
  );
};
