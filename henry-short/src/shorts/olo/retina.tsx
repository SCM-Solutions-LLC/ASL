import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { F } from "./beats";
import { EASE_IN_OUT, EASE_OUT, pop, ramp } from "./fx";

// The retina: a cone mosaic on a plane the camera flies over, tilts flat, and zooms into. Schematic
// (A6): a jittered hex packing, types drawn in the study's typical L:M:S ratio of about 60:32:8
// (Fong 2025, "Human subjects"). Colours are type labels, not what a cone "looks like".
export const CONE = { L: "#e0875f", M: "#8ccfa4", S: "#8199dc" } as const;
const DEEP = { L: "#5a2214", M: "#1f4a33", S: "#22305e" } as const;
const HOT_M = "#dcf6e4";
type Kind = keyof typeof CONE;

const PLANE = 2200;
const C = PLANE / 2;
const PITCH = 36;
const R = 13.5;
export const PATCH = { x: C - 220, y: C - 220, s: 440 };
const PASS = 56;

const rng = (seed: number) => () => {
  seed = (seed * 1664525 + 1013904223) % 4294967296;
  return seed / 4294967296;
};

type Cone = {
  x: number;
  y: number;
  kind: Kind;
  phase: number;
  j: number;
  d: number;
  patch: boolean;
  reach: number;
  scanAt: number;
  leakAt: number;
};
const CONES: Cone[] = (() => {
  const next = rng(7);
  const out: Cone[] = [];
  const rowH = PITCH * 0.866;
  for (let r = 0; r * rowH < PLANE; r++) {
    for (let c = 0; c * PITCH < PLANE; c++) {
      const u = next();
      const x = c * PITCH + (r % 2 ? PITCH / 2 : 0) + (next() - 0.5) * 7;
      const y = r * rowH + (next() - 0.5) * 7;
      const patch =
        x > PATCH.x &&
        x < PATCH.x + PATCH.s &&
        y > PATCH.y &&
        y < PATCH.y + PATCH.s;
      const fy = (y - PATCH.y) / PATCH.s;
      out.push({
        x,
        y,
        kind: u < 0.08 ? "S" : u < 0.68 ? "L" : "M",
        phase: next() * Math.PI * 2,
        j: next(),
        d: Math.hypot(x - C, y - C),
        patch,
        reach: F.aim + 8 + PASS * fy,
        scanAt: F.mapped + 22 + 48 * fy,
        leakAt: Infinity,
      });
    }
  }
  return out;
})();
const PATCH_M = CONES.filter((c) => c.patch && c.kind === "M");
// Light leak (Fong 2025: about two-thirds of the captured light lands on neighbouring cones): a
// non-M cone next to a hit M cone glows faintly from the moment its neighbour is hit.
for (const c of CONES) {
  // L only: 543 nm "only minimally activates S" (Fong 2025), so S neighbours stay dark.
  if (!c.patch || c.kind !== "L") continue;
  for (const m of PATCH_M) if (Math.hypot(m.x - c.x, m.y - c.y) < PITCH * 1.2) c.leakAt = Math.min(c.leakAt, m.reach);
}

// A value that moves through keyed segments: [from frame, to frame, target, easing].
const track = (
  f: number,
  start: number,
  segs: [number, number, number, (t: number) => number][],
) => {
  let v = start;
  for (const [a, b, to, e] of segs) {
    if (f <= a) break;
    v = v + (to - v) * ramp(f, a, b, e);
  }
  return v;
};

type Light = { v: number; ring: number; scale: number; hot: boolean };
const light = (c: Cone, f: number): Light => {
  const out: Light = { v: 0, ring: 0, scale: 1, hot: false };
  // "three kinds of cone cells": a ripple from the centre lights every cone in its type colour.
  const wave = F.cones + c.d / 18;
  out.v = 0.62 * ramp(f, wave, wave + 12, EASE_OUT);
  // "mapped": everything outside the patch goes dark; the scan line outlines each cone it classifies.
  if (f >= F.mapped) {
    if (!c.patch) out.v *= 1 - ramp(f, F.mapped, F.mapped + 24);
    else {
      out.v = 0.62 - 0.32 * ramp(f, F.mapped, F.mapped + 20);
      out.ring =
        ramp(f, c.scanAt, c.scanAt + 4) *
        (1 - 0.55 * ramp(f, c.scanAt + 6, c.scanAt + 18)) *
        (1 - ramp(f, F.aim, F.aim + 12));
    }
  }
  // "aimed a green laser at the middle cones": L and S go dark; each M cone flashes as the raster reaches it.
  if (f >= F.aim && c.patch) {
    if (c.kind !== "M") out.v = Math.max(0.3 - 0.25 * ramp(f, F.aim, F.aim + 12), f >= c.leakAt ? 0.34 * ramp(f, c.leakAt, c.leakAt + 6) : 0);
    else if (f >= c.reach) {
      const s = pop(f, c.reach, 8, 260);
      out.v = 1;
      out.scale = 1 + 0.9 * (1 - s);
      out.hot = true;
      out.ring = f - c.reach < 18 ? 1 + (f - c.reach) / 18 : 0; // >1 marks a ripple, not the scan outline
    } else out.v = 0.06;
  }
  // "Aim the laser slightly off target": doses land on any neighbour, so L and M both answer.
  if (f >= F.offTarget) {
    if (!c.patch) out.v = 0;
    else if (c.kind === "S") out.v = 0.05;
    else {
      const at = F.offTarget + 6 + c.j * 50;
      out.v = 0.06 + 0.9 * ramp(f, at, at + 6, EASE_OUT);
      out.hot = false;
      out.scale = 1 + 0.6 * (1 - pop(f, at, 9, 240)) * (f >= at ? 1 : 0);
      out.ring = 0;
    }
  }
  return out;
};

export const Retina: React.FC = () => {
  const f = useCurrentFrame();
  const { width, height } = useVideoConfig();

  const rx = track(f, 62, [
    [F.six - 2, F.six + 90, 50, EASE_OUT],
    [F.six + 90, F.mapped, 45, (t) => t],
    [F.mapped, F.mapped + 64, 0, EASE_IN_OUT],
  ]);
  const scale = track(f, 0.55, [
    [F.six - 2, F.six + 90, 1.0, EASE_OUT],
    [F.six + 90, F.mapped, 1.1, (t) => t],
    [F.mapped, F.mapped + 64, 1.9, EASE_IN_OUT],
    [F.aim, F.saw, 2.02, (t) => t],
    [F.saw, F.saw + 60, 1.4, EASE_IN_OUT],
    [F.offTarget - 20, F.offTarget + 30, 1.95, EASE_IN_OUT],
  ]);
  const ty = track(f, 520, [
    [F.six - 2, F.six + 90, 140, EASE_OUT],
    [F.mapped, F.mapped + 64, 0, EASE_IN_OUT],
    [F.saw, F.saw + 60, -260, EASE_IN_OUT],
    [F.offTarget - 20, F.offTarget + 30, 0, EASE_IN_OUT],
  ]);
  // Slow continuous drift, so the frame is never locked off.
  const driftX = Math.sin(f / 70) * 14;
  const spin = Math.sin(f / 110) * 2.2 * (rx / 50);

  const appear = ramp(f, F.six + 4, F.six + 20);
  const dim =
    1 -
    0.97 *
      ramp(f, F.team - 6, F.team + 10) *
      (1 - ramp(f, F.match - 4, F.match + 14)) -
    0.5 *
      ramp(f, F.match - 4, F.match + 14) *
      (1 - ramp(f, F.offTarget - 16, F.offTarget + 6));
  // Gone once the animals section starts: a faint mosaic left mounted behind the later scenes crashed
  // video renders (frames ~3480-3540) and cluttered the text over it.
  if (appear <= 0 || f > F.notOnly + 10) return null;

  const lights = CONES.map((c) => ({ c, l: light(c, f) }));
  const lit = lights.filter((x) => x.l.v > 0.03);
  const rings = lights.filter((x) => x.l.ring > 0.02);

  const scanning = f >= F.aim && f < F.team + 4;
  const jitter = f >= F.offTarget && f < F.notOnly;
  const p = ((((f - F.aim - 8) % PASS) + PASS) % PASS) / PASS;
  const rng2 = rng(Math.floor(f / 3) + 11);
  const spot = jitter
    ? {
        x: PATCH.x + 40 + rng2() * (PATCH.s - 80),
        y: PATCH.y + 40 + rng2() * (PATCH.s - 80),
      }
    : {
        x: PATCH.x + PATCH.s * (0.5 + 0.47 * Math.sin(p * Math.PI * 14)),
        y: PATCH.y + PATCH.s * p,
      };
  const laserOn = (scanning || jitter) && f >= F.aim + 4;
  const brackets =
    ramp(f, F.mapped + 10, F.mapped + 30, EASE_OUT) *
      (1 - ramp(f, F.saw + 20, F.saw + 40)) +
    ramp(f, F.offTarget, F.offTarget + 20, EASE_OUT) *
      (1 - ramp(f, F.notOnly - 8, F.notOnly));
  const scanLine =
    f >= F.mapped + 18 && f < F.mapped + 76
      ? PATCH.y + PATCH.s * ramp(f, F.mapped + 22, F.mapped + 70)
      : null;
  const wash =
    ramp(f, F.offTarget + 30, F.offTarget + 70) * (1 - ramp(f, F.notOnly - 6, F.notOnly));

  return (
    <AbsoluteFill style={{ opacity: appear * dim * (1 - ramp(f, F.notOnly - 6, F.notOnly + 10)) }}>
      <div
        style={{
          position: "absolute",
          left: width / 2,
          top: height / 2,
          width: 0,
          height: 0,
          perspective: 1500,
        }}
      >
        <div
          style={{
            position: "absolute",
            left: -C,
            top: -C,
            width: PLANE,
            height: PLANE,
            transform: `translate(${driftX}px, ${ty}px) rotateX(${rx}deg) rotateZ(${spin}deg) scale(${scale})`,
          }}
        >
          <svg
            width={PLANE}
            height={PLANE}
            viewBox={`0 0 ${PLANE} ${PLANE}`}
            style={{ overflow: "visible" }}
          >
            <defs>
              {(Object.keys(CONE) as Kind[]).map((k) => (
                <radialGradient
                  key={k}
                  id={`cone-${k}`}
                  cx="0.38"
                  cy="0.32"
                  r="0.75"
                >
                  <stop offset="0" stopColor="#ffffff" stopOpacity={0.35} />
                  <stop offset="0.32" stopColor={CONE[k]} />
                  <stop offset="1" stopColor={DEEP[k]} />
                </radialGradient>
              ))}
              <radialGradient id="cone-hot" cx="0.38" cy="0.32" r="0.75">
                <stop offset="0" stopColor="#ffffff" />
                <stop offset="0.4" stopColor={HOT_M} />
                <stop offset="1" stopColor={CONE.M} />
              </radialGradient>
              <filter id="bloom" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="11" />
              </filter>
              <filter id="soft" x="-50%" y="-50%" width="200%" height="200%">
                <feGaussianBlur stdDeviation="4" />
              </filter>
              <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1">
                <stop offset="0" stopColor={CONE.M} stopOpacity={0} />
                <stop offset="0.7" stopColor={CONE.M} stopOpacity={0.35} />
                <stop offset="1" stopColor={HOT_M} stopOpacity={0.9} />
              </linearGradient>
              <linearGradient id="streak" x1="0" y1="0" x2="1" y2="0">
                <stop offset="0" stopColor="#ffffff" stopOpacity={0} />
                <stop offset="0.5" stopColor="#ffffff" stopOpacity={0.95} />
                <stop offset="1" stopColor="#ffffff" stopOpacity={0} />
              </linearGradient>
              <radialGradient id="wash">
                <stop offset="0" stopColor="#d6f25a" stopOpacity={0.55} />
                <stop offset="1" stopColor="#d6f25a" stopOpacity={0} />
              </radialGradient>
            </defs>

            {/* Unlit cones: dim, breathing. */}
            <g>
              {CONES.map((c, i) => (
                <circle
                  key={i}
                  cx={c.x}
                  cy={c.y}
                  r={R}
                  fill={`url(#cone-${c.kind})`}
                  opacity={0.13 + 0.05 * Math.sin(f * 0.05 + c.phase)}
                />
              ))}
            </g>

            {/* Bloom under the lit cones, then their crisp bodies. */}
            <g filter="url(#bloom)">
              {lit.map(({ c, l }, i) => (
                <circle
                  key={i}
                  cx={c.x}
                  cy={c.y}
                  r={R * 1.7 * l.scale}
                  fill={l.hot ? HOT_M : CONE[c.kind]}
                  opacity={l.v * (l.hot ? 1 : 0.75)}
                />
              ))}
            </g>
            <g>
              {lit.map(({ c, l }, i) => (
                <circle
                  key={i}
                  cx={c.x}
                  cy={c.y}
                  r={R * (0.92 + 0.12 * l.v) * l.scale}
                  fill={l.hot ? "url(#cone-hot)" : `url(#cone-${c.kind})`}
                  opacity={Math.min(1, 0.25 + l.v)}
                />
              ))}
            </g>

            {/* Scan outlines (ring <= 1) and hit ripples (ring > 1). */}
            <g fill="none">
              {rings.map(({ c, l }, i) =>
                l.ring <= 1 ? (
                  <circle
                    key={i}
                    cx={c.x}
                    cy={c.y}
                    r={R + 5}
                    stroke={CONE[c.kind]}
                    strokeWidth={2.5}
                    opacity={l.ring}
                  />
                ) : (
                  <circle
                    key={i}
                    cx={c.x}
                    cy={c.y}
                    r={R * (1 + (l.ring - 1) * 2.6)}
                    stroke={HOT_M}
                    strokeWidth={3 * (2 - l.ring)}
                    opacity={(2 - l.ring) * 0.9}
                  />
                ),
              )}
            </g>

            {wash > 0 ? (
              <rect
                x={PATCH.x - 120}
                y={PATCH.y - 120}
                width={PATCH.s + 240}
                height={PATCH.s + 240}
                fill="url(#wash)"
                opacity={wash}
                style={{ mixBlendMode: "screen" }}
              />
            ) : null}

            {/* Viewfinder brackets around the mapped patch. */}
            {brackets > 0 ? (
              <g
                stroke="#eaf6ff"
                strokeWidth={4}
                fill="none"
                strokeLinecap="round"
                opacity={brackets}
                transform={`translate(${C} ${C}) scale(${1.25 - 0.25 * brackets}) translate(${-C} ${-C})`}
              >
                {[
                  [PATCH.x - 18, PATCH.y - 18, 1, 1],
                  [PATCH.x + PATCH.s + 18, PATCH.y - 18, -1, 1],
                  [PATCH.x - 18, PATCH.y + PATCH.s + 18, 1, -1],
                  [PATCH.x + PATCH.s + 18, PATCH.y + PATCH.s + 18, -1, -1],
                ].map(([x, y, dx, dy], i) => (
                  <path
                    key={i}
                    d={`M ${x} ${y + dy * 46} L ${x} ${y} L ${x + dx * 46} ${y}`}
                  />
                ))}
              </g>
            ) : null}

            {/* The classifier's scan line. */}
            {scanLine !== null ? (
              <g>
                <rect
                  x={PATCH.x}
                  y={scanLine - 30}
                  width={PATCH.s}
                  height={30}
                  fill="url(#beam)"
                  opacity={0.5}
                />
                <line
                  x1={PATCH.x - 10}
                  x2={PATCH.x + PATCH.s + 10}
                  y1={scanLine}
                  y2={scanLine}
                  stroke="#dff6ff"
                  strokeWidth={2.5}
                />
              </g>
            ) : null}

            {/* The laser: a volumetric beam from above, a bloom and a lens-flare cross at the spot. */}
            {laserOn ? (
              <g style={{ mixBlendMode: "screen" }}>
                <polygon
                  points={`${spot.x - 70},${PATCH.y - 900} ${spot.x + 70},${PATCH.y - 900} ${spot.x + 5},${spot.y} ${spot.x - 5},${spot.y}`}
                  fill="url(#beam)"
                  filter="url(#soft)"
                />
                <line
                  x1={spot.x}
                  y1={PATCH.y - 900}
                  x2={spot.x}
                  y2={spot.y}
                  stroke="#eafff3"
                  strokeWidth={1.6}
                  opacity={0.8}
                />
                <circle
                  cx={spot.x}
                  cy={spot.y}
                  r={38}
                  fill={CONE.M}
                  opacity={0.75}
                  filter="url(#bloom)"
                />
                <rect
                  x={spot.x - 130}
                  y={spot.y - 1.5}
                  width={260}
                  height={3}
                  fill="url(#streak)"
                />
                <rect
                  x={spot.x - 1.2}
                  y={spot.y - 60}
                  width={2.4}
                  height={120}
                  fill="url(#streak)"
                  transform={`rotate(90 ${spot.x} ${spot.y}) rotate(-90 ${spot.x} ${spot.y})`}
                  opacity={0.7}
                />
                <circle cx={spot.x} cy={spot.y} r={6} fill="#ffffff" />
              </g>
            ) : null}
          </svg>
        </div>
      </div>
      {/* Depth fog toward the far edge while the plane is tilted. */}
      <AbsoluteFill
        style={{
          background:
            "linear-gradient(#03040c 0%, rgba(3,4,12,0.85) 18%, rgba(3,4,12,0) 48%)",
          opacity: rx / 55,
        }}
      />
    </AbsoluteFill>
  );
};


// A small field of cones for the olo letters: only M cones, lit, inside the letter shapes.
export const LetterCones: React.FC<{
  width: number;
  height: number;
  t: number;
}> = ({ width, height, t }) => {
  const f = useCurrentFrame();
  const cones = React.useMemo(() => {
    const next = rng(23);
    const out: { x: number; y: number; m: boolean; j: number }[] = [];
    const p = 30;
    for (let r = 0; r * p * 0.866 < height; r++)
      for (let c = 0; c * p < width; c++)
        out.push({
          x: c * p + (r % 2 ? p / 2 : 0),
          y: r * p * 0.866,
          m: next() > 0.68,
          j: next(),
        });
    return out;
  }, [width, height]);
  return (
    <g>
      {cones.map((c, i) =>
        c.m ? (
          <g
            key={i}
            opacity={
              ramp(t, c.j * 0.6, c.j * 0.6 + 0.4) *
              (0.75 + 0.25 * Math.sin(f * 0.12 + c.j * 9))
            }
          >
            <circle
              cx={c.x}
              cy={c.y}
              r={17}
              fill={HOT_M}
              opacity={0.5}
              filter="url(#lbloom)"
            />
            <circle cx={c.x} cy={c.y} r={11} fill="url(#lhot)" />
          </g>
        ) : (
          <circle
            key={i}
            cx={c.x}
            cy={c.y}
            r={11}
            fill="#2a3358"
            opacity={0.35}
          />
        ),
      )}
    </g>
  );
};
