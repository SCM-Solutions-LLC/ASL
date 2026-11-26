import React from "react";
import { useCurrentFrame } from "remotion";
import { makeEdit } from "../../edit";
import { SANS, SERIF } from "../../fonts";
import type { Layout } from "../../layout";
import alignment from "../../generated/betelgeuse.alignment.json";
import { Starfield } from "../../scenes/space";
import type { Short } from "../types";
import { ease, ramp } from "../altar-stone/shots";

// One star, followed through its story: Orion, then into Betelgeuse as it fades; the outburst and its
// dust; how long its light takes; the six-year cycle; Siwarha and its wake; and what comes next.
//
// VO: Kokoro (`npm run tts -- betelgeuse`) from script/betelgeuse.txt, fact-checked in
// factcheck/betelgeuse.json. On-screen claims are checked in review/betelgeuse.a6.md. Drawn rules from
// the SOURCES block: the dust covers part (about a quarter) of the star, in its southern half (NASA20,
// M21); no distance is given as one number (claim 9); the companion and its orbit are schematic, and the
// orbit sits inside the star's extended atmosphere (NASA26); the light curve is a schematic shape, not data.
const edit = makeEdit({
  alignment,
  keyPhrases: [
    ["two-thirds"],
    ["about", "to", "explode."],
    ["four", "hundred", "million", "Suns"],
    ["cloud", "of", "dust"],
    ["hundreds", "of", "years"],
    ["six", "years"],
    ["hidden", "companion", "star."],
    ["Siwarha,"],
    ["her", "bracelet."],
    ["wake."],
    ["hundred", "thousand", "years"],
    ["too", "far", "away"],
    ["November", "2027."],
  ],
  breakAfter: [
    "2019,",
    "dust",
    "scientist",
    "star,",
    "away",
    "look",
    "supergiant",
    "space,",
    "mystery:",
    "cycle,",
    "predicted,",
    "2026,",
    "close",
    "atmosphere,",
    "yes.",
    "study",
  ],
});

const F = {
  fade: edit.at("fade"),
  lost: edit.at("lost"),
  explode: edit.at("explode"),
  wasnt: edit.at("wasn't"),
  size: edit.at("betelgeuse", 1),
  suns: edit.at("suns"),
  hubble: edit.at("hubble"),
  space: edit.at("space"),
  dust: edit.at("dust"),
  april: edit.at("april"),
  dimming: edit.at("dimming"),
  far: edit.at("far"),
  hundreds: edit.at("hundreds"),
  but: edit.at("but"),
  cycle: edit.at("cycle"),
  century: edit.at("century"),
  companion: edit.at("companion"),
  spotted: edit.at("glimpse"),
  named: edit.at("named"),
  wake: edit.at("wake"),
  orbits: edit.at("orbits"),
  explain: edit.at("explain"),
  so: edit.at("so", 3), // "so big", "so far", "so close", then "So will"
  one: edit.at("one", 1),
  hundredK: edit.at("thousand"),
  harm: edit.at("harm"),
  telescopes: edit.at("telescopes", 1),
  november: edit.at("november"),
  end: edit.duration,
};

const INK = "#f6efe6";
const DIM = "#a99f93";
const GOLD = "#f1c74f";
const RED = "#ff7a45";
const BLUE = "#9cc7ff";
const SHADOW = "0 2px 10px rgba(0,0,0,0.95), 0 0 24px rgba(0,0,0,0.7)";
const TITLE: React.CSSProperties = {
  fontFamily: SANS,
  fontWeight: 700,
  letterSpacing: "0.06em",
  textTransform: "uppercase",
  color: INK,
  textShadow: SHADOW,
  whiteSpace: "pre",
};
const SUB: React.CSSProperties = {
  fontFamily: SERIF,
  fontStyle: "italic",
  color: DIM,
  textShadow: SHADOW,
  whiteSpace: "pre",
};

const at = <T,>(L: Layout, v: T, w: T) => (L.vertical ? v : w);
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const fade = (f: number, a: number, b: number, d = 8) =>
  ramp(f, a, a + d) * (1 - ramp(f, b - d, b));
const D = Math.PI / 180;

// Orion, simplified: the seven bright stars, in stage units. Betelgeuse is first, at the origin.
const ORION = [
  { x: 0, y: 0, r: 13, c: "#ffb36b" }, // Betelgeuse
  { x: 300, y: 30, r: 9, c: "#cfe0ff" }, // Bellatrix
  { x: 120, y: 300, r: 7, c: "#e8efff" }, // Alnitak
  { x: 160, y: 285, r: 7, c: "#e8efff" }, // Alnilam
  { x: 200, y: 270, r: 7, c: "#e8efff" }, // Mintaka
  { x: 60, y: 560, r: 9, c: "#d8e4ff" }, // Saiph
  { x: 330, y: 540, r: 12, c: "#bcd4ff" }, // Rigel
];
const LINES = [
  [0, 1],
  [0, 2],
  [1, 4],
  [2, 3],
  [3, 4],
  [2, 5],
  [4, 6],
];

// The convection blobs on the disc, seeded.
const CELLS = Array.from({ length: 14 }, (_, i) => {
  const a = Math.sin(i * 91.3) * 43758.5453;
  const b = Math.sin(i * 47.9) * 12345.678;
  return {
    x: a - Math.floor(a),
    y: b - Math.floor(b),
    s: 0.18 + (0.14 * ((i * 5) % 4)) / 3,
  };
});

// Brightness, 1 = normal: the Great Dimming in the hook (down to under a third), back to normal for the
// rewind, dimmed again as the dust forms, normal by April 2020.
const brightAt = (f: number) => {
  if (f < F.hubble - 10) return 1 - 0.7 * ease(ramp(f, F.fade, F.lost + 20));
  if (f < F.hubble) return lerp(0.3, 1, ramp(f, F.hubble - 10, F.hubble));
  return (
    1 -
    0.7 *
      ease(ramp(f, F.space, F.dust + 20)) *
      (1 - ease(ramp(f, F.april, F.april + 30)))
  );
};

export const Betelgeuse: React.FC<{
  x: number;
  y: number;
  r: number;
  dark: number;
  dust: number;
  f: number;
  aura: number;
}> = ({ x, y, r, dark, dust, f, aura }) => (
  <>
    {/* The extended outer atmosphere: the companion orbits inside it (NASA26). */}
    <div
      style={{
        position: "absolute",
        left: x - r * 2.8,
        top: y - r * 2.8,
        width: r * 5.6,
        height: r * 5.6,
        borderRadius: "50%",
        background: `radial-gradient(circle, rgba(255,120,60,${0.22 * aura}) 30%, rgba(255,90,40,${0.08 * aura}) 55%, transparent 72%)`,
      }}
    />
    <div
      style={{
        position: "absolute",
        left: x - r * 1.5,
        top: y - r * 1.5,
        width: r * 3,
        height: r * 3,
        borderRadius: "50%",
        background:
          "radial-gradient(circle, rgba(255,150,80,0.35) 30%, transparent 68%)",
      }}
    />
    <div
      style={{
        position: "absolute",
        left: x - r,
        top: y - r,
        width: 2 * r,
        height: 2 * r,
        borderRadius: "50%",
        overflow: "hidden",
        background:
          "radial-gradient(circle at 42% 40%, #ffd9a0 0%, #ff9a4a 40%, #d2461f 78%, #6a1a0a 100%)",
      }}
    >
      {CELLS.map((c, i) => (
        <div
          key={i}
          style={{
            position: "absolute",
            left: (c.x + 0.02 * Math.sin(f / 40 + i)) * 2 * r - c.s * r,
            top: c.y * 2 * r - c.s * r,
            width: c.s * 2 * r,
            height: c.s * 2 * r,
            borderRadius: "50%",
            background:
              i % 3
                ? "radial-gradient(circle, rgba(255,230,170,0.35), transparent 70%)"
                : "radial-gradient(circle, rgba(120,30,10,0.35), transparent 70%)",
          }}
        />
      ))}
      {/* The dust: a dark veil over the southern part of the disc. */}
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `radial-gradient(ellipse 85% 60% at 40% 92%, rgba(25,10,6,${0.92 * dust}) 0%, rgba(25,10,6,${0.6 * dust}) 45%, transparent 75%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          inset: 0,
          background: `rgba(0,0,0,${dark})`,
        }}
      />
    </div>
  </>
);

const Scene: React.FC<{ L: Layout }> = ({ L }) => {
  const f = useCurrentFrame();
  const v = L.vertical;

  // Where the star sits, and how big: close for the hook and outburst, smaller once there is an orbit to show.
  const C = at(L, { x: 960, y: 300 }, { x: 700, y: 420 });
  const r = lerp(
    at(L, 255, 290),
    at(L, 150, 140),
    ease(ramp(f, F.century - 10, F.century + 30)),
  );

  // The opening: Orion, then a push into Betelgeuse.
  const orionO = 1 - ramp(f, F.fade - 6, F.fade + 14);
  const push = ease(ramp(f, F.fade - 20, F.fade + 16));
  const scale = lerp(1, 18, push);
  const starO = ramp(f, F.fade - 4, F.fade + 14);

  const b = brightAt(f);
  const dark = 0.55 * (1 - b);
  const dust = Math.min(1, (1 - b) / 0.7);

  // The outburst: a bright plume leaves the southeast limb, drifts out, cools from gold to dark.
  const plume = fade(f, F.hubble + 6, F.april + 10, 10);
  const pt = ease(ramp(f, F.hubble + 6, F.dust));
  const pang = 120 * D;
  const px = C.x + Math.cos(pang) * r * lerp(0.95, 1.35, pt);
  const py = C.y + Math.sin(pang) * r * lerp(0.95, 1.35, pt);
  const cool = ramp(f, F.space, F.dust + 6);

  // The companion: schematic orbit at 1.9 star radii, clockwise as in the NASA/STScI concept.
  const orbitR = 1.9 * r;
  const compO = ramp(f, F.spotted, F.spotted + 12);
  const ghostO = fade(f, F.companion - 6, F.spotted + 6, 10);
  const th = (115 - 0.12 * Math.max(0, f - F.spotted)) * D;
  const cx = C.x + orbitR * Math.cos(th);
  const cy = C.y + orbitR * Math.sin(th);
  const wakeO =
    ramp(f, F.wake - 6, F.wake + 14) * (1 - ramp(f, F.so - 6, F.so + 6));

  // The panel under the star.
  const P = at(
    L,
    { x: 560, y: 700, w: 800, h: 270 },
    { x: 1180, y: 230, w: 640, h: 360 },
  );
  const meterO =
    ramp(f, F.fade - 4, F.fade + 8) * (1 - ramp(f, F.size - 6, F.size + 4)) +
    fade(f, F.hubble, F.dimming, 10);
  const lightO = fade(f, F.dimming, F.but, 10);
  const curveO =
    fade(f, F.but, F.century + 10, 10) + fade(f, F.explain - 4, F.so, 10);
  const futureO = ramp(f, F.so, F.so + 12);
  const panelO = Math.max(meterO, lightO, curveO, futureO);
  const outro = 1 - ramp(f, F.telescopes + 24, F.telescopes + 34); // "too far away to harm us" holds into the last line

  return (
    <>
      <div
        style={{
          position: "absolute",
          left: -600,
          top: -700,
          width: 3120,
          height: 2600,
          background: "#04030a",
        }}
      />
      <Starfield drift={0.04} />

      {/* Orion, pushing in on Betelgeuse. */}
      {orionO > 0 ? (
        <>
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
              opacity: orionO,
            }}
          >
            <g
              transform={`translate(${C.x} ${C.y}) scale(${scale}) translate(-140 -120)`}
            >
              {LINES.map(([a, c], i) => (
                <line
                  key={i}
                  x1={ORION[a].x + 140}
                  y1={ORION[a].y + 120}
                  x2={ORION[c].x + 140}
                  y2={ORION[c].y + 120}
                  stroke="rgba(200,210,255,0.25)"
                  strokeWidth={2}
                />
              ))}
              {ORION.map((s, i) => (
                <g key={i}>
                  <circle
                    cx={s.x + 140}
                    cy={s.y + 120}
                    r={s.r * 2.4}
                    fill={s.c}
                    opacity={0.18}
                  />
                  <circle cx={s.x + 140} cy={s.y + 120} r={s.r} fill={s.c} />
                </g>
              ))}
            </g>
          </svg>
          <div
            style={{
              position: "absolute",
              left: C.x - 30,
              top: C.y - 70,
              translate: "-100% 0",
              opacity: orionO * (1 - push),
            }}
          >
            <div style={{ ...TITLE, fontSize: 40, color: "#ffb36b" }}>
              Betelgeuse
            </div>
          </div>
          <div
            style={{
              position: "absolute",
              left: C.x + 200,
              top: C.y + 560,
              opacity: orionO * (1 - push),
            }}
          >
            <div style={{ ...SUB, fontSize: 30 }}>Orion</div>
          </div>
        </>
      ) : null}

      {starO > 0 ? (
        <div style={{ opacity: starO }}>
          <Betelgeuse
            x={C.x}
            y={C.y}
            r={r}
            dark={dark}
            dust={dust}
            f={f}
            aura={ramp(f, F.century, F.spotted)}
          />
        </div>
      ) : null}

      {/* Hook: "supernova?", then struck out. */}
      <div
        style={{
          position: "absolute",
          left: C.x,
          top: C.y - 40,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.explode - 4, F.wasnt + 30, 6),
        }}
      >
        <div style={{ ...TITLE, fontSize: 92, color: GOLD }}>Supernova?</div>
      </div>
      {f >= F.wasnt && f < F.wasnt + 30 ? (
        <svg
          width={1920}
          height={1080}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
        >
          <line
            x1={C.x - 260}
            y1={C.y + 40}
            x2={C.x + 260}
            y2={C.y - 20}
            stroke={RED}
            strokeWidth={16}
            strokeLinecap="round"
            opacity={ramp(f, F.wasnt, F.wasnt + 4)}
          />
        </svg>
      ) : null}

      {/* Size: the Sun, to scale, beside the star (radius 1/750 of Betelgeuse's, J20). */}
      {fade(f, F.size, F.hubble, 10) > 0 ? (
        <>
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
              opacity: fade(f, F.size, F.hubble, 10),
            }}
          >
            <circle
              cx={C.x + r + 60}
              cy={C.y + r - 60}
              r={Math.max(1.2, r / 750)}
              fill="#fff6c8"
            />
            <circle
              cx={C.x + r + 60}
              cy={C.y + r - 60}
              r={18}
              fill="none"
              stroke={GOLD}
              strokeWidth={3}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: C.x + r + 60,
              top: C.y + r - 30,
              translate: "-50% 0",
              textAlign: "center",
              opacity: fade(f, F.size + 6, F.hubble, 10),
            }}
          >
            <div style={{ ...TITLE, fontSize: 28, color: GOLD }}>The Sun</div>
            <div style={{ ...SUB, fontSize: 24 }}>to scale</div>
          </div>
          <div
            style={{
              position: "absolute",
              left: C.x,
              top: at(L, 720, 800),
              translate: "-50% 0",
              textAlign: "center",
              opacity:
                ramp(f, F.suns - 10, F.suns + 4) *
                (1 - ramp(f, F.hubble - 8, F.hubble)),
            }}
          >
            <div style={{ ...TITLE, fontSize: at(L, 56, 64), color: GOLD }}>
              400,000,000+ Suns
            </div>
            <div style={{ ...SUB, fontSize: 32 }}>could fit inside</div>
          </div>
        </>
      ) : null}

      {/* The outburst and the dust it became. */}
      {plume > 0 ? (
        <svg
          width={1920}
          height={1080}
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            overflow: "visible",
            opacity: plume,
          }}
        >
          <defs>
            <radialGradient id="plume">
              <stop
                offset="0"
                stopColor={cool > 0.5 ? "#3a1a10" : "#fff0b0"}
                stopOpacity={0.95}
              />
              <stop
                offset="1"
                stopColor={cool > 0.5 ? "#1a0a06" : "#ffb347"}
                stopOpacity={0}
              />
            </radialGradient>
          </defs>
          <ellipse
            cx={px}
            cy={py}
            rx={r * lerp(0.18, 0.55, pt)}
            ry={r * lerp(0.12, 0.35, pt)}
            fill="url(#plume)"
            transform={`rotate(30 ${px} ${py})`}
          />
        </svg>
      ) : null}
      <div
        style={{
          position: "absolute",
          left: C.x - r * 0.6,
          top: C.y + r + 10,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.hubble + 6, F.space, 8),
        }}
      >
        <div style={{ ...TITLE, fontSize: 30, color: GOLD }}>Hot gas</div>
        <div style={{ ...SUB, fontSize: 24 }}>Hubble · Sept–Nov 2019</div>
      </div>
      <div
        style={{
          position: "absolute",
          left: C.x - r * 0.6,
          top: C.y + r + 10,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.space + 4, F.april + 10, 8),
        }}
      >
        <div style={{ ...TITLE, fontSize: 30 }}>Dust cloud</div>
        <div style={{ ...SUB, fontSize: 24 }}>blocked ~¼ of the star</div>
      </div>
      <div
        style={{
          position: "absolute",
          left: at(L, 560, 60),
          top: at(L, -170, 60),
          opacity: fade(f, F.hubble - 4, F.dimming, 8),
        }}
      >
        <div style={{ ...SUB, fontSize: 28, color: INK }}>
          {f < F.april ? "Rewind · late 2019" : "April 2020 · back to normal"}
        </div>
      </div>

      {/* The companion: first a guess, then a faint star, then its wake. */}
      {ghostO > 0 ? (
        <svg
          width={1920}
          height={1080}
          style={{
            position: "absolute",
            left: 0,
            top: 0,
            overflow: "visible",
            opacity: ghostO,
          }}
        >
          <circle
            cx={C.x}
            cy={C.y}
            r={orbitR}
            fill="none"
            stroke={BLUE}
            strokeWidth={3}
            strokeDasharray="10 12"
            opacity={0.6}
          />
          <text
            x={C.x + orbitR * Math.cos(115 * D)}
            y={C.y + orbitR * Math.sin(115 * D) + 16}
            textAnchor="middle"
            fontFamily={SANS}
            fontWeight={800}
            fontSize={54}
            fill={BLUE}
          >
            ?
          </text>
        </svg>
      ) : null}
      {compO > 0 ? (
        <svg
          width={1920}
          height={1080}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
        >
          <circle
            cx={C.x}
            cy={C.y}
            r={orbitR}
            fill="none"
            stroke={BLUE}
            strokeWidth={2}
            strokeDasharray="6 12"
            opacity={0.35 * compO}
          />
          {wakeO > 0
            ? Array.from({ length: 26 }, (_, i) => {
                const a = th + (i + 1) * 4.5 * D;
                const rr = orbitR + i * 2.2;
                return (
                  <circle
                    key={i}
                    cx={C.x + rr * Math.cos(a)}
                    cy={C.y + rr * Math.sin(a)}
                    r={6 + i * 1.6}
                    fill="#7a1e10"
                    opacity={wakeO * 0.5 * (1 - i / 26)}
                  />
                );
              })
            : null}
          <circle cx={cx} cy={cy} r={22} fill={BLUE} opacity={0.25 * compO} />
          <circle cx={cx} cy={cy} r={7} fill="#e6f0ff" opacity={compO} />
        </svg>
      ) : null}
      <div
        style={{
          position: "absolute",
          left: cx,
          top: cy + 30,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.spotted + 4, F.wake, 8),
        }}
      >
        <div style={{ ...TITLE, fontSize: 34, color: BLUE }}>
          {f < F.named ? "A faint star?" : "Siwarha"}
        </div>
        <div style={{ ...SUB, fontSize: 26 }}>
          {f < F.named ? "Gemini North · 2024 · likely" : "“her bracelet”"}
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: cx,
          top: cy + 30,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.wake, F.explain, 8),
        }}
      >
        <div style={{ ...TITLE, fontSize: 34, color: "#ff9b84" }}>Its wake</div>
        <div style={{ ...SUB, fontSize: 26 }}>
          Hubble + ground telescopes · 2026
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: C.x,
          top: C.y - orbitR - 120,
          translate: "-50% 0",
          textAlign: "center",
          opacity: fade(f, F.century, F.spotted + 4, 10),
        }}
      >
        <div style={{ ...TITLE, fontSize: 34, color: BLUE }}>
          A hidden companion?
        </div>
        <div style={{ ...SUB, fontSize: 26 }}>
          suspected for about a century
        </div>
      </div>
      <div
        style={{
          position: "absolute",
          left: C.x,
          top: C.y - orbitR - 100,
          translate: "-50% 0",
          textAlign: "center",
          opacity:
            ramp(f, F.orbits, F.orbits + 10) * (1 - ramp(f, F.so - 6, F.so)),
        }}
      >
        <div style={{ ...TITLE, fontSize: 28 }}>
          {"Inside the giant's\nouter atmosphere"}
        </div>
      </div>

      {/* Credit / scale note. */}
      <div
        style={{
          position: "absolute",
          ...(v ? { left: 1395, top: -196 } : { left: 1900, top: 16 }),
          translate: "-100% 0",
          textAlign: "right",
          fontFamily: SERIF,
          fontStyle: "italic",
          fontSize: 22,
          color: DIM,
          opacity: 0.8,
          whiteSpace: "pre",
        }}
      >
        {f < F.fade
          ? "Orion, simplified"
          : f < F.century
            ? "Illustration"
            : "Illustration · companion and orbit schematic"}
      </div>

      {/* The panel. */}
      {panelO > 0 ? (
        <div
          style={{
            position: "absolute",
            left: P.x,
            top: P.y,
            width: P.w,
            height: P.h,
            borderRadius: 22,
            background: "rgba(8,6,14,0.82)",
            border: "2px solid rgba(255,255,255,0.08)",
            opacity: panelO,
          }}
        />
      ) : null}

      {meterO > 0 ? (
        <div
          style={{
            position: "absolute",
            left: P.x,
            top: P.y,
            width: P.w,
            height: P.h,
            opacity: meterO,
          }}
        >
          <div style={{ position: "absolute", left: 28, top: 20 }}>
            <div style={{ ...TITLE, fontSize: 28 }}>Brightness</div>
            <div style={{ ...SUB, fontSize: 22 }}>
              {f < F.hubble ? "Oct 2019 → Feb 2020" : "late 2019 → April 2020"}
            </div>
          </div>
          <div
            style={{
              position: "absolute",
              left: 40,
              right: 40,
              top: P.h / 2,
              height: 50,
              borderRadius: 10,
              background: "#2b2530",
              overflow: "hidden",
            }}
          >
            <div
              style={{
                position: "absolute",
                left: 0,
                top: 0,
                bottom: 0,
                width: `${b * 100}%`,
                background: "linear-gradient(90deg, #d2461f, #ffb36b)",
              }}
            />
          </div>
          <div
            style={{
              position: "absolute",
              left: 40,
              top: P.h / 2 + 64,
              opacity:
                f < F.hubble
                  ? ramp(f, F.lost, F.lost + 10)
                  : ramp(f, F.dust, F.dust + 10) *
                    (1 - ramp(f, F.april, F.april + 10)),
            }}
          >
            <div style={{ ...TITLE, fontSize: 28, color: GOLD }}>
              Under ⅓ left
            </div>
          </div>
        </div>
      ) : null}

      {lightO > 0 ? (
        <div
          style={{
            position: "absolute",
            left: P.x,
            top: P.y,
            width: P.w,
            height: P.h,
            opacity: lightO,
          }}
        >
          <div style={{ position: "absolute", left: 28, top: 20 }}>
            <div style={{ ...TITLE, fontSize: 28 }}>
              Its light takes centuries
            </div>
            <div style={{ ...SUB, fontSize: 22 }}>
              estimates: 530 to 725 light-years
            </div>
          </div>
          <svg
            width={P.w}
            height={P.h}
            style={{ position: "absolute", left: 0, top: 0 }}
          >
            <line
              x1={70}
              y1={P.h / 2 + 30}
              x2={P.w - 70}
              y2={P.h / 2 + 30}
              stroke={DIM}
              strokeWidth={3}
              strokeDasharray="8 10"
            />
            <circle cx={70} cy={P.h / 2 + 30} r={16} fill="#ff9a4a" />
            <circle cx={P.w - 70} cy={P.h / 2 + 30} r={12} fill="#6ab0ff" />
            <circle
              cx={70 + (P.w - 140) * ease(ramp(f, F.far, F.hundreds + 30))}
              cy={P.h / 2 + 30}
              r={9}
              fill={GOLD}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: 40,
              top: P.h / 2 + 60,
              fontFamily: SANS,
              fontWeight: 700,
              fontSize: 22,
              color: DIM,
            }}
          >
            BETELGEUSE
          </div>
          <div
            style={{
              position: "absolute",
              right: 40,
              top: P.h / 2 + 60,
              fontFamily: SANS,
              fontWeight: 700,
              fontSize: 22,
              color: DIM,
            }}
          >
            EARTH
          </div>
        </div>
      ) : null}

      {curveO > 0 ? (
        <div
          style={{
            position: "absolute",
            left: P.x,
            top: P.y,
            width: P.w,
            height: P.h,
            opacity: curveO,
          }}
        >
          <div style={{ position: "absolute", left: 28, top: 20 }}>
            <div style={{ ...TITLE, fontSize: 28 }}>
              {f < F.explain - 4
                ? "A slow brightness cycle"
                : "One orbit ≈ one cycle?"}
            </div>
            <div style={{ ...SUB, fontSize: 22 }}>
              schematic · about 2,100 days ≈ 6 years
            </div>
          </div>
          <svg
            width={P.w}
            height={P.h}
            style={{ position: "absolute", left: 0, top: 0 }}
          >
            <path
              d={Array.from({ length: 121 }, (_, i) => {
                const x = 40 + ((P.w - 80) * i) / 120;
                const y =
                  P.h / 2 +
                  40 +
                  34 * Math.sin((i / 120) * 2 * Math.PI * 2) +
                  8 * Math.sin((i / 120) * 2 * Math.PI * 11);
                return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
              }).join(" ")}
              fill="none"
              stroke="#ffb36b"
              strokeWidth={4}
              strokeDasharray={P.w * 2}
              strokeDashoffset={
                P.w * 2 * (1 - ease(ramp(f, F.but, F.cycle + 20)))
              }
            />
            <line
              x1={40 + (P.w - 80) * 0.125}
              y1={P.h - 30}
              x2={40 + (P.w - 80) * 0.625}
              y2={P.h - 30}
              stroke={GOLD}
              strokeWidth={4}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: 40 + (P.w - 80) * 0.375,
              top: P.h - 66,
              translate: "-50% 0",
              fontFamily: SANS,
              fontWeight: 700,
              fontSize: 22,
              color: GOLD,
            }}
          >
            ~6 YEARS
          </div>
        </div>
      ) : null}

      {futureO > 0 ? (
        <div
          style={{
            position: "absolute",
            left: P.x,
            top: P.y,
            width: P.w,
            height: P.h,
            opacity: futureO,
          }}
        >
          <div
            style={{ position: "absolute", left: 28, top: 20, opacity: outro }}
          >
            <div style={{ ...TITLE, fontSize: 28 }}>When will it explode?</div>
            <div style={{ ...SUB, fontSize: 22 }}>
              one detailed study (Joyce et al. 2020)
            </div>
          </div>
          <svg
            width={P.w}
            height={P.h}
            style={{ position: "absolute", left: 0, top: 0, opacity: outro }}
          >
            <line
              x1={60}
              y1={P.h / 2 + 20}
              x2={60 + (P.w - 120) * ease(ramp(f, F.one, F.hundredK + 20))}
              y2={P.h / 2 + 20}
              stroke={DIM}
              strokeWidth={5}
            />
            <rect x={56} y={P.h / 2} width={8} height={40} rx={3} fill={INK} />
          </svg>
          <div
            style={{
              position: "absolute",
              left: 50,
              top: P.h / 2 + 50,
              fontFamily: SANS,
              fontWeight: 800,
              fontSize: 24,
              color: INK,
              opacity: outro,
            }}
          >
            NOW
          </div>
          <div
            style={{
              position: "absolute",
              right: 50,
              top: P.h / 2 + 50,
              textAlign: "right",
              fontFamily: SANS,
              fontWeight: 800,
              fontSize: 26,
              color: GOLD,
              opacity: ramp(f, F.hundredK, F.hundredK + 10) * outro,
            }}
          >
            ~100,000 YEARS
          </div>
          <div
            style={{
              position: "absolute",
              left: P.w / 2,
              top: P.h / 2 - 40,
              translate: "-50% 0",
              opacity: ramp(f, F.harm - 8, F.harm + 4) * outro,
            }}
          >
            <div style={{ ...TITLE, fontSize: 26, color: "#8fe0a0" }}>
              too far away to harm us
            </div>
          </div>
          <div
            style={{
              position: "absolute",
              left: P.w / 2,
              top: P.h / 2 - 70,
              translate: "-50% 0",
              textAlign: "center",
              opacity: ramp(f, F.telescopes + 30, F.telescopes + 40),
            }}
          >
            <div style={{ ...TITLE, fontSize: 30, color: BLUE }}>
              Next good look at Siwarha
            </div>
            <div style={{ ...TITLE, fontSize: 56, color: GOLD, marginTop: 10 }}>
              November 2027
            </div>
            <div style={{ ...SUB, fontSize: 24, marginTop: 6 }}>
              through telescopes
            </div>
          </div>
        </div>
      ) : null}
    </>
  );
};

export const betelgeuse: Short = {
  slug: "betelgeuse",
  title: "Betelgeuse wasn't exploding. It has a hidden companion.",
  edit,
  looks: [{ id: "Space", Set: () => null, cast: () => [] }],
  props: (L) => <Scene L={L} />,
  music: "space",
  sfx: [
    { at: F.wasnt, name: "thud", volume: 0.25 },
    { at: F.hubble, name: "whoosh", volume: 0.2 },
    { at: F.spotted, name: "sparkle", volume: 0.25 },
    { at: F.wake, name: "whoosh", volume: 0.18 },
    { at: F.november, name: "pop", volume: 0.25 },
  ],
};
