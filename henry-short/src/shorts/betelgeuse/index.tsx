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

// Betelgeuse: 28 shots joined by short dissolves, each moving all the time. The star is 3D
// (tools/blender/betelgeuse_world.py → public/3d/betelgeuse-*.mp4); the proof moments are real ESO VLT
// photos (public/img/betelgeuse-eso*.jpg, CC BY 4.0, credit burned in while each shows); text and
// diagram beats are drawn. It opens on the surface and the last shot dives back toward it, so it loops.
//
// Layout: in 9:16 everything that matters sits in the Shorts safe zone, clear of YouTube's top bar,
// right-hand buttons and bottom title (output x 48-930, y 200-1440; stage x 557-1280, y -46-970), so the
// visual centre is x 918, not 960. Words are sized to fit that width.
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
const rnd = (i: number, k = 1) => {
  const s = Math.sin(i * 127.1 * k + k * 3.7) * 43758.5453;
  return s - Math.floor(s);
};
const v = (L: Layout, a: number, b: number) => (L.vertical ? a : b);
// The visual centre: set per frame by Scene, so 9:16 is centred in the safe zone (x 918), 16:9 at 960.
let CX = 960;
const CY = 400;
const MID = 577; // the vertical middle of the 9:16 frame, where the 3D clips put their subject
const TOP = (L: Layout) => v(L, 10, 40); // the first line of text, under YouTube's top bar
const BOT = (L: Layout) => v(L, 820, 830); // the last big word, above YouTube's bottom title

// ---------------------------------------------------------------- the 2D star (shot 23 uses it)

const CELLS = Array.from({ length: 16 }, (_, i) => ({
  x: rnd(i, 1),
  y: rnd(i, 2),
  s: 0.16 + 0.16 * rnd(i, 3),
}));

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
        background: `radial-gradient(circle, rgba(255,150,80,${0.35 * (1 - dark)}) 30%, transparent 68%)`,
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
            left: (c.x + 0.03 * Math.sin(f / 30 + i)) * 2 * r - c.s * r,
            top: (c.y + 0.02 * Math.cos(f / 37 + i)) * 2 * r - c.s * r,
            width: c.s * 2 * r,
            height: c.s * 2 * r,
            borderRadius: "50%",
            background:
              i % 3
                ? "radial-gradient(circle, rgba(255,230,170,0.38), transparent 70%)"
                : "radial-gradient(circle, rgba(120,30,10,0.4), transparent 70%)",
          }}
        />
      ))}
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
  burst: 150,
  scale: 180,
  orbit: 210,
};
const Clip: React.FC<{
  name: string;
  L: Layout;
  len: number;
  from?: number;
  filter?: string;
}> = ({ name, L, len, from = 0, filter = "saturate(1.12) contrast(1.06)" }) => {
  const rate = Math.min(1, (CLIP_LEN[name] - from - 2) / Math.max(1, len)); // stretch, never run past the end
  const src = staticFile(`3d/betelgeuse-${name}.mp4`);
  const B = L.vertical
    ? { x: 517.4 - 60 + (CX - 960), y: -209.9 - 30, w: 1005.2, h: 1633.8 }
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
}> = ({ src, L, iw, ih, fx, fy, ty, s }) => {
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
          maskImage:
            "linear-gradient(transparent, #000 6%, #000 94%, transparent)",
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
            fontFamily: SERIF,
            fontStyle: "italic",
            fontSize: Math.max(22, size * 0.32),
            color: DIM,
            marginTop: 10,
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

// A supernova as people imagined it: a white flash and expanding rings. Always labelled "imagined".
const Boom: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) =>
  t < 0 ? null : (
    <>
      <svg
        width={1920}
        height={1080}
        style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
      >
        {[0, 7, 14].map((d) => {
          const k = Math.max(0, t - d);
          return k > 0 ? (
            <circle
              key={d}
              cx={x}
              cy={y}
              r={60 + k * 30}
              fill="none"
              stroke={d ? "#ffd27a" : "#fff"}
              strokeWidth={Math.max(2, 24 - k)}
              opacity={Math.max(0, 1 - k / 26)}
            />
          ) : null;
        })}
      </svg>
      <div
        style={{
          position: "absolute",
          left: x - 600,
          top: y - 600,
          width: 1200,
          height: 1200,
          borderRadius: "50%",
          background:
            "radial-gradient(circle, rgba(255,255,255,0.85) 0%, rgba(255,220,150,0.5) 25%, transparent 60%)",
          opacity: Math.max(0, 1 - t / 18),
          scale: String(0.4 + t / 16),
        }}
      />
    </>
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

// ESO images: sizes and where things sit in them (image pixels).
const SKY = {
  src: "img/betelgeuse-eso2109g.jpg",
  iw: 2600,
  ih: 1300,
  bx: 1105,
  by: 245,
}; // Betelgeuse, circled
const BEFORE = {
  src: "img/betelgeuse-eso2003c.jpg",
  iw: 1640,
  ih: 820,
  jan: [374, 368],
  dec: [1099, 368],
}; // panel centres
const EPOCHS = {
  src: "img/betelgeuse-eso2109a.jpg",
  iw: 1866,
  ih: 878,
  months: ["Jan 2019", "Dec 2019", "Jan 2020", "Mar 2020"],
};
const COMP = {
  src: "img/betelgeuse-eso2611b.jpg",
  iw: 1009,
  ih: 1006,
  mid: [407, 500],
}; // between crosshair and circle
const ESO_CREDIT = "ESO/M. Montargès et al. (cropped, edges faded)";
const SKY_CREDIT = "ESO/N. Risinger (skysurvey.org)";

// ---------------------------------------------------------------- the shots

type Shot = {
  at: number;
  render: (t: number, len: number, L: Layout) => React.ReactNode;
};

const SHOTS: Shot[] = [
  // 1. Hook, mid-action: skimming the boiling surface (3D).
  {
    at: 0,
    render: (t, len, L) => (
      <>
        <Clip name="surface" L={L} len={len} />
        <Slam t={t - 14} x={CX} y={v(L, 130, 140)} size={110} color={GOLD}>
          2019
        </Slam>
      </>
    ),
  },
  // 2. The real sky: Orion, Betelgeuse circled (ESO photo), pushing in.
  {
    at: F.night,
    render: (t, len, L) => (
      <>
        <Photo
          src={SKY.src}
          L={L}
          iw={SKY.iw}
          ih={SKY.ih}
          fx={SKY.bx}
          fy={SKY.by}
          ty={v(L, 200, 300)}
          s={lerp(1.6, 2.0, ease(t / len))}
        />
        <Tag
          x={CX}
          y={TOP(L)}
          text="Betelgeuse · in Orion"
          color="#ffb36b"
          size={26}
        />
        <Credit L={L} text={SKY_CREDIT} />
      </>
    ),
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
            ty={v(L, 400, 420)}
            s={lerp(1.02, 1.08, t / len)}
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
          <Clip name="hero" L={L} len={len} />
          <Boom x={CX} y={y} t={t - k} />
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
        <Clip name="scale" L={L} len={len} />
        <Tag
          x={CX}
          y={TOP(L)}
          text={t < len * 0.35 ? "The Sun" : "the Sun · drawn to scale"}
          color={GOLD}
          size={26}
        />
        <Slam
          t={t - (F.four - F.size)}
          x={CX}
          y={BOT(L)}
          size={v(L, 64, 72)}
          color={GOLD}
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
    render: (t, len, L) => (
      <>
        <Clip name="burst" L={L} len={len} />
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
  // 8. Out in space it cools and darkens into dust (3D, later in the same clip, slowed).
  {
    at: F.out,
    render: (t, len, L) => (
      <>
        <Clip name="burst" L={L} len={len} from={60} />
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
        <Clip name="dusty" L={L} len={len} />
        <Tag
          x={CX}
          y={v(L, 690, 680)}
          text={"Dust cloud\nblocked ~¼ of the star"}
          color={INK}
          size={26}
        />
        <Meter
          x={CX}
          y={v(L, 800, 820)}
          w={v(L, 640, 560)}
          v={0.3}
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
      const pw = EPOCHS.iw / 4;
      return (
        <>
          <Photo
            src={EPOCHS.src}
            L={L}
            iw={EPOCHS.iw}
            ih={EPOCHS.ih}
            fx={pw * Math.min(i, 3) + pw / 2}
            fy={EPOCHS.ih / 2}
            ty={v(L, 430, 460)}
            s={v(L, 1.45, 1.2)}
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
              <Clip name="hero" L={L} len={len} from={120} />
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
  // 11. Pattern interrupt: "2019" crossed out, years rewinding to when the light left.
  {
    at: F.dimming,
    render: (t, len, L) => {
      const k = ease(ramp(t, 8, len - 6));
      const year = Math.round(lerp(2019, 1400, k));
      const done = k > 0.98;
      return (
        <>
          <Fill c="#0a0612" />
          <Starfield drift={0.1} />
          <Slam
            t={20}
            x={CX}
            y={CY - 80}
            size={done ? v(L, 92, 140) : v(L, 150, 160)}
            color={k > 0.02 ? GOLD : INK}
          >
            {done ? "~1300–1500" : String(year)}
          </Slam>
          <Tag
            x={CX}
            y={CY + 50}
            text={done ? "when that light\nleft the star" : "rewinding"}
            color={DIM}
            size={26}
          />
          {t < 8 ? (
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
                x1={CX - 220}
                y1={CY - 60}
                x2={CX - 220 + 440 * ease(ramp(t, 0, 5))}
                y2={CY - 110}
                stroke={RED}
                strokeWidth={18}
                strokeLinecap="round"
              />
            </svg>
          ) : null}
        </>
      );
    },
  },
  // 12. Tracking a pulse of light from Betelgeuse to Earth, the stars streaming past.
  {
    at: F.far,
    render: (t, len, L) => {
      const k = ramp(t, 0, len);
      return (
        <>
          <Fill c="#03040a" />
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
            {Array.from({ length: 90 }, (_, i) => {
              const y = -200 + 1200 * rnd(i, 11);
              const x =
                ((((2400 * rnd(i, 12) - t * (8 + 14 * rnd(i, 13))) % 2400) +
                  2400) %
                  2400) -
                240;
              return (
                <line
                  key={i}
                  x1={x}
                  y1={y}
                  x2={x + 40 + 60 * rnd(i, 14)}
                  y2={y}
                  stroke="#cdd6ff"
                  strokeWidth={2}
                  opacity={0.5}
                />
              );
            })}
            <circle cx={CX} cy={CY} r={70} fill={GOLD} opacity={0.18} />
            <circle cx={CX} cy={CY} r={22} fill="#fff6c8" />
            <line
              x1={CX - 500}
              y1={CY}
              x2={CX - 30}
              y2={CY}
              stroke={GOLD}
              strokeWidth={6}
              opacity={0.5}
            />
            <circle
              cx={lerp(CX - 280, CX - 1400, k)}
              cy={CY}
              r={50}
              fill="#ff9a4a"
            />
            <circle
              cx={lerp(CX + 1500, CX + 240, ease(ramp(t, len * 0.55, len)))}
              cy={CY}
              r={42}
              fill="#5aa2ff"
            />
          </svg>
          <Tag
            x={CX}
            y={CY + 80}
            text="a pulse of its light"
            color={GOLD}
            size={24}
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
      );
    },
  },
  // 13. Pattern interrupt: mystery #2.
  {
    at: F.but,
    render: (t, len, L) => (
      <>
        <Fill c="#0b0714" />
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
  // 14. The slow cycle, drawn across the safe width as the camera creeps in.
  {
    at: F.slow,
    render: (t, len, L) => {
      const w = v(L, 680, 1400);
      const x0 = CX - w / 2;
      const path = Array.from({ length: 160 }, (_, i) => {
        const x = x0 + (w * i) / 159;
        const y =
          CY +
          60 +
          80 * Math.sin((i / 159) * 2 * Math.PI * 2.5) +
          14 * Math.sin((i / 159) * 2 * Math.PI * 22);
        return `${i ? "L" : "M"}${x.toFixed(1)},${y.toFixed(1)}`;
      }).join(" ");
      const per = w / 2.5;
      const o = ramp(t, F.six - F.slow - 4, F.six - F.slow + 6);
      return (
        <>
          <Fill c="#06050c" />
          <Starfield drift={0.02} />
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
            <path
              d={path}
              fill="none"
              stroke="#ffb36b"
              strokeWidth={7}
              strokeDasharray={5000}
              strokeDashoffset={5000 * (1 - ease(ramp(t, 0, len * 0.7)))}
            />
            <line
              x1={x0 + per * 0.6}
              y1={CY + 210}
              x2={x0 + per * 1.6}
              y2={CY + 210}
              stroke={GOLD}
              strokeWidth={6}
              opacity={o}
            />
          </svg>
          <Tag
            x={x0 + per * 1.1}
            y={CY + 226}
            text="~6 years"
            color={GOLD}
            size={32}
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
  // 15. Old suspicion, in sepia: the 3D star and a question mark beside it.
  {
    at: F.century,
    render: (t, len, L) => (
      <>
        <Clip
          name="hero"
          L={L}
          len={len}
          filter="sepia(0.9) contrast(1.1) brightness(0.85)"
        />
        <Slam
          t={t - 6}
          x={CX + v(L, 260, 360)}
          y={v(L, 200, 220)}
          size={140}
          color={INK}
        >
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
  // 16. Through the telescope: a blurred star in the eyepiece, Gemini North, 2024 (drawn).
  {
    at: F.y2024,
    render: (t, len, L) => {
      const z = lerp(1, 1.35, ease(ramp(t, 0, len)));
      const R = 310;
      return (
        <>
          <Fill c="#000" />
          <div
            style={{
              position: "absolute",
              left: CX - R,
              top: CY - R,
              width: 2 * R,
              height: 2 * R,
              borderRadius: "50%",
              overflow: "hidden",
              background: "#05040a",
              boxShadow: "0 0 0 10px #1c1c22, 0 0 80px rgba(0,0,0,0.9)",
            }}
          >
            <div
              style={{
                position: "absolute",
                left: R - 130 * z,
                top: R - 130 * z,
                width: 260 * z,
                height: 260 * z,
                borderRadius: "50%",
                background:
                  "radial-gradient(circle, #ffe2b0 0%, #ff9a4a 35%, rgba(210,70,31,0.5) 60%, transparent 75%)",
                filter: "blur(6px)",
              }}
            />
            {Array.from({ length: 40 }, (_, i) => (
              <div
                key={i}
                style={{
                  position: "absolute",
                  left: R + (rnd(i, 21) - 0.5) * 250 * z,
                  top: R + (rnd(i, 22) - 0.5) * 250 * z,
                  width: 6,
                  height: 6,
                  borderRadius: "50%",
                  background: "#ffd9a0",
                  opacity: 0.3 * rnd(i + Math.floor(t / 3), 23),
                }}
              />
            ))}
          </div>
          <Tag
            x={CX}
            y={TOP(L)}
            text={"Gemini North telescope\n2024"}
            color={GOLD}
            size={26}
          />
          <Tag
            x={CX}
            y={CY + R + 30}
            text="illustration"
            color={DIM}
            size={20}
          />
        </>
      );
    },
  },
  // 17. Zoom in: a faint dot at the edge, blinking, "likely".
  {
    at: F.glimpse,
    render: (t, len, L) => {
      const blink = 0.55 + 0.45 * Math.sin(t / 3);
      const R = 330;
      const dot = { x: CX - 105, y: CY + 200 };
      return (
        <>
          <Fill c="#000" />
          <div
            style={{
              position: "absolute",
              left: CX - R,
              top: CY - R,
              width: 2 * R,
              height: 2 * R,
              borderRadius: "50%",
              overflow: "hidden",
              background: "#05040a",
              boxShadow: "0 0 0 10px #1c1c22",
            }}
          >
            <div
              style={{
                position: "absolute",
                left: R - 210,
                top: R - 210,
                width: 420,
                height: 420,
                borderRadius: "50%",
                background:
                  "radial-gradient(circle, #ffe2b0 0%, #ff9a4a 35%, rgba(210,70,31,0.5) 60%, transparent 75%)",
                filter: "blur(5px)",
              }}
            />
          </div>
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
            <circle
              cx={dot.x}
              cy={dot.y}
              r={9}
              fill="#dfeaff"
              opacity={blink}
            />
            <circle
              cx={dot.x}
              cy={dot.y}
              r={32 + 4 * Math.sin(t / 4)}
              fill="none"
              stroke={BLUE}
              strokeWidth={4}
              opacity={ramp(t, 4, 10)}
            />
          </svg>
          <Slam
            t={t - 8}
            x={CX}
            y={v(L, 820, 830)}
            size={54}
            color={BLUE}
            sub="a likely glimpse"
          >
            A faint star?
          </Slam>
        </>
      );
    },
  },
  // 18. Hugging the edge: the companion close to the 3D star (orbit clip).
  {
    at: F.hugging,
    render: (t, len, L) => (
      <>
        <Clip name="orbit" L={L} len={len} />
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
        <Clip
          name="orbit"
          L={L}
          len={len}
          from={50}
          filter="saturate(1.1) brightness(0.55)"
        />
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
        <Clip name="orbit" L={L} len={len} from={90} />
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
        >
          Its wake
        </Slam>
      </>
    ),
  },
  // 21. Riding along: the companion ploughing through glowing layers of atmosphere (drawn).
  {
    at: F.orbits,
    render: (t, len, L) => (
      <>
        <Fill c="linear-gradient(160deg, #2a0d08 0%, #5a1a0c 45%, #1a0605 100%)" />
        <svg
          width={1920}
          height={1080}
          style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}
        >
          {Array.from({ length: 6 }, (_, j) => (
            <path
              key={j}
              d={`M-600 ${150 + j * 150} C 400 ${60 + j * 150 + 30 * Math.sin(t / 20 + j)}, 1500 ${230 + j * 150}, 2600 ${120 + j * 150}`}
              fill="none"
              stroke="#ff8a50"
              strokeWidth={60 - j * 6}
              opacity={0.08 + 0.03 * j}
              transform={`translate(${-((t * (6 + j * 2)) % 400)} 0)`}
            />
          ))}
          {Array.from({ length: 16 }, (_, i) => (
            <circle
              key={i}
              cx={CX - 50 - i * 26}
              cy={CY + Math.sin(i / 3) * (6 + i * 3)}
              r={12 + i * 4}
              fill="#2a0905"
              opacity={0.6 * (1 - i / 16)}
            />
          ))}
          <circle cx={CX} cy={CY} r={66} fill={BLUE} opacity={0.25} />
          <circle cx={CX} cy={CY} r={28} fill="#e6f0ff" />
        </svg>
        <Tag
          x={CX}
          y={TOP(L)}
          text={"inside the giant's\nouter atmosphere"}
          color={INK}
          size={26}
        />
        <Tag x={CX} y={CY + 90} text="Siwarha" color={BLUE} size={30} />
      </>
    ),
  },
  // 22. Like a boat through water: the same V-shaped wake, side by side.
  {
    at: F.like,
    render: (t, len, L) => {
      const half = v(L, 0, 1);
      const W = { y: half ? CY : CY - 220 };
      const S = { y: half ? CY : CY + 220 };
      const pw = 600;
      const boatX = half ? CX - 420 : CX;
      const starX = half ? CX + 420 : CX;
      const wake = (x: number, y: number, c: string) => (
        <g>
          {Array.from({ length: 6 }, (_, i) => {
            const d = ((t * 3 + i * 28) % 160) + 20;
            return (
              <path
                key={i}
                d={`M${x - d * 1.4} ${y - d * 0.6} L${x - 30} ${y} L${x - d * 1.4} ${y + d * 0.6}`}
                fill="none"
                stroke={c}
                strokeWidth={5}
                opacity={Math.max(0, 1 - d / 180)}
              />
            );
          })}
        </g>
      );
      return (
        <>
          <Fill c="#04030a" />
          <div
            style={{
              position: "absolute",
              left: boatX - pw / 2,
              top: W.y - 160,
              width: pw,
              height: 320,
              borderRadius: 24,
              background: "linear-gradient(#1d4f7a, #0d2d4d)",
            }}
          />
          <div
            style={{
              position: "absolute",
              left: starX - pw / 2,
              top: S.y - 160,
              width: pw,
              height: 320,
              borderRadius: 24,
              background:
                "radial-gradient(circle at 70% 50%, #6a2410, #2a0a06)",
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
            <defs>
              <clipPath id="boat-panel">
                <rect
                  x={boatX - pw / 2}
                  y={W.y - 160}
                  width={pw}
                  height={320}
                  rx={24}
                />
              </clipPath>
              <clipPath id="star-panel">
                <rect
                  x={starX - pw / 2}
                  y={S.y - 160}
                  width={pw}
                  height={320}
                  rx={24}
                />
              </clipPath>
            </defs>
            <g clipPath="url(#boat-panel)">
              {wake(boatX + 120, W.y, "#d8f0ff")}
              <path
                d={`M${boatX + 60} ${W.y - 22} L${boatX + 190} ${W.y - 22} L${boatX + 220} ${W.y} L${boatX + 190} ${W.y + 22} L${boatX + 60} ${W.y + 22} Z`}
                fill="#f4f0e8"
              />
            </g>
            <g clipPath="url(#star-panel)">
              {wake(starX + 120, S.y, "#ff9b84")}
              <circle cx={starX + 140} cy={S.y} r={22} fill="#e6f0ff" />
            </g>
          </svg>
          <Tag
            x={boatX}
            y={W.y + 172}
            text="boat · water"
            color={DIM}
            size={22}
          />
          <Tag
            x={starX}
            y={S.y + 172}
            text="Siwarha · atmosphere"
            color={DIM}
            size={22}
          />
        </>
      );
    },
  },
  // 23. Orbit and cycle together: one lap, one dip.
  {
    at: F.finally,
    render: (t, len, L) => {
      const ph = (t / len) * 2 * Math.PI;
      const ox = CX + v(L, 0, -300);
      const oy = CY - v(L, 90, 0);
      const r = 90;
      const w = v(L, 640, 620);
      const cx = v(L, CX - w / 2, CX + 120);
      const cy = CY + v(L, 330, 60);
      const pts = Array.from(
        { length: 120 },
        (_, i) =>
          `${i ? "L" : "M"}${(cx + (w * i) / 119).toFixed(1)},${(cy - 50 * Math.cos((i / 119) * 2 * Math.PI)).toFixed(1)}`,
      ).join(" ");
      return (
        <>
          <Fill c="#04030a" />
          <Starfield drift={0.03} />
          <Betelgeuse x={ox} y={oy} r={r} dark={0} dust={0} f={t} aura={1} />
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
            <circle
              cx={ox}
              cy={oy}
              r={r * 1.9}
              fill="none"
              stroke={BLUE}
              strokeWidth={2}
              strokeDasharray="6 10"
              opacity={0.5}
            />
            <circle
              cx={ox + r * 1.9 * Math.cos(ph - Math.PI / 2)}
              cy={oy + r * 1.9 * Math.sin(ph - Math.PI / 2)}
              r={8}
              fill="#e6f0ff"
            />
            <path d={pts} fill="none" stroke="#ffb36b" strokeWidth={6} />
            <circle
              cx={cx + (w * ph) / (2 * Math.PI)}
              cy={cy - 50 * Math.cos(ph)}
              r={12}
              fill={GOLD}
            />
          </svg>
          <Slam
            t={t - 4}
            x={CX}
            y={v(L, 30, 60)}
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
  // 24. The real image: ESO's VLT, the companion under the crosshair and Betelgeuse's removed disc both in view.
  {
    at: F.july,
    render: (t, len, L) => {
      const k = ease(ramp(t, 0, len));
      return (
        <>
          <Photo
            src={COMP.src}
            L={L}
            iw={COMP.iw}
            ih={COMP.ih}
            fx={COMP.mid[0]}
            fy={COMP.mid[1]}
            ty={v(L, 440, 470)}
            s={v(L, lerp(1.48, 1.55, k), lerp(1.08, 1.16, k))}
          />
          <Tag
            x={CX}
            y={TOP(L)}
            text={"ESO Very Large Telescope\nreleased July 2026"}
            color={GOLD}
            size={24}
          />
          <Tag
            x={CX}
            y={v(L, 110, 140)}
            text={"circle: Betelgeuse, removed\ncrosshair: its companion"}
            color={INK}
            size={20}
            o={ramp(t, 10, 20)}
          />
          <Slam
            t={t - (F.three - F.july)}
            x={CX}
            y={v(L, 790, 810)}
            size={v(L, 72, 80)}
            color={GOLD}
            sub="the mass of the Sun · most likely Siwarha"
          >
            ~3×
          </Slam>
          <Credit L={L} text={ESO_CREDIT} />
        </>
      );
    },
  },
  // 25. "Will it explode? One day, yes." The 3D star and the imagined flash, labelled.
  {
    at: F.soWill,
    render: (t, len, L) => {
      const k = F.yes - F.soWill;
      const y = v(L, MID, 540);
      return (
        <>
          <Clip name="hero" L={L} len={len} from={60} />
          <Boom x={CX} y={y} t={t - k + 6} />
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
  // 27. Earth, safe: too far away to harm us.
  {
    at: F.when,
    render: (t, len, L) => {
      const k = ease(ramp(t, 0, len));
      const earth = {
        x: CX + v(L, 30, 300),
        y: CY + v(L, 170, 40),
        r: lerp(220, 190, k),
      };
      const bet = { x: CX - v(L, 230, 520) - 40 * k, y: CY - v(L, 280, 120) };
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
            <defs>
              <radialGradient id="earth" cx="40%" cy="38%" r="62%">
                <stop offset="0" stopColor="#9fd3ff" />
                <stop offset="0.5" stopColor="#2f73c9" />
                <stop offset="1" stopColor="#0b2346" />
              </radialGradient>
            </defs>
            <circle cx={earth.x} cy={earth.y} r={earth.r} fill="url(#earth)" />
            <circle cx={bet.x} cy={bet.y} r={10} fill="#ffb36b" />
            <line
              x1={bet.x + 14}
              y1={bet.y + 12}
              x2={earth.x - earth.r * 0.6}
              y2={earth.y - earth.r * 0.7}
              stroke={DIM}
              strokeWidth={3}
              strokeDasharray="8 10"
            />
          </svg>
          <Tag
            x={bet.x}
            y={bet.y + 22}
            text="Betelgeuse"
            color="#ffb36b"
            size={22}
          />
          <Slam t={t - 20} x={CX} y={BOT(L)} size={v(L, 52, 70)} color={GREEN}>
            Too far to harm us
          </Slam>
        </>
      );
    },
  },
  // 28. The real sky again; November 2027; then a dive toward the star, to loop into shot 1.
  {
    at: F.scopes,
    render: (t, len, L) => {
      const dive = ease(ramp(t, len - 24, len));
      return (
        <>
          <Photo
            src={SKY.src}
            L={L}
            iw={SKY.iw}
            ih={SKY.ih}
            fx={SKY.bx}
            fy={SKY.by}
            ty={lerp(v(L, 200, 300), v(L, MID, 540), dive)}
            s={lerp(2.0, 14, dive * dive)}
          />
          <Slam
            t={t - (F.november - F.scopes)}
            x={CX}
            y={v(L, 600, 560)}
            size={v(L, 64, 96)}
            color={GOLD}
            sub={"Siwarha's next good view\nthrough telescopes"}
          >
            November 2027
          </Slam>
          <Credit L={L} text={SKY_CREDIT} />
          <Fill c="#ff9a4a" o={dive * dive} />
        </>
      );
    },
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
  const punch = t < 8 ? lerp(1.04, 1, ease(t / 8)) : 1;
  const creep = 1 + 0.025 * Math.min(1, t / len);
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
  CX = v(L, 918, 960);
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
      <div
        style={{
          position: "absolute",
          left: v(L, 565, 20),
          top: v(L, 955, 1050),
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
