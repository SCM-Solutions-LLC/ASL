import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_IN_OUT, Glass, Kinetic, pop, ramp } from "./fx";
import { CONE } from "./retina";

// Colours other eyes reach (script claims 9a-9c). A spectrum bar, labelled approximate and "none is
// olo"; the ultraviolet end drawn as hatching, since no screen colour stands for it. Human cones at StatPearls'
// peaks; the bird's fourth cone drawn in the UV band without a number (Stoddard 2020 gives four
// cone types; peaks vary by species). Mantis shrimp: 12 receptors spread across 300-720 nm, the
// range Thoen et al. 2014 give.
const NM0 = 300;
const NM1 = 720;
const BAR_W = 860;
const xOf = (nm: number) => ((nm - NM0) / (NM1 - NM0)) * BAR_W;

// Approximate visible spectrum, 400-700 nm, for the bar only.
const SPECTRUM: [number, string][] = [
  [400, "#5a00b4"],
  [440, "#3340ff"],
  [480, "#0096ff"],
  [500, "#00c8b4"],
  [525, "#2ee04a"],
  [560, "#c4ef00"],
  [585, "#ffd800"],
  [610, "#ff8a00"],
  [650, "#ff2a00"],
  [700, "#8a0000"],
];

const Dot: React.FC<{
  x: number;
  y: number;
  color: string;
  s: number;
  label: string;
  /** Put the label to the left of the dot instead of above it. */
  side?: boolean;
}> = ({ x, y, color, s, label, side }) =>
  s <= 0 ? null : (
    <g transform={`translate(${x} ${y}) scale(${s})`}>
      <circle r={24} fill={color} opacity={0.45} filter="url(#aglow)" />
      <circle r={16} fill={color} stroke="#ffffff" strokeWidth={2.5} />
      <text
        x={side ? -28 : 0}
        y={side ? 12 : -30}
        textAnchor={side ? "end" : "middle"}
        fontFamily={DISPLAY}
        fontWeight={400}
        fontSize={side ? 36 : 42}
        fill="#ffffff"
      >
        {label}
      </text>
    </g>
  );

const Hummingbird: React.FC<{ size: number }> = ({ size }) => (
  <svg width={size} height={size} viewBox="0 0 100 100">
    <path
      d="M 18 52 L 2 49"
      stroke="#e8f0ff"
      strokeWidth={3}
      strokeLinecap="round"
    />
    <ellipse
      cx={42}
      cy={54}
      rx={22}
      ry={11}
      fill="#e8f0ff"
      transform="rotate(-18 42 54)"
    />
    <circle cx={22} cy={50} r={8} fill="#e8f0ff" />
    <path
      d="M 44 48 C 52 18, 78 8, 96 10 C 82 24, 66 38, 52 52 Z"
      fill="#b9d4ff"
    />
    <path d="M 60 64 L 84 82 L 70 62 Z" fill="#e8f0ff" />
    <circle cx={20} cy={48} r={1.8} fill="#0a1030" />
  </svg>
);

export const Animals: React.FC = () => {
  const f = useCurrentFrame();
  const { height } = useVideoConfig();
  if (f < F.notOnly - 4 || f > F.asFor + 6) return null;

  const card =
    pop(f, F.birds - 10, 16, 120) *
    (1 - ramp(f, F.asFor - 8, F.asFor + 4, EASE_IN_OUT));
  const human = ramp(f, F.birds - 4, F.birds + 10);
  const bird =
    pop(f, F.birds + 12, 11, 180) * (1 - ramp(f, F.mantis - 8, F.mantis + 2));
  const uvBand = ramp(f, F.birds + 18, F.birds + 30);
  const shrimp = ramp(f, F.mantis - 2, F.mantis + 6);
  const shrimpCount =
    f < F.mantis ? 0 : Math.min(12, Math.floor((f - F.mantis) / 2.5) + 1);
  const hb =
    pop(f, F.hummingbirds, 14, 150) * (1 - ramp(f, F.mantis - 8, F.mantis + 2));
  const verdict = pop(f, F.surprisingly, 12, 170);

  const bandY = 270;
  return (
    <>
      <div
        style={{ position: "absolute", left: 0, right: 0, top: height * 0.1 }}
      >
        <Kinetic
          text={"Other\neyes"}
          at={F.notOnly}
          out={F.asFor - 4}
          size={120}
          accent={{ words: ["eyes"], color: "#ffd36b" }}
        />
      </div>

      <Glass
        t={card}
        style={{
          left: 60,
          right: 60,
          top: height * 0.33,
          padding: "30px 40px 26px",
        }}
      >
        <svg width={BAR_W} height={450} style={{ overflow: "visible" }}>
          <defs>
            <filter id="aglow" x="-60%" y="-60%" width="220%" height="220%">
              <feGaussianBlur stdDeviation="6" />
            </filter>
            <linearGradient
              id="spectrum"
              x1={xOf(400)}
              x2={xOf(700)}
              y1={0}
              y2={0}
              gradientUnits="userSpaceOnUse"
            >
              {SPECTRUM.map(([nm, c]) => (
                <stop key={nm} offset={(nm - 400) / 300} stopColor={c} />
              ))}
            </linearGradient>
            <pattern
              id="hatch"
              width={12}
              height={12}
              patternUnits="userSpaceOnUse"
              patternTransform="rotate(45)"
            >
              <rect width={12} height={12} fill="#141a3a" />
              <line
                x1={0}
                y1={0}
                x2={0}
                y2={12}
                stroke="#6b5cff"
                strokeWidth={4}
                opacity={0.6}
              />
            </pattern>
          </defs>

          {/* The bar: the UV band hatched (no screen colour stands for it), then the approximate spectrum. */}
          <rect
            x={xOf(300)}
            y={bandY}
            width={xOf(400) - xOf(300)}
            height={34}
            rx={6}
            fill="url(#hatch)"
            opacity={0.35 + 0.65 * uvBand}
          />
          <rect
            x={xOf(400)}
            y={bandY}
            width={xOf(700) - xOf(400)}
            height={34}
            fill="url(#spectrum)"
            opacity={human}
          />
          <rect
            x={xOf(700)}
            y={bandY}
            width={xOf(720) - xOf(700)}
            height={34}
            fill="#2a0000"
            opacity={human}
          />
          <text
            x={0}
            y={bandY + 78}
            fontFamily={MONO}
            fontSize={34}
            letterSpacing={2}
            fill="#b8b0ff"
            opacity={uvBand}
          >
            ULTRAVIOLET
          </text>
          <text
            x={xOf(560)}
            y={bandY + 78}
            textAnchor="middle"
            fontFamily={MONO}
            fontSize={34}
            letterSpacing={1.5}
            fill="rgba(220,230,255,0.75)"
            opacity={human}
          >
            WAVELENGTH →
          </text>

          {/* Row: you, 3 cones. */}
          <text
            x={0}
            y={52}
            fontFamily={DISPLAY}
            fontWeight={400}
            fontSize={62}
            fill="#ffffff"
            opacity={human}
          >
            You · 3 cones
          </text>
          {/* Dimmed while the mantis receptors, drawn in the same row, are on screen. */}
          <g opacity={1 - 0.8 * shrimp}>
          <Dot x={xOf(425)} y={bandY - 50} color={CONE.S} s={human} label="S" />
          <Dot x={xOf(534)} y={bandY - 50} color={CONE.M} s={human} label="M" />
          <Dot x={xOf(560)} y={bandY - 50} color={CONE.L} s={human} label="L" />
          </g>

          {/* Birds add a fourth, in the ultraviolet. */}
          <g opacity={bird}>
            <text
              x={0}
              y={128}
              fontFamily={DISPLAY}
              fontWeight={400}
              fontSize={56}
              fill="#ffd36b"
            >
              Birds · 4 cones
            </text>
            <Dot
              x={xOf(395)}
              y={bandY - 50}
              color="#8f7dff"
              s={bird}
              label="UV/VIOLET"
              side
            />
          </g>

          {/* Some mantis shrimp: 12 receptor types across 300-720 nm. */}
          {shrimp > 0 ? (
            <g>
              <text
                x={0}
                y={128}
                fontFamily={DISPLAY}
                fontWeight={400}
                fontSize={56}
                fill="#ff9b7a"
                opacity={shrimp}
              >
                Some mantis shrimp · {shrimpCount}
              </text>
              {Array.from({ length: 12 }, (_, i) => {
                const s = pop(f, F.mantis + i * 2.5, 12, 200);
                const nm = 300 + (420 * (i + 0.5)) / 12;
                return (
                  <rect
                    key={i}
                    x={xOf(nm) - 12}
                    y={bandY - 74}
                    width={24}
                    height={48}
                    rx={5}
                    fill="#ff9b7a"
                    stroke="#ffffff"
                    strokeWidth={1.5}
                    opacity={s}
                    transform={`translate(0 ${(1 - s) * -30})`}
                  />
                );
              })}
            </g>
          ) : null}
          <text
            x={0}
            y={440}
            fontFamily={MONO}
            fontSize={26}
            letterSpacing={1.5}
            fill="rgba(200,215,255,0.6)"
          >
            COLOURS APPROXIMATE · NONE IS OLO · SCHEMATIC
          </text>
        </svg>
      </Glass>

      {/* Hummingbirds told apart two UV + green mixes (Stoddard 2020). */}
      {hb > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: height * 0.64,
            display: "flex",
            flexDirection: "column",
            alignItems: "center",
            gap: 18,
            opacity: Math.min(1, hb * 1.4),
            translate: `0 ${(1 - hb) * 50}px`,
          }}
        >
          <div style={{ display: "flex", alignItems: "center", gap: 26 }}>
            <Hummingbird size={150} />
            {["33%", "59%"].map((p, i) => (
              <React.Fragment key={p}>
                {i === 1 ? (
                  <div
                    style={{
                      fontFamily: DISPLAY,
                      fontWeight: 400,
                      fontSize: 68,
                      color: "#ffd36b",
                    }}
                  >
                    ≠
                  </div>
                ) : null}
                <div
                  style={{
                    padding: "14px 22px",
                    borderRadius: 22,
                    background: "rgba(10,16,40,0.8)",
                    border: "1.5px solid rgba(220,230,255,0.35)",
                    textAlign: "center",
                  }}
                >
                  <div
                    style={{
                      fontFamily: DISPLAY,
                      fontWeight: 400,
                      fontSize: 62,
                      color: "#ffffff",
                    }}
                  >
                    {p} UV
                  </div>
                  <div
                    style={{
                      fontFamily: MONO,
                      fontSize: 34,
                      letterSpacing: 1.5,
                      color: "#a9c4ee",
                    }}
                  >
                    + GREEN
                  </div>
                </div>
              </React.Fragment>
            ))}
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 38,
              letterSpacing: 1,
              color: "#cfe0ff",
              textAlign: "center",
            }}
          >
            WILD HUMMINGBIRDS TOLD THEM APART
            <br />
            <span style={{ opacity: 0.7, fontSize: 30 }}>STODDARD ET AL., PNAS, 2020</span>
          </div>
        </div>
      ) : null}

      {/* The verdict on mantis shrimp (Thoen et al. 2014). */}
      {verdict > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 60,
            right: 60,
            top: height * 0.65,
            textAlign: "center",
            opacity: Math.min(1, verdict * 1.4),
            scale: `${0.8 + 0.2 * verdict}`,
          }}
        >
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 400,
              fontSize: 80,
              lineHeight: 1.05,
              color: "#e8b46a",
              fontStyle: "italic",
            }}
          >
            But surprisingly bad
            <br />
            at telling colours apart
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 30,
              letterSpacing: 1.5,
              color: "#a9c4ee",
              marginTop: 18,
            }}
          >
            THOEN ET AL., SCIENCE, 2014
          </div>
        </div>
      ) : null}
    </>
  );
};
