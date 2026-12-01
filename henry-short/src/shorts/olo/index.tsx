import React from "react";
import { AbsoluteFill, useCurrentFrame, useVideoConfig } from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import type { Short } from "../types";
import { edit, F } from "./beats";
import { CurvesCard, OloWord, RangeCard } from "./cards";
import { Grade, Grain, Hud, Kinetic, Leak, pop, Vignette } from "./fx";
import { CONE, Retina } from "./retina";
import { Eye, SixMillion } from "./eye";
import { Quotes } from "./quotes";
import { Animals } from "./animals";
import { Future } from "./future";
import { Swatch } from "./swatch";

// A short with no cast and no burned-in captions (GUARDRAILS E5 makes them optional), so the
// on-screen labels carry the story for a muted viewer. The subject is a colour no screen can show,
// so the frame never pretends to: every teal is marked NOT OLO, and olo is only ever an outline
// holding the cells that would see it. Built in output pixels, on one dark retina set.

const Legend: React.FC = () => {
  const f = useCurrentFrame();
  const out = F.overlap - 2;
  if (f < F.three || f > out + 10) return null;
  const chips = [
    { k: "L" as const, name: "LONG", at: F.three + 6 },
    { k: "M" as const, name: "MEDIUM", at: F.three + 11 },
    { k: "S" as const, name: "SHORT", at: F.three + 16 },
  ];
  const leave = Math.min(1, Math.max(0, (f - out) / 8));
  return (
    <div
      style={{
        display: "flex",
        justifyContent: "center",
        gap: 22,
        marginTop: 34,
        opacity: 1 - leave,
      }}
    >
      {chips.map((c) => {
        const s = pop(f, c.at, 12, 190);
        return (
          <div
            key={c.k}
            style={{
              display: "flex",
              alignItems: "center",
              gap: 14,
              padding: "14px 24px",
              borderRadius: 0,
              background: "transparent",
              border: `2px solid ${CONE[c.k]}66`,
              opacity: Math.min(1, s * 1.5),
              scale: `${0.5 + 0.5 * s}`,
              translate: `0 ${(1 - s) * 40}px`,
            }}
          >
            <div
              style={{
                width: 26,
                height: 26,
                borderRadius: "50%",
                background: `radial-gradient(circle at 38% 32%, #fff, ${CONE[c.k]} 40%)`,
                boxShadow: `0 0 22px ${CONE[c.k]}`,
              }}
            />
            <div
              style={{
                fontFamily: DISPLAY,
                fontWeight: 400,
                fontSize: 34,
                color: CONE[c.k],
              }}
            >
              {c.k}
            </div>
            <div
              style={{
                fontFamily: MONO,
                fontSize: 20,
                letterSpacing: 1.5,
                color: "#c9d6f5",
              }}
            >
              {c.name}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// The honest caveat on "only those" (script claim 5): Fong 2025's best-fit model puts about two-thirds
// of the light the cones captured on neighbours, and it still pushed past normal colour vision.
const Spill: React.FC = () => {
  const f = useCurrentFrame();
  const { width } = useVideoConfig();
  // Up from early in the laser beat, so it holds ~4 s: long enough to read.
  const at = F.aim + 20;
  const s = pop(f, at, 14, 150);
  const leave = Math.min(1, Math.max(0, (f - (F.saw + 2)) / 8));
  if (s <= 0 || leave >= 1) return null;
  return (
    <div style={{ position: "absolute", left: 0, width, bottom: 300, display: "flex", justifyContent: "center", opacity: Math.min(1, s * 1.4) * (1 - leave), translate: `0 ${(1 - s) * 40}px` }}>
      <div style={{ padding: "22px 34px", borderRadius: 0, background: "linear-gradient(180deg, rgba(12,11,10,0.85), rgba(12,11,10,0.7))", borderTop: "1px solid rgba(239,233,223,0.45)", textAlign: "center", maxWidth: width - 140 }}>
        <div style={{ fontFamily: DISPLAY, fontWeight: 400, fontSize: 52, color: "#ffffff" }}>
          About <span style={{ color: "#e8b46a", fontStyle: "italic" }}>two-thirds</span> of the light the cones caught went to neighbours
        </div>
        <div style={{ fontFamily: MONO, fontSize: 22, letterSpacing: 1.5, color: "#a9c4ee", marginTop: 10 }}>MODEL ESTIMATE · STILL PAST NORMAL COLOUR</div>
      </div>
    </div>
  );
};

// Standing key while the mosaic or olo letters are on screen (A6): the cone colours are type
// labels, and no glow drawn here is olo — the same rule the teal swatch's NOT OLO tag follows.
const ConeKey: React.FC = () => {
  const f = useCurrentFrame();
  const t = Math.min(1, Math.max(0, (f - (F.six + 16)) / 10)) * (1 - Math.min(1, Math.max(0, (f - (F.notOnly - 6)) / 6)));
  if (t <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 48, top: 64, padding: "8px 0", borderRadius: 0, borderBottom: "1px solid rgba(239,233,223,0.35)", background: "transparent", color: "#e6eeff", fontFamily: MONO, fontSize: 24, letterSpacing: 1.5, opacity: t }}>
      COLOURS LABEL CONE TYPES · NOT OLO
    </div>
  );
};

const Frame: React.FC = () => {
  const { height } = useVideoConfig();
  const top = height * 0.1;
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(ellipse 90% 70% at 50% 52%, #1a1714 0%, #0d0b0a 55%, #050404 100%)",
      }}
    >
      <Retina />
      <CurvesCard />
      <RangeCard />
      <OloWord />
      <Quotes />
      <Eye />
      <SixMillion />

      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Three kinds\nof cone"}
          at={F.three - 2}
          out={F.overlap - 2}
          size={110}
          accent={{ words: ["Three"], color: "#ffd36b" }}
        />
        <Legend />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Their ranges\noverlap"}
          at={F.overlap}
          out={F.mapped - 4}
          size={100}
          accent={{ words: ["overlap"], color: "#ffd36b" }}
        />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Map one\npatch"}
          at={F.mapped + 2}
          out={F.aim - 4}
          size={100}
          accent={{ words: ["patch"], color: "#9fd8ff" }}
        />
      </div>
      <Hud
        text="CLASSIFYING CONES · ONE PATCH"
        at={F.mapped + 20}
        out={F.aim - 2}
        style={{ left: 60, top: height * 0.215 }}
      />
      <Hud
        text="L 60 · M 32 · S 8   (% · ONE VOLUNTEER)"
        at={F.mapped + 40}
        out={F.aim - 2}
        style={{ left: 60, top: height * 0.215 + 40 }}
      />
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Aimed at\nM cones"}
          at={F.aim}
          out={F.saw + 4}
          size={110}
          accent={{ words: ["M", "cones"], color: CONE.M }}
        />
      </div>
      <Hud
        text="543 NM LASER · AIMED CELL BY CELL"
        at={F.aim + 14}
        out={F.saw + 4}
        style={{ left: 60, top: height * 0.215 }}
      />
      <Spill />
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"A blue-green,\ntoo saturated"}
          at={F.saw + 4}
          out={F.team - 6}
          size={96}
          accent={{ words: ["blue-green"], color: "#ffffff" }}
        />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Match it to\nreal light"}
          at={F.match}
          out={F.offTarget - 4}
          size={100}
          accent={{ words: ["Match"], color: "#ffd36b" }}
        />
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top }}>
        <Kinetic
          text={"Off\ntarget"}
          at={F.offTarget + 4}
          out={F.notOnly - 2}
          size={120}
          accent={{ words: ["Off"], color: "#d6f25a" }}
        />
      </div>
      <Hud
        text="DOSES LAND ON NEIGHBOURS · L + M ANSWER"
        at={F.offTarget + 24}
        out={F.notOnly - 2}
        style={{ left: 60, top: height * 0.215 }}
      />
      <Hud
        text="BACK TOWARD THE LASER'S OWN GREEN"
        at={F.falls}
        out={F.notOnly - 2}
        style={{ left: 60, top: height * 0.215 + 40 }}
        color="#e4f7a0"
      />

      <Animals />
      <Future />
      <ConeKey />
      <Swatch />
      <Leak at={F.laser + 8} dur={40} hue="warm" />
      <Leak at={F.so + 4} dur={30} hue="warm" />
      <Grade />
      <Vignette />
      <Grain />
    </AbsoluteFill>
  );
};

const Black: React.FC = () => <AbsoluteFill style={{ background: "#000" }} />;

export const olo: Short = {
  slug: "olo",
  title: "There's a colour your eyes can see, but you'll never see it in everyday life",
  edit,
  looks: [{ id: "Retina", Set: Black, cast: () => [] }],
  ui: () => <Frame />,
  music: "science",
  scrim: false,
  captions: false,
  sfx: [
    { at: F.hookEnd + 6, name: "thud", volume: 0.55 },
    { at: F.laser + 2, name: "flick", volume: 0.4 },
    { at: F.laser + 11, name: "whoosh", volume: 0.45 },
    { at: F.three, name: "sparkle", volume: 0.25 },
    { at: F.mapped, name: "whoosh", volume: 0.3 },
    { at: F.aim, name: "sparkle", volume: 0.3 },
    { at: F.team, name: "whoosh", volume: 0.3 },
    { at: F.offTarget, name: "tap", volume: 0.35 },
    { at: F.so + 8, name: "thud", volume: 0.55 },
    { at: F.not + 2, name: "thud", volume: 0.45 },
    { at: F.tell, name: "pop", volume: 0.35 },
  ],
};
