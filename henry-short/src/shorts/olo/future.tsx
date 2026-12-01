import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_IN_OUT, EASE_OUT, Glass, Kinetic, pop, ramp } from "./fx";
import { CONE } from "./retina";

// What the team plans next, and today's limit (script claims 9d-9e). Every card is labelled as a
// plan, not a result: Fong 2025's Discussion and Doyle in Berkeley News describe aims.

const Icon: React.FC<{ kind: "loss" | "blind" | "four" }> = ({ kind }) => {
  const dot = (cx: number, c: string, hollow = false) => (
    <circle
      key={cx}
      cx={cx}
      cy={30}
      r={11}
      fill={hollow ? "none" : c}
      stroke={c}
      strokeWidth={3}
    />
  );
  return (
    <svg width={120} height={60} viewBox="0 0 120 60">
      {kind === "loss"
        ? [
            dot(24, CONE.L),
            dot(52, CONE.M, true),
            dot(80, CONE.S),
            dot(108, CONE.L, true),
          ]
        : null}
      {kind === "blind"
        ? [dot(30, CONE.L), dot(60, CONE.M), dot(90, CONE.S)]
        : null}
      {kind === "four"
        ? [
            dot(18, "#d8e0f5"),
            dot(46, CONE.S),
            dot(74, CONE.M),
            dot(102, CONE.L),
          ]
        : null}
    </svg>
  );
};

const Plan: React.FC<{
  at: number;
  out: number;
  kind: "loss" | "blind" | "four";
  title: string;
  sub: string;
  top: number;
}> = ({ at, out, kind, title, sub, top }) => {
  const f = useCurrentFrame();
  const s = pop(f, at, 14, 150) * (1 - ramp(f, out - 8, out, EASE_IN_OUT));
  if (s <= 0) return null;
  return (
    <Glass
      t={s}
      style={{
        left: 60,
        right: 60,
        top,
        padding: "22px 30px",
        display: "flex",
        alignItems: "center",
        gap: 24,
      }}
    >
      <Icon kind={kind} />
      <div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontWeight: 400,
            fontSize: 60,
            lineHeight: 1.06,
            color: "#ffffff",
            whiteSpace: "pre-line",
          }}
        >
          {title}
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontSize: 30,
            letterSpacing: 1,
            color: "#a9c4ee",
            marginTop: 10,
          }}
        >
          {sub}
        </div>
      </div>
    </Glass>
  );
};

export const Future: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();
  if (f < F.asFor - 4 || f > F.so + 4) return null;
  const out = F.forNow;
  const limit =
    pop(f, F.forNow + 4, 15, 140) * (1 - ramp(f, F.so - 8, F.so, EASE_IN_OUT));
  const patch = ramp(f, F.forNow + 14, F.forNow + 34, EASE_OUT);
  const R = Math.min(width, height) * 0.3;
  return (
    <>
      <div
        style={{ position: "absolute", left: 0, right: 0, top: height * 0.1 }}
      >
        <Kinetic
          text={"What's\nnext"}
          at={F.asFor}
          out={F.forNow - 2}
          size={120}
          accent={{ words: ["next"], color: "#ffd36b" }}
        />
      </div>
      {f < out + 4 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: height * 0.29,
            textAlign: "center",
            fontFamily: MONO,
            fontSize: 38,
            letterSpacing: 1.5,
            color: "#ffd36b",
            opacity:
              ramp(f, F.asFor + 10, F.asFor + 20) * (1 - ramp(f, out - 6, out)),
          }}
        >
          ONE DONE · TWO PLANNED
        </div>
      ) : null}
      <Plan
        at={F.vision - 4}
        out={out}
        kind="loss"
        title="Mimic cone loss"
        sub="DONE · ELIFE, 2026"
        top={height * 0.33}
      />
      <Plan
        at={F.colourBlind - 6}
        out={out}
        kind="blind"
        title={"Full colour for red-green\ncolour-blindness?"}
        sub="PLANNED · A TEST THEY WANT TO TRY"
        top={height * 0.33 + 250}
      />
      <Plan
        at={F.fourthCone - 4}
        out={out}
        kind="four"
        title="A fourth kind of cone?"
        sub="PLANNED · AS IF WITH FOUR CONE TYPES"
        top={height * 0.33 + 500}
      />

      {/* Today's limit: a 0.9° patch inside the whole visual field, with the eye held still. */}
      {limit > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top: height * 0.24,
            textAlign: "center",
            opacity: Math.min(1, limit * 1.4),
            translate: `0 ${(1 - limit) * 40}px`,
          }}
        >
          <div
            style={{
              fontFamily: MONO,
              fontSize: 42,
              letterSpacing: 1.5,
              color: "#a9c4ee",
            }}
          >
            FOR NOW
          </div>
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 400,
              fontSize: 150,
              color: "#ffffff",
              lineHeight: 1,
            }}
          >
            0.9°
          </div>
          <svg width={R * 2 + 40} height={R * 2 + 40} style={{ marginTop: 20 }}>
            <circle
              cx={R + 20}
              cy={R + 20}
              r={R}
              fill="rgba(20,30,70,0.5)"
              stroke="rgba(200,220,255,0.4)"
              strokeWidth={2}
              strokeDasharray="6 8"
            />
            <text
              x={R + 20}
              y={R * 0.55}
              textAnchor="middle"
              fontFamily={MONO}
              fontSize={30}
              letterSpacing={1.5}
              fill="rgba(200,220,255,0.75)"
            >
              YOUR VIEW
            </text>
            <rect
              x={R + 20 + R * 0.18 - 6}
              y={R + 20 - 6}
              width={12}
              height={12}
              fill="#ffffff"
              opacity={patch}
            />
            <circle
              cx={R + 20 + R * 0.18}
              cy={R + 20}
              r={20 + 30 * (1 - patch)}
              fill="none"
              stroke="#ffffff"
              strokeWidth={2}
              opacity={patch * 0.7}
            />
            <line
              x1={R + 14}
              x2={R + 26}
              y1={R + 20}
              y2={R + 20}
              stroke="#ffd36b"
              strokeWidth={3}
            />
            <line
              x1={R + 20}
              x2={R + 20}
              y1={R + 14}
              y2={R + 26}
              stroke="#ffd36b"
              strokeWidth={3}
            />
          </svg>
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 400,
              fontSize: 64,
              color: "#ffffff",
              marginTop: 10,
            }}
          >
            ONE TINY PATCH
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 38,
              letterSpacing: 1.5,
              color: "#ffd36b",
              marginTop: 8,
            }}
          >
            EYES FIXED ON ONE SPOT
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 26,
              letterSpacing: 1.5,
              color: "rgba(200,215,255,0.7)",
              marginTop: 12,
            }}
          >
            SCHEMATIC · NOT TO SCALE
          </div>
        </div>
      ) : null}
    </>
  );
};
