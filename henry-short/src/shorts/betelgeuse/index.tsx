import React from "react";
import {
  Img,
  OffthreadVideo,
  Sequence,
  staticFile,
  useCurrentFrame,
} from "remotion";
import { makeEdit } from "../../edit";
import { SANS, SERIF } from "../../fonts";
import type { Layout } from "../../layout";
import alignment from "../../generated/betelgeuse.alignment.json";
import { Starfield } from "../../scenes/space";
import type { Short } from "../types";
import { ease, ramp } from "../altar-stone/shots";
import {
  ThreeBurst,
  ThreeNova,
  ThreeOrbit,
  ThreeScale,
  ThreeStar,
  sunOnScreen,
} from "./three";

// Betelgeuse: 28 shots joined by short dissolves, each moving all the time. The star is 3D
// (tools/blender/betelgeuse_world.py → public/3d/betelgeuse-*.mp4); the proof moments are real ESO VLT
// photos (public/img/betelgeuse-eso*.jpg, CC BY 4.0, credit burned in while each shows); text and
// diagram beats are drawn. It opens on the surface and the last shot dives back toward it, so it loops.
//
// Layout: in 9:16 everything sits on the frame's centre line and inside the band every feed shows,
// clear of YouTube's top bar, right-hand buttons and bottom title: output x 150-930 (symmetric about
// the centre), y 200-1440; stage x 640-1280, y -46-970. Words are sized to fit that width.
//
// VO: Kokoro (`npm run tts -- betelgeuse --speed 1.1 --trim 0.18`) from script/betelgeuse.txt,
// fact-checked in factcheck/betelgeuse.json. On-screen claims: review/betelgeuse.a6.md. Rules from the
// SOURCES block: the dust covers part of the star, in its southern half (NASA20, M21); no distance is
// one number (claim 9); both supernova flashes are labelled imagined; the companion, its orbit and
// the light curve are schematic. No burned-in captions (GUARDRAILS E5).
const edit = makeEdit({ alignment });

const at = edit.at;
const F = {
  night: at("night"),
  fade: at("fade"),
  feb: at("by"),
  lost: at("lost"),
  thirds: at("two-thirds"),
  people: at("people"),
  explode: at("explode"),
  wasnt: at("wasn't"),
  size: at("betelgeuse", 1),
  four: at("four"),
  hubble: at("hubble"),
  burst: at("burst"),
  out: at("out"),
  dust: at("dust"),
  blocked: at("blocked"),
  april: at("by", 1),
  normal: at("normal"),
  dimming: at("dimming"),
  far: at("betelgeuse", 2),
  hundreds: at("hundreds"),
  but: at("but"),
  slow: at("slow"),
  six: at("six"),
  century: at("for"),
  companion: at("companion"),
  y2024: at("2024"),
  glimpse: at("glimpse"),
  hugging: at("hugging"),
  named: at("named"),
  bracelet: at("bracelet"),
  y2026: at("2026"),
  wake: at("wake"),
  orbits: at("orbits"),
  like: at("like"),
  finally: at("finally"),
  july: at("july"),
  three: at("three"),
  soWill: at("will"),
  yes: at("yes"),
  study: at("but", 1),
  thousand: at("thousand"),
  when: at("when"),
  harm: at("harm"),
  scopes: at("telescopes", 1),
  november: at("november"),
  find: at("what", 1), // "What will they find?" (the first "what" is in the ESO line)
  end: edit.duration,
};

const INK = "#f6efe6";
const DIM = "#b3a89a";
const GOLD = "#f1c74f";
const RED = "#ff6a3d";
const BLUE = "#9cc7ff";
const GREEN = "#8fe0a0";
const SHADOW = "0 3px 14px rgba(0,0,0,0.95), 0 0 30px rgba(0,0,0,0.75)";

const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
const v = (L: Layout, a: number, b: number) => (L.vertical ? a : b);
// The visual centre: the frame's own centre in both formats (off-centre reads as a mistake).
const CX = 960;
const CY = 400;
const MID = 577; // the vertical middle of the 9:16 frame, where the 3D clips put their subject
const TOP = (L: Layout) => v(L, 10, 40); // the first line of text, under YouTube's top bar
const BOT = (L: Layout) => v(L, 820, 830); // the last big word, above YouTube's bottom title

// ---------------------------------------------------------------- shared pieces

const Fill: React.FC<{ c: string; o?: number }> = ({ c, o = 1 }) => (
  <div
    style={{
      position: "absolute",
      left: -700,
      top: -800,
      width: 3320,
      height: 2800,
      background: c,
      opacity: o,
    }}
  />
);

const FRAME = (L: Layout) =>
  L.vertical
    ? { x: 517.4, y: -209.9, w: 885.2, h: 1573.8 }
    : { x: 0, y: 0, w: 1920, h: 1080 };

// A rendered 3D clip. 9:16: a box a little larger than the frame, shifted so the subject sits at the
// safe-zone centre. 16:9: a centred 9:16 column over a blurred, darkened copy.
const CLIP_LEN: Record<string, number> = {
  surface: 150,
  hero: 240,
  dusty: 150,
  burst: 210, // long enough that shots 7 and 8 play it at full speed: no repeated frames
  scale: 180,
  orbit: 210,
  nova: 150,
  chase: 150,
  away: 150,
};
const Clip: React.FC<{
  name: string;
  L: Layout;
  len: number;
  from?: number;
  filter?: string;
  rate?: number;
}> = ({
  name,
  L,
  len,
  from = 0,
  filter = "saturate(1.12) contrast(1.06)",
  rate: fixed,
}) => {
  const rate =
    fixed ?? Math.min(1, (CLIP_LEN[name] - from - 2) / Math.max(1, len)); // stretch, never run past the end
  const src = staticFile(`3d/betelgeuse-${name}.mp4`);
  const B = L.vertical
    ? { x: 517.4 - 60, y: -209.9 - 30, w: 1005.2, h: 1633.8 }
    : { x: 960 - 303.75, y: 0, w: 607.5, h: 1080 };
  return (
    <>
      {L.vertical ? null : (
        <OffthreadVideo
          muted
          src={src}
          startFrom={from}
          playbackRate={rate}
          style={{
            position: "absolute",
            left: 0,
            top: -420,
            width: 1920,
            height: 1920,
            objectFit: "cover",
            filter: "blur(40px) brightness(0.45)",
          }}
        />
      )}
      <OffthreadVideo
        muted
        src={src}
        startFrom={from}
        playbackRate={rate}
        style={{
          position: "absolute",
          left: B.x,
          top: B.y,
          width: B.w,
          height: B.h,
          objectFit: "cover",
          filter,
        }}
      />
    </>
  );
};

// A ring on the Sun in the scale shot, placed from the same camera the 3D scene uses.
const SunMark: React.FC<{ k: number; L: Layout }> = ({ k, L }) => {
  const { x, y, r } = sunOnScreen(k, FRAME(L));
  const o = 1 - ramp(r, 40, 80); // the ring comes in once the Sun stops filling the view
  if (o <= 0) return null;
  const ring = Math.max(r + 16, 30);
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: x - ring,
          top: y - ring,
          width: 2 * ring,
          height: 2 * ring,
          borderRadius: "50%",
          border: `4px solid ${GOLD}`,
          boxShadow:
            "0 0 18px rgba(241,199,79,0.8), inset 0 0 12px rgba(241,199,79,0.5)",
          opacity: o,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: x + ring + 18,
          top: y,
          translate: "0 -50%",
          fontFamily: SANS,
          fontWeight: 700,
          fontSize: 26,
          lineHeight: 1.25,
          letterSpacing: "0.1em",
          textTransform: "uppercase",
          color: GOLD,
          opacity: o,
          textShadow: SHADOW,
          whiteSpace: "pre",
        }}
      >
        {r < 1.5 ? "the Sun\ntoo small\nto see" : "the Sun"}
      </div>
    </>
  );
};

// A real photo: image pixel (fx, fy) lands at (CX, ty), at s stage px per image px. Black around it.
const Photo: React.FC<{
  src: string;
  L: Layout;
  iw: number;
  ih: number;
  fx: number;
  fy: number;
  ty: number;
  s: number;
  /** Show only a soft disc this many image px around (fx, fy): keeps a panel's frame and label out. */
  round?: number;
}> = ({ src, L, iw, ih, fx, fy, ty, s, round }) => {
  const R = FRAME(L);
  return (
    <div
      style={{
        position: "absolute",
        left: R.x,
        top: R.y,
        width: R.w,
        height: R.h,
        overflow: "hidden",
        background: "#000",
      }}
    >
      <Img
        src={staticFile(src)}
        style={{
          position: "absolute",
          left: CX - R.x - fx * s,
          top: ty - R.y - fy * s,
          width: iw * s,
          height: ih * s,
          // A picture shorter than the 9:16 frame fades into the black instead of ending on a hard line.
          maskImage: round
            ? `radial-gradient(circle ${round * s}px at ${fx * s}px ${fy * s}px, #000 55%, transparent)`
            : "linear-gradient(transparent, #000 6%, #000 94%, transparent)",
        }}
      />
    </div>
  );
};

// Burned-in credit, as ESO's CC BY 4.0 terms ask, low in the safe zone.
const Credit: React.FC<{ L: Layout; text: string }> = ({ L, text }) => (
  <div
    style={{
      position: "absolute",
      left: CX,
      top: v(L, 925, 1040),
      translate: "-50% 0",
      fontFamily: SERIF,
      fontStyle: "italic",
      fontSize: v(L, 22, 20),
      color: "#e8e0d4",
      opacity: 0.92,
      textShadow: SHADOW,
      whiteSpace: "nowrap",
    }}
  >
    {text}
  </div>
);

const Slam: React.FC<{
  t: number;
  x: number;
  y: number;
  size: number;
  color?: string;
  children: React.ReactNode;
  sub?: string;
}> = ({ t, x, y, size, color = INK, children, sub }) => {
  if (t < 0) return null;
  const k = Math.min(1, t / 6);
  const s =
    t < 6
      ? lerp(1.3, 0.97, ease(k))
      : lerp(0.97, 1, ease(Math.min(1, (t - 6) / 5)));
  return (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% -50%",
        scale: String(s),
        opacity: Math.min(1, t / 3),
        textAlign: "center",
        whiteSpace: "pre",
      }}
    >
      <div
        style={{
          fontFamily: SANS,
          fontWeight: 900,
          fontSize: size,
          lineHeight: 1.02,
          letterSpacing: "0.02em",
          textTransform: "uppercase",
          color,
          textShadow: SHADOW,
        }}
      >
        {children}
      </div>
      {sub ? (
        <div
          style={{
            fontFamily: SANS,
            fontWeight: 600,
            fontSize: Math.max(30, size * 0.36),
            lineHeight: 1.2,
            color: "#e6dccd",
            marginTop: 12,
            textShadow: SHADOW,
          }}
        >
          {sub}
        </div>
      ) : null}
    </div>
  );
};

const Tag: React.FC<{
  x: number;
  y: number;
  text: string;
  o?: number;
  color?: string;
  size?: number;
}> = ({ x, y, text, o = 1, color = DIM, size = 26 }) =>
  o <= 0 ? null : (
    <div
      style={{
        position: "absolute",
        left: x,
        top: y,
        translate: "-50% 0",
        textAlign: "center",
        fontFamily: SANS,
        fontWeight: 700,
        fontSize: size,
        lineHeight: 1.3,
        letterSpacing: "0.1em",
        textTransform: "uppercase",
        color,
        opacity: o,
        textShadow: SHADOW,
        whiteSpace: "pre",
      }}
    >
      {text}
    </div>
  );

const Meter: React.FC<{
  x: number;
  y: number;
  w: number;
  v: number;
  label: string;
}> = ({ x, y, w, v: val, label }) => (
  <div style={{ position: "absolute", left: x - w / 2, top: y, width: w }}>
    <div
      style={{
        fontFamily: SANS,
        fontWeight: 800,
        fontSize: 22,
        letterSpacing: "0.12em",
        color: DIM,
        textShadow: SHADOW,
        marginBottom: 10,
        whiteSpace: "nowrap",
      }}
    >
      {label}
    </div>
    <div
      style={{
        height: 28,
        borderRadius: 14,
        background: "rgba(40,30,40,0.9)",
        overflow: "hidden",
        boxShadow: "0 0 0 2px rgba(255,255,255,0.08)",
      }}
    >
      <div
        style={{
          width: `${val * 100}%`,
          height: "100%",
          background: "linear-gradient(90deg, #d2461f, #ffb36b)",
        }}
      />
    </div>
  </div>
);

// Orion as a star chart, from catalogue positions (J2000 RA in hours, Dec in degrees) and V magnitudes.
const ORION = [
  { n: "Betelgeuse", ra: 5.919, dec: 7.41, m: 0.5 },
  { n: "Rigel", ra: 5.242, dec: -8.2, m: 0.13 },
  { n: "Bellatrix", ra: 5.419, dec: 6.35, m: 1.64 },
  { n: "Saiph", ra: 5.796, dec: -9.67, m: 2.06 },
  { n: "Alnitak", ra: 5.679, dec: -1.94, m: 1.77 },
  { n: "Alnilam", ra: 5.604, dec: -1.2, m: 1.69 },
  { n: "Mintaka", ra: 5.533, dec: -0.3, m: 2.23 },
  { n: "Meissa", ra: 5.585, dec: 9.93, m: 3.39 },
];
const ORION_LINES = [
  [0, 2],
  [0, 4],
  [2, 6],
  [4, 5],
  [5, 6],
  [4, 3],
  [6, 1],
  [0, 7],
  [2, 7],
];

// VLT images of the star itself: sizes and where things sit in them (image pixels).
const BEFORE = {
  src: "img/betelgeuse-eso2003c.jpg",
  iw: 1640,
  ih: 820,
  jan: [410, 392],
  dec: [1225, 386],
  r: 260,
}; // the star in each panel; r keeps ESO's frames and date labels out
const EPOCHS = {
  src: "img/betelgeuse-eso2109a.jpg",
  iw: 1866,
  ih: 878,
  months: ["Jan 2019", "Dec 2019", "Jan 2020", "Mar 2020"],
  stars: [228, 705, 1172, 1632], // the star's x in each panel
  sy: 355,
  r: 200,
};
// The real 2024 glimpse: Gemini North/'Alopeke, 9 Dec 2024 (NOIRLab noirlab2523c, CC BY 4.0).
const GEM = {
  src: "img/betelgeuse-noirlab2523c.jpg",
  iw: 1080,
  ih: 1080,
  bet: [536, 540], // Betelgeuse (orange)
  comp: [428, 594], // the companion (blue)
  mid: [482, 567],
};
const GEM_CREDIT =
  "International Gemini Observatory/NOIRLab/NSF/AURA/M. Zamani (cropped)";
const ESO_CREDIT = "ESO/M. Montargès et al. (cropped, edges faded)";

// ---------------------------------------------------------------- the shots

type Shot = {
  at: number;
  render: (t: number, len: number, L: Layout) => React.ReactNode;
  /** No push on the cut and no creep: for a pair of shots that play one clip straight through. */
  steady?: boolean;
};

const SHOTS: Shot[] = [
  // 1. Hook, mid-action: skimming the boiling surface (3D).
  {
    at: 0,
    render: (t, len, L) => (
      <>
        <ThreeStar
          L={L}
          t={t}
          box={FRAME(L)}
          fill={lerp(0.62, 0.8, ease(ramp(t, 0, len)))}
        />
        <Slam t={t - 14} x={CX} y={v(L, 130, 140)} size={110} color={GOLD}>
          2019
        </Slam>
      </>
    ),
  },
  // 2. Where it is: Orion as a star chart (catalogue positions), Betelgeuse ringed, a slow push in.
  {
    at: F.night,
    render: (t, len, L) => {
      const z = lerp(1, 1.12, ease(ramp(t, 0, len)));
      const k = v(L, 45, 40) * z; // stage px per degree
      const at = (ra: number, dec: number) => ({
        x: CX - (ra - 5.6) * 15 * Math.cos((dec * Math.PI) / 180) * k,
        y: v(L, 560, 520) - dec * k, // low enough that Betelgeuse clears the title
      });
      const pts = ORION.map((o) => ({ ...o, ...at(o.ra, o.dec) }));
      const b = pts[0];
      const pulse = 0.5 + 0.5 * Math.sin(t / 6);
      return (
        <>
          <Fill c="#03040a" />
          <Starfield drift={0.03} />
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
            }}
          >
            {ORION_LINES.map(([a, c], i) => (
              <line
                key={i}
                x1={pts[a].x}
                y1={pts[a].y}
                x2={pts[c].x}
                y2={pts[c].y}
                stroke="#9cc7ff"
                strokeWidth={2}
                opacity={0.28 * ramp(t, 4, 16)}
              />
            ))}
          </svg>
          {pts.map((o, i) => {
            const r = Math.max(3, 11 - 2.6 * o.m);
            const c = i === 0 ? "255,150,80" : "210,225,255";
            return (
              <div
                key={o.n}
                style={{
                  position: "absolute",
                  left: o.x - r * 4,
                  top: o.y - r * 4,
                  width: r * 8,
                  height: r * 8,
                  borderRadius: "50%",
                  background: `radial-gradient(circle, rgba(255,255,255,1) 0%, rgba(${c},0.95) 12%, rgba(${c},0.25) 30%, transparent 60%)`,
                }}
              />
            );
          })}
          <div
            style={{
              position: "absolute",
              left: b.x - 46,
              top: b.y - 46,
              width: 92,
              height: 92,
              borderRadius: "50%",
              border: `4px solid ${GOLD}`,
              boxShadow: `0 0 ${10 + 14 * pulse}px rgba(241,199,79,0.8)`,
              opacity: ramp(t, 8, 16),
            }}
          />
          <Tag
            x={b.x}
            y={b.y + 56}
            text="Betelgeuse"
            color="#ffb36b"
            size={28}
            o={ramp(t, 10, 18)}
          />
          <Tag
            x={CX}
            y={TOP(L)}
            text={"The constellation Orion\nstar chart"}
            color={DIM}
            size={24}
          />
        </>
      );
    },
  },
  // 3. The real thing: VLT images of the star in Jan 2019, then Dec 2019. "⅔" slams in.
  {
    at: F.feb,
    render: (t, len, L) => {
      const dec = t >= F.lost - F.feb;
      const [fx, fy] = dec ? BEFORE.dec : BEFORE.jan;
      const b = 1 - 0.7 * ease(ramp(t, 0, F.thirds - F.feb + 14));
      return (
        <>
          <Photo
            src={BEFORE.src}
            L={L}
            iw={BEFORE.iw}
            ih={BEFORE.ih}
            fx={fx}
            fy={fy}
            ty={v(L, 450, 430)}
            s={lerp(1.36, 1.44, t / len)}
            round={BEFORE.r}
          />
          <Tag
            x={CX}
            y={TOP(L)}
            text={"VLT image · " + (dec ? "Dec 2019" : "Jan 2019")}
            color={GOLD}
            size={26}
          />
          <Slam
            t={t - (F.thirds - F.feb)}
            x={CX}
            y={v(L, 150, 180)}
            size={100}
            color={GOLD}
            sub="of its light, gone"
          >
            ⅔
          </Slam>
          <Meter
            x={CX}
            y={v(L, 790, 830)}
            w={v(L, 640, 560)}
            v={b}
            label="BRIGHTNESS · OCT 2019 → FEB 2020"
          />
          <Credit L={L} text={ESO_CREDIT} />
        </>
      );
    },
  },
  // 4. What people imagined: the 3D star, then a flash. Labelled "imagined".
  {
    at: F.people,
    render: (t, len, L) => {
      const k = F.explode - F.people;
      const y = v(L, MID, 540);
      return (
        <>
          <ThreeNova L={L} t={t - k} box={FRAME(L)} />
          <Slam t={t - k - 4} x={CX} y={y} size={v(L, 84, 140)} color={GOLD}>
            Supernova?
          </Slam>
          <Tag x={CX} y={TOP(L)} text="what people imagined" size={24} />
        </>
      );
    },
  },
  // 5. "It wasn't." Struck out, on black.
  {
    at: F.wasnt,
    render: (t, len, L) => (
      <>
        <Fill c="#000" />
        <Slam t={20} x={CX} y={CY} size={v(L, 76, 140)} color={DIM}>
          Supernova?
        </Slam>
        <svg
          width={1920}
          height={1080}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
        >
          <line
            x1={CX - v(L, 290, 420)}
            y1={CY + 40}
            x2={CX - v(L, 290, 420) + v(L, 580, 840) * ease(ramp(t, 2, 8))}
            y2={CY + 40 - 80 * ease(ramp(t, 2, 8))}
            stroke={RED}
            strokeWidth={20}
            strokeLinecap="round"
          />
        </svg>
      </>
    ),
  },
  // 6. Scale (3D): from the Sun filling the frame out to Betelgeuse, the Sun at 1/750 of its radius.
  {
    at: F.size,
    render: (t, len, L) => (
      <>
        <ThreeScale
          L={L}
          t={t}
          k={ramp(t, len * 0.06, len * 0.86)}
          box={FRAME(L)}
        />
        <SunMark k={ramp(t, len * 0.06, len * 0.86)} L={L} />
        <Tag
          x={CX}
          y={TOP(L)}
          text={
            t < len * 0.3 ? "The Sun" : "Sun and Betelgeuse\ndrawn to scale"
          }
          color={GOLD}
          size={26}
        />
        <Slam
          t={t - (F.four - F.size)}
          x={CX}
          y={BOT(L)}
          size={v(L, 64, 72)}
          color={INK}
          sub="Suns could fit inside"
        >
          400,000,000+
        </Slam>
      </>
    ),
  },
  // 7. Hubble sees hot gas burst off the limb (3D).
  {
    at: F.hubble,
    steady: true,
    render: (t, len, L) => (
      <>
        <ThreeBurst L={L} t={t} box={FRAME(L)} />
        <Tag
          x={CX}
          y={TOP(L)}
          text="Hubble · Sept–Nov 2019"
          color={GOLD}
          size={26}
        />
        <Slam
          t={t - (F.burst - F.hubble)}
          x={CX}
          y={BOT(L)}
          size={86}
          color={GOLD}
        >
          Hot gas
        </Slam>
      </>
    ),
  },
  // 8. Out in space it cools and darkens into dust: the same take as shot 7, carried on.
  {
    at: F.out,
    steady: true,
    render: (t, len, L) => (
      <>
        <ThreeBurst L={L} t={t + (F.out - F.hubble)} box={FRAME(L)} />
        <Slam t={t - (F.dust - F.out)} x={CX} y={BOT(L)} size={100} color={INK}>
          Dust
        </Slam>
      </>
    ),
  },
  // 9. The dust over the southern part of the star (3D), the brightness down.
  {
    at: F.blocked,
    render: (t, len, L) => (
      <>
        <ThreeStar
          L={L}
          t={t}
          fill={0.78}
          box={FRAME(L)}
          dust={ease(ramp(t, 0, len * 0.6))}
        />
        <Tag
          x={CX}
          y={TOP(L)}
          text={"Dust cloud\nblocked ~¼ of the star"}
          color={INK}
          size={26}
        />
        <Meter
          x={CX}
          y={v(L, 100, 120)}
          w={v(L, 640, 560)}
          v={lerp(1, 0.3, ease(ramp(t, 0, len * 0.6)))} // the dust most likely caused the whole dimming (NASA20)
          label="BRIGHTNESS"
        />
      </>
    ),
  },
  // 10. The real sequence: VLT images Jan 2019, Dec 2019, Jan 2020, Mar 2020; then "Apr 2020 · normal".
  {
    at: F.april,
    render: (t, len, L) => {
      const i = Math.min(4, Math.floor(ramp(t, 0, len) * 5));
      return (
        <>
          <Photo
            src={EPOCHS.src}
            L={L}
            iw={EPOCHS.iw}
            ih={EPOCHS.ih}
            fx={EPOCHS.stars[Math.min(i, 3)]}
            fy={EPOCHS.sy}
            ty={v(L, 470, 460)}
            s={v(L, 1.9, 1.6)}
            round={EPOCHS.r}
          />
          {/* April: the 3D star fades up over the March image instead of cutting in. */}
          {i === 4 ? (
            <div
              style={{
                opacity: ramp(
                  t,
                  Math.ceil((len * 4) / 5),
                  Math.ceil((len * 4) / 5) + 10,
                ),
              }}
            >
              <ThreeStar L={L} t={t + 120} fill={0.72} box={FRAME(L)} />
            </div>
          ) : null}
          <Slam
            key={i}
            t={(t % Math.max(1, len / 5)) + 6}
            x={CX}
            y={v(L, 70, 90)}
            size={64}
            color={i === 4 ? GREEN : INK}
          >
            {i < 4 ? EPOCHS.months[i] : "Apr 2020"}
          </Slam>
          {i === 4 ? (
            <Tag
              x={CX}
              y={v(L, 120, 140)}
              text="back to normal"
              color={GREEN}
              size={28}
            />
          ) : (
            <Credit L={L} text={ESO_CREDIT} />
          )}
        </>
      );
    },
  },
  // 11. When it really happened: a timeline from the star (~1300-1500) down to Earth (2019), a pulse of
  // its light travelling between them for 530 to 725 years.
  {
    at: F.dimming,
    render: (t, len, L) => {
      const x = CX - v(L, 230, 400);
      const y0 = v(L, 190, 240);
      const y1 = v(L, 790, 800);
      const k = ease(ramp(t, 8, len * 0.8));
      const py = lerp(y0, y1, k);
      const label = (
        y: number,
        big: string,
        small: string,
        color: string,
        o = 1,
      ) => (
        <div
          style={{
            position: "absolute",
            left: x + 60,
            top: y,
            translate: "0 -50%",
            opacity: o,
            textShadow: SHADOW,
            whiteSpace: "pre",
          }}
        >
          <div
            style={{
              fontFamily: SANS,
              fontWeight: 900,
              fontSize: 64,
              lineHeight: 1,
              color,
            }}
          >
            {big}
          </div>
          <div
            style={{
              fontFamily: SANS,
              fontWeight: 600,
              fontSize: 30,
              lineHeight: 1.2,
              color: "#e6dccd",
              marginTop: 8,
            }}
          >
            {small}
          </div>
        </div>
      );
      return (
        <>
          <Fill c="#05040b" />
          <Starfield drift={0.05} />
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
            }}
          >
            <line
              x1={x}
              y1={y0}
              x2={x}
              y2={y1}
              stroke="#5a4a3a"
              strokeWidth={6}
              strokeDasharray="4 14"
              strokeLinecap="round"
            />
            <line
              x1={x}
              y1={y0}
              x2={x}
              y2={py}
              stroke={GOLD}
              strokeWidth={6}
              strokeLinecap="round"
              style={{ filter: "drop-shadow(0 0 8px rgba(241,199,79,0.9))" }}
            />
            <circle cx={x} cy={y0} r={26} fill="#ff9a4a" />
            <circle cx={x} cy={y1} r={22} fill="#5aa2ff" />
            <circle
              cx={x}
              cy={py}
              r={12}
              fill="#fff6d6"
              opacity={k > 0 && k < 1 ? 1 : 0}
              style={{ filter: "drop-shadow(0 0 12px #fff)" }}
            />
          </svg>
          {label(y0, "~1300–1500", "it dimmed\n(at the star)", GOLD)}
          {label(
            y1,
            "2019",
            "we saw it dim\n(on Earth)",
            INK,
            ramp(t, len * 0.8 - 6, len * 0.8 + 4),
          )}
          {label(
            (y0 + y1) / 2,
            "",
            "its light took\n530 to 725 years\nto get here",
            INK,
            ramp(t, 10, 20),
          )}
        </>
      );
    },
  },
  // 12. Following its light: flying back from the star through streaking stars (3D).
  {
    at: F.far,
    render: (t, len, L) => (
      <>
        <Clip name="away" L={L} len={len} />
        <Tag
          x={CX}
          y={TOP(L)}
          text={"following its light\ntoward Earth"}
          color={GOLD}
          size={26}
        />
        <Slam
          t={t - (F.hundreds - F.far)}
          x={CX}
          y={BOT(L)}
          size={v(L, 52, 72)}
          color={INK}
          sub="estimates: 530 to 725 light-years"
        >
          Hundreds of years
        </Slam>
      </>
    ),
  },
  // 13. Pattern interrupt: mystery #2.
  {
    at: F.but,
    render: (t, len, L) => (
      <>
        <Fill c="#0b0714" />
        <div style={{ filter: "blur(8px) brightness(0.35)" }}>
          <ThreeOrbit L={L} t={t} box={FRAME(L)} />
        </div>
        <Slam
          t={t}
          x={CX}
          y={CY - 40}
          size={v(L, 110, 150)}
          color={GOLD}
          sub="the star had a second one"
        >
          {"Mystery\n#2"}
        </Slam>
      </>
    ),
  },
  // 14. The slow cycle: a glowing curve drawn under the 3D star, which brightens and dims with the pen.
  {
    at: F.slow,
    render: (t, len, L) => {
      const w = v(L, 640, 1200);
      const x0 = CX - w / 2;
      const y0 = v(L, 790, 860);
      const wave = (u: number) =>
        70 * Math.sin(u * 2 * Math.PI * 2.5) +
        12 * Math.sin(u * 2 * Math.PI * 22);
      const path = Array.from({ length: 160 }, (_, i) => {
        const u = i / 159;
        return `${i ? "L" : "M"}${(x0 + w * u).toFixed(1)},${(y0 + wave(u)).toFixed(1)}`;
      }).join(" ");
      const pen = ease(ramp(t, 0, len * 0.7));
      const per = w / 2.5;
      const o = ramp(t, F.six - F.slow - 4, F.six - F.slow + 6);
      const glow = "drop-shadow(0 0 10px rgba(255,170,90,0.9))";
      return (
        <>
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: 1920,
              height: 1080,
              scale: String(v(L, 0.72, 0.6)),
              transformOrigin: `${CX}px ${MID}px`,
              translate: `0 ${v(L, 400, 380) - MID}px`,
              maskImage: `radial-gradient(circle 560px at ${CX}px ${MID}px, #000 70%, transparent)`,
            }}
          >
            <div
              style={{
                filter: `brightness(${(0.85 - (0.3 * wave(pen)) / 82).toFixed(3)})`,
              }}
            >
              <ThreeStar L={L} t={t} fill={0.75} box={FRAME(L)} />
            </div>
          </div>
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
              filter: glow,
            }}
          >
            <path
              d={path}
              fill="none"
              stroke="#ffb36b"
              strokeWidth={7}
              strokeLinecap="round"
              strokeDasharray={5000}
              strokeDashoffset={5000 * (1 - pen)}
            />
            <circle
              cx={x0 + w * pen}
              cy={y0 + wave(pen)}
              r={12}
              fill="#fff2d6"
            />
            <line
              x1={x0 + per * 0.6}
              y1={y0 + 110}
              x2={x0 + per * 1.6}
              y2={y0 + 110}
              stroke={GOLD}
              strokeWidth={6}
              strokeLinecap="round"
              opacity={o}
            />
          </svg>
          <Tag
            x={x0 + per * 1.1}
            y={y0 + 124}
            text="~6 years"
            color={GOLD}
            size={30}
            o={o}
          />
          <Tag
            x={CX}
            y={TOP(L)}
            text="brightness · schematic"
            color={DIM}
            size={24}
          />
        </>
      );
    },
  },
  // 15. Old suspicion: the 3D star, a faint unconfirmed glow on a dashed orbit, and a "?".
  {
    at: F.century,
    render: (t, len, L) => (
      <>
        <ThreeOrbit L={L} t={t} box={FRAME(L)} ghost />
        <Slam t={t - 6} x={CX} y={v(L, 160, 200)} size={120} color={INK}>
          ?
        </Slam>
        <Slam
          t={t - (F.companion - F.century)}
          x={CX}
          y={BOT(L)}
          size={60}
          color={INK}
          sub="suspected for about a century"
        >
          {"A hidden\ncompanion?"}
        </Slam>
      </>
    ),
  },
  // 16. The real 2024 image: Gemini North, 9 Dec 2024 (NOIRLab), pushing in on the pair.
  {
    at: F.y2024,
    render: (t, len, L) => (
      <>
        <Photo
          src={GEM.src}
          L={L}
          iw={GEM.iw}
          ih={GEM.ih}
          fx={GEM.mid[0]}
          fy={GEM.mid[1]}
          ty={520}
          s={lerp(v(L, 0.85, 1.0), v(L, 2.4, 2.0), ease(ramp(t, 0, len)))}
        />
        <Tag
          x={CX}
          y={TOP(L)}
          text={"Real image · Gemini North telescope\n9 Dec 2024"}
          color={GOLD}
          size={26}
        />
        <Credit L={L} text={GEM_CREDIT} />
      </>
    ),
  },
  // 17. The same image, close: the faint blue star beside the giant, "likely".
  {
    at: F.glimpse,
    render: (t, len, L) => {
      const sc = lerp(v(L, 2.4, 2.0), v(L, 2.6, 2.2), ease(ramp(t, 0, len)));
      const at = (p: number[]) => ({
        x: CX + (p[0] - GEM.mid[0]) * sc,
        y: 520 + (p[1] - GEM.mid[1]) * sc,
      });
      const b = at(GEM.bet);
      const c = at(GEM.comp);
      return (
        <>
          <Photo
            src={GEM.src}
            L={L}
            iw={GEM.iw}
            ih={GEM.ih}
            fx={GEM.mid[0]}
            fy={GEM.mid[1]}
            ty={520}
            s={sc}
          />
          <div
            style={{
              position: "absolute",
              left: c.x - 48,
              top: c.y - 48,
              width: 96,
              height: 96,
              borderRadius: "50%",
              border: `4px solid ${BLUE}`,
              boxShadow: "0 0 16px rgba(156,199,255,0.8)",
              opacity: ramp(t, 4, 10),
            }}
          />
          <Tag
            x={c.x}
            y={c.y + 62}
            text="Siwarha"
            color={BLUE}
            size={28}
            o={ramp(t, 6, 12)}
          />
          <Tag
            x={b.x + 30}
            y={b.y - 120}
            text="Betelgeuse"
            color="#ffb36b"
            size={28}
            o={ramp(t, 6, 12)}
          />
          <Slam
            t={t - 8}
            x={CX}
            y={v(L, 95, 110)}
            size={54}
            color={BLUE}
            sub="a likely glimpse"
          >
            A faint star?
          </Slam>
          <Credit L={L} text={GEM_CREDIT} />
        </>
      );
    },
  },
  // 18. Hugging the edge: the companion close to the 3D star (orbit clip).
  {
    at: F.hugging,
    render: (t, len, L) => (
      <>
        <ThreeOrbit L={L} t={t} box={FRAME(L)} />
        <Tag
          x={CX}
          y={v(L, 830, 820)}
          text={"hugging the edge\nof the giant"}
          color={BLUE}
          size={26}
        />
      </>
    ),
  },
  // 19. The name, in big type: SIWARHA, "her bracelet", over the orbit.
  {
    at: F.named,
    render: (t, len, L) => (
      <>
        <div style={{ filter: "brightness(0.55)" }}>
          <ThreeOrbit L={L} t={t + (F.named - F.hugging)} box={FRAME(L)} />
        </div>
        <Slam t={t - 6} x={CX} y={300} size={v(L, 110, 150)} color={BLUE}>
          Siwarha
        </Slam>
        <Slam
          t={t - (F.bracelet - F.named) + 4}
          x={CX}
          y={v(L, 410, 420)}
          size={50}
          color={INK}
        >
          “her bracelet”
        </Slam>
      </>
    ),
  },
  // 20. The orbit and the wake behind it (3D). Reported 2026.
  {
    at: F.y2026,
    render: (t, len, L) => (
      <>
        <ThreeOrbit L={L} t={t + (F.y2026 - F.hugging)} box={FRAME(L)} />
        <Tag
          x={CX}
          y={TOP(L)}
          text={"Reported 2026\nHubble + ground telescopes"}
          color={DIM}
          size={24}
        />
        <Slam
          t={t - (F.wake - F.y2026)}
          x={CX}
          y={BOT(L)}
          size={86}
          color="#ff9b84"
          sub={"a trail of dense gas\nbehind it"}
        >
          Its wake
        </Slam>
      </>
    ),
  },
  // 21. Riding along: the companion ploughing through the giant's glowing outer atmosphere (3D).
  {
    at: F.orbits,
    render: (t, len, L) => (
      <>
        <ThreeOrbit
          L={L}
          t={t + (F.orbits - F.hugging)}
          box={FRAME(L)}
          view="low"
        />
        <Tag
          x={CX}
          y={TOP(L)}
          text={"inside the giant's\nouter atmosphere"}
          color={INK}
          size={26}
        />
        <Tag x={CX} y={BOT(L)} text="Siwarha" color={BLUE} size={34} />
      </>
    ),
  },
  // 22. Like a boat through water: a real ship's wake (photo) over Siwarha's (3D).
  {
    at: F.like,
    render: (t, len, L) => {
      const pw = v(L, 840, 820);
      const ph = v(L, 470, 560);
      const top = v(L, 30, 240);
      const bot = v(L, 540, 240);
      const px = v(L, CX, CX - 440);
      const qx = v(L, CX, CX + 440);
      const panel = (x: number, y: number): React.CSSProperties => ({
        position: "absolute",
        left: x - pw / 2,
        top: y - ph / 2,
        width: pw,
        height: ph,
        borderRadius: 28,
        overflow: "hidden",
        boxShadow:
          "0 12px 40px rgba(0,0,0,0.7), 0 0 0 2px rgba(255,255,255,0.08)",
      });
      const drift = 1 + 0.05 * ease(ramp(t, 0, len));
      return (
        <>
          <Fill c="#04030a" />
          <div style={panel(px, top + ph / 2)}>
            <Img
              src={staticFile("img/betelgeuse-ship-wake.jpg")}
              style={{
                width: "100%",
                height: "100%",
                objectFit: "cover",
                objectPosition: "85% 50%",
                scale: String(drift),
              }}
            />
          </div>
          <div style={panel(qx, bot + ph / 2)}>
            <ThreeOrbit
              L={L}
              t={t + (F.like - F.hugging)}
              box={{ x: 0, y: 0, w: pw, h: ph }}
              view="low"
              fill={0.82}
            />
          </div>
          <Tag
            x={px}
            y={top + 18}
            text="a ship · water"
            color={INK}
            size={26}
          />
          <Tag
            x={qx}
            y={bot + 18}
            text="Siwarha · gas"
            color={BLUE}
            size={26}
          />
          <div
            style={{
              position: "absolute",
              left: px + pw / 2 - 16,
              top: top + ph - 36,
              translate: "-100% 0",
              fontFamily: SERIF,
              fontStyle: "italic",
              fontSize: 18,
              color: "#e8e0d4",
              textShadow: SHADOW,
            }}
          >
            Photo: Rhetos (CC0)
          </div>
        </>
      );
    },
  },
  // 23. Orbit and cycle together: one lap, one dip. The 3D star, the orbit and the curve are schematic.
  {
    at: F.finally,
    render: (t, len, L) => {
      const ph = (t / len) * 2 * Math.PI;
      const oy = v(L, 330, 400);
      const S = v(L, 0.42, 0.5);
      const ro = 330 * S * 1.9; // the orbit: 1.9 star radii, as in the 3D clip
      const comp = {
        x: CX + ro * Math.sin(ph),
        y: oy - 0.32 * ro * Math.cos(ph),
        front: Math.cos(ph) < 0,
      };
      const w = v(L, 640, 900);
      const cx = CX - w / 2;
      const cy = v(L, 760, 860);
      const curve = (u: number) => cy - 50 * Math.cos(u * 2 * Math.PI);
      const pts = Array.from(
        { length: 120 },
        (_, i) =>
          `${i ? "L" : "M"}${(cx + (w * i) / 119).toFixed(1)},${curve(i / 119).toFixed(1)}`,
      ).join(" ");
      const glow = (c: string) => `drop-shadow(0 0 10px ${c})`;
      const dot = <circle cx={comp.x} cy={comp.y} r={10} fill="#e6f0ff" />;
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
              filter: glow("rgba(156,199,255,0.9)"),
            }}
          >
            <ellipse
              cx={CX}
              cy={oy}
              rx={ro}
              ry={0.32 * ro}
              fill="none"
              stroke={BLUE}
              strokeWidth={3}
              strokeDasharray="8 12"
              opacity={0.6}
            />
            {comp.front ? null : dot}
          </svg>
          <div
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              width: 1920,
              height: 1080,
              scale: String(S),
              transformOrigin: `${CX}px ${MID}px`,
              translate: `0 ${oy - MID}px`,
              maskImage: `radial-gradient(circle 520px at ${CX}px ${MID}px, #000 70%, transparent)`,
            }}
          >
            <Clip name="hero" L={L} len={len} />
          </div>
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
              filter: glow("rgba(255,170,90,0.9)"),
            }}
          >
            {comp.front ? dot : null}
            <path
              d={pts}
              fill="none"
              stroke="#ffb36b"
              strokeWidth={6}
              strokeLinecap="round"
            />
            <circle
              cx={cx + (w * ph) / (2 * Math.PI)}
              cy={curve(ph / (2 * Math.PI))}
              r={12}
              fill={GOLD}
            />
          </svg>
          <Slam
            t={t - 4}
            x={CX}
            y={v(L, 40, 60)}
            size={44}
            color={GOLD}
            sub="schematic"
          >
            One lap ≈ one cycle?
          </Slam>
        </>
      );
    },
  },
  // 24. ESO's July 2026 image, told without it (it is unreadable at phone size): the 3D star and the
  // companion (illustration), about three times the Sun's mass.
  {
    at: F.july,
    render: (t, len, L) => (
      <>
        <ThreeOrbit L={L} t={t + 40} box={FRAME(L)} view="low" fill={0.9} />
        <Tag
          x={CX}
          y={TOP(L)}
          text={
            "ESO's “Very Large Telescope” · released July 2026\n(that is its real name)"
          }
          color={GOLD}
          size={24}
        />
        <Tag
          x={CX}
          y={TOP(L) + 78}
          text={"clearest image yet of\nSiwarha (most likely)"}
          color={INK}
          size={24}
          o={ramp(t, 6, 14)}
        />
        <Slam
          t={t - (F.three - F.july)}
          x={CX}
          y={BOT(L)}
          size={v(L, 72, 80)}
          color={GOLD}
          sub="the Sun's mass"
        >
          ~3×
        </Slam>
        <Tag
          x={CX}
          y={v(L, 905, 1000)}
          text="illustration"
          color={DIM}
          size={20}
        />
      </>
    ),
  },
  // 25. "Will it explode? One day, yes." The 3D star and the imagined flash, labelled.
  {
    at: F.soWill,
    render: (t, len, L) => {
      const k = F.yes - F.soWill;
      const y = v(L, MID, 540);
      return (
        <>
          <ThreeNova L={L} t={t - k + 6} box={FRAME(L)} />
          <Slam t={t - k + 2} x={CX} y={y} size={v(L, 110, 150)} color={GOLD}>
            One day
          </Slam>
          <Tag x={CX} y={TOP(L)} text="supernova · imagined" size={24} />
        </>
      );
    },
  },
  // 26. When? A quick counter roll up to ~100,000 years.
  {
    at: F.study,
    render: (t, len, L) => {
      const k = ease(
        ramp(t, F.thousand - F.study - 16, F.thousand - F.study + 8),
      ); // a quick roll, so no passing number reads as a claim
      const n = Math.round(lerp(0, 100000, k) / 1000) * 1000;
      return (
        <>
          <Fill c="#08060e" />
          <Clip
            name="hero"
            L={L}
            len={len}
            filter="blur(12px) brightness(0.3)"
          />
          <Starfield drift={0.05} />
          <Slam
            t={20}
            x={CX}
            y={CY - 40}
            size={v(L, 110, 150)}
            color={GOLD}
            sub={"one detailed study\nlead author, ANU 2020"}
          >
            {k > 0 ? `~${n.toLocaleString("en-US")}` : "When?"}
          </Slam>
          <Tag
            x={CX}
            y={CY + 150}
            text="years away"
            color={INK}
            size={36}
            o={k > 0 ? 1 : 0}
          />
        </>
      );
    },
  },
  // 27. Earth, safe: too far away to harm us. The real Earth (NASA, Apollo 17); Betelgeuse a point.
  {
    at: F.when,
    render: (t, len, L) => {
      const k = ease(ramp(t, 0, len));
      const r = lerp(v(L, 300, 260), v(L, 270, 235), k);
      const earth = { x: CX + v(L, 60, 300), y: v(L, 520, 560) };
      const bet = { x: CX - v(L, 250, 520), y: v(L, 110, 160) };
      return (
        <>
          <Fill c="#03040a" />
          <Starfield drift={0.03} />
          <Img
            src={staticFile("img/betelgeuse-earth.jpg")}
            style={{
              position: "absolute",
              left: earth.x - r * 1.06,
              top: earth.y - r * 1.06,
              width: r * 2.12,
              height: r * 2.12,
              rotate: `${-8 * k}deg`,
              maskImage:
                "radial-gradient(circle, #000 46.5%, transparent 47.5%)",
            }}
          />
          <svg
            width={1920}
            height={1080}
            style={{
              position: "absolute",
              left: 0,
              top: 0,
              overflow: "visible",
            }}
          >
            <line
              x1={bet.x + 20}
              y1={bet.y + 20}
              x2={earth.x - r * 0.62}
              y2={earth.y - r * 0.68}
              stroke={DIM}
              strokeWidth={3}
              strokeDasharray="8 12"
              opacity={0.7}
            />
          </svg>
          <div
            style={{
              position: "absolute",
              left: bet.x - 40,
              top: bet.y - 40,
              width: 80,
              height: 80,
              borderRadius: "50%",
              background:
                "radial-gradient(circle, #fff2d6 0%, #ffb36b 18%, rgba(255,120,60,0.35) 40%, transparent 70%)",
            }}
          />
          <Tag
            x={bet.x}
            y={bet.y + 40}
            text="Betelgeuse"
            color="#ffb36b"
            size={24}
          />
          <Slam t={t - 20} x={CX} y={BOT(L)} size={v(L, 52, 70)} color={GREEN}>
            Too far to harm us
          </Slam>
          <Credit L={L} text="Earth: NASA / Apollo 17" />
        </>
      );
    },
  },
  // 28. November 2027: Siwarha swings out to its farthest from the giant as seen from Earth (3D),
  // easiest to spot (NASA25); then the closing question.
  {
    at: F.scopes,
    render: (t, len, L) => (
      <>
        <ThreeOrbit
          L={L}
          t={t}
          box={FRAME(L)}
          view="low"
          angle={lerp(240, 180, ease(ramp(t, 0, len * 0.6)))}
        />
        {t < F.find - F.scopes ? (
          <Slam
            t={t - (F.november - F.scopes)}
            x={CX}
            y={v(L, 170, 160)}
            size={v(L, 64, 96)}
            color={GOLD}
            sub={"Siwarha at its farthest\nfrom the giant: easiest to spot"}
          >
            November 2027
          </Slam>
        ) : (
          <Slam
            t={t - (F.find - F.scopes)}
            x={CX}
            y={v(L, 170, 160)}
            size={v(L, 84, 110)}
            color={INK}
          >
            {"What will\nthey find?"}
          </Slam>
        )}
      </>
    ),
  },
];

const XF = 6; // frames of dissolve between shots

// One shot on its own timeline (so the clips inside play from their first frame), with the camera moves.
const ShotView: React.FC<{ i: number; f: number; L: Layout; o?: number }> = ({
  i,
  f,
  L,
  o = 1,
}) => {
  const shot = SHOTS[i];
  const t = f - shot.at;
  const len = (SHOTS[i + 1]?.at ?? F.end) - shot.at;
  // A gentle push on every cut and a slow creep after, small enough never to crop the safe zone.
  const punch = !shot.steady && t < 8 ? lerp(1.04, 1, ease(t / 8)) : 1;
  const creep = shot.steady ? 1 : 1 + 0.025 * Math.min(1, t / len);
  return (
    <Sequence from={shot.at} layout="none">
      <div
        style={{
          position: "absolute",
          left: 0,
          top: 0,
          width: 1920,
          height: 1080,
          opacity: o,
          scale: String(punch * creep),
          transformOrigin: `${CX}px ${v(L, MID, 540)}px`,
        }}
      >
        {shot.render(t, len, L)}
      </div>
    </Sequence>
  );
};

const Scene: React.FC<{ L: Layout }> = ({ L }) => {
  const f = useCurrentFrame();
  const i = Math.max(
    0,
    SHOTS.findIndex(
      (s, j) => f >= s.at && (j === SHOTS.length - 1 || f < SHOTS[j + 1].at),
    ),
  );
  const t = f - SHOTS[i].at;
  return (
    <>
      <div
        style={{
          position: "absolute",
          left: -700,
          top: -800,
          width: 3320,
          height: 2800,
          background: "#04030a",
        }}
      />
      <ShotView i={i} f={f} L={L} />
      {/* A short dissolve out of the previous shot: no hard flash, no jump in brightness. */}
      {i > 0 && t < XF ? (
        <ShotView i={i - 1} f={f} L={L} o={1 - ease(t / XF)} />
      ) : null}
      {/* A soft vignette over every shot, as a lens gives: pulls the eye to the middle. */}
      <div
        style={{
          position: "absolute",
          left: -700,
          top: -800,
          width: 3320,
          height: 2800,
          background: `radial-gradient(ellipse 800px 1300px at ${CX}px ${v(L, MID, 540)}px, transparent 65%, rgba(0,0,0,0.3) 100%)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: CX,
          translate: "-50% 0",
          top: v(L, 958, 1050),
          fontFamily: SERIF,
          fontStyle: "italic",
          fontSize: 18,
          color: DIM,
          opacity: 0.75,
          whiteSpace: "nowrap",
        }}
      >
        Illustration + ESO images
      </div>
    </>
  );
};

export const betelgeuse: Short = {
  slug: "betelgeuse",
  title: "Is Betelgeuse about to explode?",
  edit,
  looks: [{ id: "Space", Set: () => null, cast: () => [] }],
  props: (L) => <Scene L={L} />,
  music: "space",
  sfx: [
    { at: F.lost, name: "flick", volume: 0.25 },
    { at: F.thirds, name: "thud", volume: 0.3 },
    { at: F.explode, name: "rumble", volume: 0.35 },
    { at: F.wasnt, name: "flick", volume: 0.3 },
    { at: F.size, name: "whoosh", volume: 0.2 },
    { at: F.four, name: "thud", volume: 0.25 },
    { at: F.burst, name: "whoosh", volume: 0.22 },
    { at: F.dust, name: "thud", volume: 0.2 },
    { at: F.dimming, name: "flick", volume: 0.25 },
    { at: F.but, name: "thud", volume: 0.25 },
    { at: F.y2024, name: "whoosh", volume: 0.2 },
    { at: F.glimpse, name: "sparkle", volume: 0.25 },
    { at: F.named, name: "pop", volume: 0.3 },
    { at: F.wake, name: "whoosh", volume: 0.2 },
    { at: F.like, name: "flick", volume: 0.2 },
    { at: F.july, name: "whoosh", volume: 0.22 },
    { at: F.three, name: "thud", volume: 0.28 },
    { at: F.yes, name: "rumble", volume: 0.3 },
    { at: F.thousand, name: "tap", volume: 0.3 },
    { at: F.harm, name: "pop", volume: 0.25 },
    { at: F.november, name: "sparkle", volume: 0.3 },
  ],
};
