import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_IN_OUT, EASE_OUT, Glass, Kinetic, pop, ramp, span } from "./fx";
import { CONE, LetterCones } from "./retina";

// --------------------------------------------------------------- cone sensitivity (claim 3)
// Schematic curves (A6): M peaks between S and L and overlaps both, as Fong 2025 states. Peaks and
// widths are illustrative, labelled "schematic" on the card; peaks sit inside StatPearls' ranges
// (S 415-430, M 530-537, L 555-565 nm).
const NM = [400, 700] as const;
const CURVES = [
  { k: "S" as const, peak: 425, sd: 24 },
  { k: "M" as const, peak: 534, sd: 42 },
  { k: "L" as const, peak: 560, sd: 48 },
];
const g = (nm: number, peak: number, sd: number) =>
  Math.exp(-((nm - peak) ** 2) / (2 * sd * sd));
const GW = 860;
const GH = 300;
const xOf = (nm: number) => ((nm - NM[0]) / (NM[1] - NM[0])) * GW;
const yOf = (v: number) => GH - v * (GH - 30);
const pathOf = (peak: number, sd: number) => {
  let d = "";
  for (let nm = NM[0]; nm <= NM[1]; nm += 4)
    d += `${d ? "L" : "M"} ${xOf(nm).toFixed(1)} ${yOf(g(nm, peak, sd)).toFixed(1)} `;
  return d;
};

export const CurvesCard: React.FC = () => {
  const f = useCurrentFrame();
  const { height } = useVideoConfig();
  const t =
    pop(f, F.overlap, 16, 120) *
    (1 - ramp(f, F.mapped - 10, F.mapped + 4, EASE_IN_OUT));
  if (t <= 0.001) return null;
  const nm = 400 + 134 * ramp(f, F.light, F.middle + 6, EASE_IN_OUT);
  const bar = ramp(f, F.light - 4, F.light + 6);
  return (
    <Glass
      t={t}
      style={{
        left: 60,
        right: 60,
        top: height * 0.53,
        padding: "34px 40px 30px",
      }}
    >
      <div
        style={{
          fontFamily: MONO,
          fontSize: 24,
          letterSpacing: 1.5,
          color: "#9fc4ff",
          marginBottom: 12,
        }}
      >
        CONE SENSITIVITY · SCHEMATIC
      </div>
      <svg width={GW} height={GH + 50} style={{ overflow: "visible" }}>
        <defs>
          <filter id="cglow" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="6" />
          </filter>
          <linearGradient id="cbar" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#ffffff" stopOpacity={0} />
            <stop offset="0.5" stopColor="#ffffff" stopOpacity={0.5} />
            <stop offset="1" stopColor="#ffffff" stopOpacity={0.05} />
          </linearGradient>
        </defs>
        <line
          x1={0}
          x2={GW}
          y1={GH}
          y2={GH}
          stroke="rgba(200,220,255,0.3)"
          strokeWidth={2}
        />
        {CURVES.map((c, i) => {
          const draw = ramp(
            f,
            F.overlap + 6 + i * 6,
            F.overlap + 30 + i * 6,
            EASE_OUT,
          );
          return (
            <g key={c.k}>
              <path
                d={pathOf(c.peak, c.sd)}
                pathLength={1}
                strokeDasharray={1}
                strokeDashoffset={1 - draw}
                fill="none"
                stroke={CONE[c.k]}
                strokeWidth={10}
                opacity={0.45}
                filter="url(#cglow)"
              />
              <path
                d={pathOf(c.peak, c.sd)}
                pathLength={1}
                strokeDasharray={1}
                strokeDashoffset={1 - draw}
                fill="none"
                stroke={CONE[c.k]}
                strokeWidth={4.5}
                strokeLinecap="round"
              />
              <text
                x={xOf(c.peak)}
                y={yOf(1) - 14}
                textAnchor="middle"
                fontFamily={DISPLAY}
                fontWeight={400}
                fontSize={30}
                fill={CONE[c.k]}
                opacity={draw}
              >
                {c.k}
              </text>
            </g>
          );
        })}
        {/* A beam of one wavelength sweeps in and parks on M's peak: L answers too. */}
        {bar > 0 ? (
          <g opacity={bar}>
            <rect
              x={xOf(nm) - 16}
              y={0}
              width={32}
              height={GH}
              fill="url(#cbar)"
            />
            <line
              x1={xOf(nm)}
              x2={xOf(nm)}
              y1={10}
              y2={GH}
              stroke="#ffffff"
              strokeWidth={2}
            />
            {CURVES.map((c) => {
              const v = g(nm, c.peak, c.sd);
              return (
                <g key={c.k} opacity={v > 0.03 ? 1 : 0.25}>
                  <circle
                    cx={xOf(nm)}
                    cy={yOf(v)}
                    r={10 + 16 * v}
                    fill={CONE[c.k]}
                    opacity={0.5}
                    filter="url(#cglow)"
                  />
                  <circle
                    cx={xOf(nm)}
                    cy={yOf(v)}
                    r={7}
                    fill="#ffffff"
                    stroke={CONE[c.k]}
                    strokeWidth={4}
                  />
                </g>
              );
            })}
          </g>
        ) : null}
        <text
          x={0}
          y={GH + 40}
          fontFamily={MONO}
          fontSize={22}
          fill="rgba(200,220,255,0.6)"
        >
          short wavelengths
        </text>
        <text
          x={GW}
          y={GH + 40}
          textAnchor="end"
          fontFamily={MONO}
          fontSize={22}
          fill="rgba(200,220,255,0.6)"
        >
          long wavelengths
        </text>
      </svg>
      <div style={{ marginTop: 6 }}>
        <Kinetic
          text="Natural light that hits M also hits L or S"
          at={F.also}
          size={40}
          stagger={2}
          accent={{ words: ["M"], color: CONE.M }}
        />
      </div>
    </Glass>
  );
};

// --------------------------------------------------------------- colour range (claims 6 and 8)
// Schematic (A6): an outline standing for the range of colours normal vision reaches, with olo as a
// hollow ring outside it. Not the CIE diagram, and not filled with colour, since a screen could not
// show its edge truthfully either.
export const TONGUE =
  "M 190 400 C 100 330, 80 160, 150 60 C 200 0, 300 20, 370 90 C 460 180, 560 290, 610 330 Z";
const EDGE = { x: 103, y: 215 }; // the point on the outline the "purest teal" marker sits on
export const OUTSIDE = { x: 18, y: 168 };

export const RangeCard: React.FC = () => {
  const f = useCurrentFrame();
  const { height } = useVideoConfig();
  const first =
    pop(f, F.saw + 12, 16, 120) *
    (1 - ramp(f, F.team - 10, F.team + 2, EASE_IN_OUT));
  const second =
    pop(f, F.match, 16, 120) *
    (1 - ramp(f, F.offTarget - 12, F.offTarget, EASE_IN_OUT));
  const t = Math.max(first, second);
  if (t <= 0.001) return null;
  const inMatch = f >= F.match - 10;

  // The ring only ever appears outside the outline (fact-check 2026-11-29: an "olo" ring inside it
  // would misstate claim 6). In the match beat it is pulled to the edge as white is mixed in.
  const appear = inMatch ? 1 : pop(f, F.outside - 4, 11, 180);
  const pull = ramp(f, F.wash, F.white + 8, EASE_IN_OUT);
  const ring = inMatch
    ? {
        x: OUTSIDE.x + (EDGE.x - OUTSIDE.x) * pull,
        y: OUTSIDE.y + (EDGE.y - OUTSIDE.y) * pull,
      }
    : OUTSIDE;
  const haze = inMatch ? ramp(f, F.wash, F.white + 4) : 0;
  const marker = inMatch ? pop(f, F.purest, 12, 160) : 0;
  const matched = inMatch ? pop(f, F.white + 10, 10, 200) : 0;
  const pulse = 1 + 0.08 * Math.sin(f * 0.25);

  return (
    <Glass
      t={t}
      style={{
        left: 60,
        right: 60,
        top: height * 0.52,
        height: 600,
        padding: "34px 40px",
      }}
    >
      <div
        style={{
          fontFamily: MONO,
          fontSize: 24,
          letterSpacing: 1.5,
          color: "#9fc4ff",
        }}
      >
        COLOURS NORMAL VISION REACHES · SCHEMATIC
      </div>
      <svg
        width={860}
        height={470}
        style={{ overflow: "visible", marginTop: 10 }}
      >
        <defs>
          <filter id="rglow" x="-60%" y="-60%" width="220%" height="220%">
            <feGaussianBlur stdDeviation="8" />
          </filter>
          <radialGradient id="tfill" cx="0.4" cy="0.5" r="0.7">
            <stop offset="0" stopColor="#ffffff" stopOpacity={0.1} />
            <stop offset="1" stopColor="#ffffff" stopOpacity={0.02} />
          </radialGradient>
        </defs>
        <g transform="translate(120 20)">
          <path
            d={TONGUE}
            fill="url(#tfill)"
            stroke="rgba(230,240,255,0.85)"
            strokeWidth={3.5}
            pathLength={1}
            strokeDasharray={1}
            strokeDashoffset={
              1 -
              ramp(
                f,
                inMatch ? F.match : F.saw + 16,
                (inMatch ? F.match : F.saw + 16) + 26,
                EASE_OUT,
              )
            }
          />
          {marker > 0 ? (
            <g transform={`translate(${EDGE.x} ${EDGE.y}) scale(${marker})`}>
              <circle r={12} fill="#ffffff" />
              <circle r={20} fill="none" stroke="#ffffff" strokeWidth={2} opacity={0.6} />
              <text
                x={46}
                y={-22}
                fontFamily={MONO}
                fontSize={24}
                fill="#ffffff"
                letterSpacing={2}
              >
                PUREST TEAL LIGHT
              </text>
              <text
                x={46}
                y={8}
                fontFamily={MONO}
                fontSize={22}
                fill="rgba(220,230,255,0.7)"
                letterSpacing={2}
              >
                501–512 nm
              </text>
            </g>
          ) : null}
          {haze > 0 ? (
            <circle
              cx={ring.x}
              cy={ring.y}
              r={30 + 60 * haze}
              fill="#ffffff"
              opacity={0.35 * haze * (1 - matched * 0.6)}
              filter="url(#rglow)"
            />
          ) : null}
          <g transform={`translate(${ring.x} ${ring.y}) scale(${pulse * appear})`} opacity={Math.min(1, appear * 1.5)}>
            <circle
              r={26}
              fill="none"
              stroke={CONE.M}
              strokeWidth={10}
              opacity={0.6}
              filter="url(#rglow)"
            />
            <circle
              r={26}
              fill="none"
              stroke="#e9fff3"
              strokeWidth={4}
              strokeDasharray="6 7"
            />
            <text
              y={-44}
              textAnchor="middle"
              fontFamily={DISPLAY}
              fontWeight={400}
              fontSize={34}
              fill="#ffffff"
            >
              olo
            </text>
          </g>
          {matched > 0 ? (
            <text
              x={EDGE.x + 26}
              y={EDGE.y + 64}
              fontFamily={DISPLAY}
              fontWeight={400}
              fontSize={34}
              fill="#ffffff"
              opacity={matched}
              transform={`translate(0 ${(1 - matched) * 20})`}
            >
              + WHITE = MATCH
            </text>
          ) : null}
        </g>
      </svg>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 40 }}>
        {!inMatch ? (
          <Kinetic
            text="Outside normal colour vision"
            at={F.outside}
            size={42}
            stagger={2}
            accent={{ words: ["Outside"], color: CONE.M }}
          />
        ) : null}
      </div>
    </Glass>
  );
};

// --------------------------------------------------------------- the name (claim 7)
// olo is drawn as a hollow outline holding only lit M cones: never filled with a colour.
export const OloWord: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  const t = span(f, F.team - 2, F.match + 4, 12);
  if (t <= 0) return null;
  const draw = ramp(f, F.team, F.team + 26, EASE_OUT);
  const fill = ramp(f, F.team + 12, F.team + 46);
  const sweep = ramp(f, F.olo + 4, F.olo + 34, EASE_IN_OUT);
  const push = 1 + 0.06 * ramp(f, F.team, F.words);
  // During the quotes the outline shrinks into a header above them.
  const shrink = ramp(f, F.words - 4, F.words + 16, EASE_IN_OUT);
  const size = Math.min(width * 0.54, 600);
  const cy = height * 0.47;
  const text = (props: React.SVGProps<SVGTextElement>) => (
    <text
      x={width / 2}
      y={cy + size * 0.36}
      textAnchor="middle"
      fontFamily={DISPLAY}
      fontWeight={400}
      fontSize={size}
      letterSpacing={-size * 0.02}
      {...props}
    >
      olo
    </text>
  );
  return (
    <AbsoluteFill style={{ opacity: t, scale: `${push * (1 - 0.52 * shrink)}`, translate: `0 ${-height * 0.33 * shrink}px` }}>
      <svg width={width} height={height}>
        <defs>
          <clipPath id="letters">{text({})}</clipPath>
          <filter id="lbloom" x="-50%" y="-50%" width="200%" height="200%">
            <feGaussianBlur stdDeviation="7" />
          </filter>
          <filter id="lstroke" x="-20%" y="-20%" width="140%" height="140%">
            <feGaussianBlur stdDeviation="10" />
          </filter>
          <radialGradient id="lhot" cx="0.38" cy="0.32" r="0.75">
            <stop offset="0" stopColor="#ffffff" />
            <stop offset="0.4" stopColor="#b8ffd8" />
            <stop offset="1" stopColor={CONE.M} />
          </radialGradient>
          <linearGradient
            id="shine"
            x1="0"
            y1="0"
            x2="1"
            y2="0.3"
            gradientTransform={`translate(${-1.2 + 2.4 * sweep} 0)`}
          >
            <stop offset="0.35" stopColor="#ffffff" stopOpacity={0} />
            <stop offset="0.5" stopColor="#ffffff" stopOpacity={1} />
            <stop offset="0.65" stopColor="#ffffff" stopOpacity={0} />
          </linearGradient>
        </defs>
        <g clipPath="url(#letters)">
          <LetterCones width={width} height={height} t={fill} />
        </g>
        {text({
          fill: "none",
          stroke: "#bfe9ff",
          strokeWidth: 14,
          opacity: 0.35 * draw,
          filter: "url(#lstroke)",
        })}
        {text({
          fill: "none",
          stroke: "#f4f9ff",
          strokeWidth: 5,
          strokeDasharray: 2600,
          strokeDashoffset: 2600 * (1 - draw),
        })}
        {sweep > 0 && sweep < 1
          ? text({ fill: "none", stroke: "url(#shine)", strokeWidth: 9 })
          : null}
      </svg>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: cy + size * 0.62,
        }}
      >
        <Kinetic
          text="Can't be shown on any screen"
          at={F.olo + 8}
          size={58}
          stagger={2}
          weight={900}
          color="#cfe6ff"
          spacing={2}
        />
      </div>
    </AbsoluteFill>
  );
};
