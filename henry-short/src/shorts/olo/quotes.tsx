import React from "react";
import { useCurrentFrame, useVideoConfig } from "remotion";
import { DISPLAY, MONO } from "../../fonts";
import { F } from "./beats";
import { EASE_IN_OUT, Glass, pop, ramp } from "./fx";
import { CONE } from "./retina";

// What the people who saw olo said (script claims 7a-7c). Every quote on screen is verbatim from
// its source (A5) and attributed: the volunteers' colour names from Fong 2025, Roorda's and Doyle's
// words from Berkeley News, 22 April 2025. Roorda's quote keeps the source's US spelling.

const Chip: React.FC<{ text: string; at: number }> = ({ text, at }) => {
  const f = useCurrentFrame();
  const s = pop(f, at, 11, 200);
  return (
    <div
      style={{
        padding: "6px 10px 12px", borderBottom: "1px solid rgba(239,233,223,0.4)",
        fontFamily: DISPLAY,
        fontStyle: "italic",
        fontSize: 72,
        color: "#eafff8",
        opacity: Math.min(1, s * 1.5),
        scale: `${0.6 + 0.4 * s}`,
        translate: `0 ${(1 - s) * 50}px`,
        whiteSpace: "nowrap",
      }}
    >
      “{text}”
    </div>
  );
};

// A pull quote: big open-quote glyph, the words revealing in step with the read, then the name.
const PullQuote: React.FC<{
  words: string;
  from: number;
  to: number;
  name: string;
  role: string;
  t: number;
  top: number;
}> = ({ words, from, to, name, role, t, top }) => {
  const f = useCurrentFrame();
  const list = words.split(" ");
  const step = Math.max(1.5, (to - from) / list.length);
  return (
    <Glass
      t={t}
      style={{ left: 60, right: 60, top, padding: "54px 56px 46px" }}
    >
      <div
        style={{
          position: "absolute",
          left: 34,
          top: -40,
          fontFamily: DISPLAY,
          fontSize: 220,
          lineHeight: 1,
          color: CONE.M,
          opacity: 0.85,
          textShadow: `0 0 40px ${CONE.M}88`,
        }}
      >
        “
      </div>
      <div
        style={{
          fontFamily: DISPLAY,
          fontSize: 58,
          lineHeight: 1.22,
          color: "#f2f7ff",
        }}
      >
        {list.map((w, i) => {
          const k = ramp(f, from + i * step, from + i * step + 6);
          return (
            <span
              key={i}
              style={{
                opacity: 0.18 + 0.82 * k,
                textShadow:
                  k > 0.5 ? "0 0 18px rgba(180,255,220,0.25)" : undefined,
              }}
            >
              {w}{" "}
            </span>
          );
        })}
      </div>
      <div
        style={{
          marginTop: 34,
          display: "flex",
          alignItems: "center",
          gap: 18,
          opacity: ramp(f, from + 4, from + 14),
        }}
      >
        <div style={{ width: 54, height: 3, background: CONE.M }} />
        <div>
          <div
            style={{
              fontFamily: DISPLAY,
              fontWeight: 400,
              fontSize: 38,
              letterSpacing: 1,
              color: "#ffffff",
            }}
          >
            {name}
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 22,
              letterSpacing: 1.5,
              color: "#a9c4ee",
              marginTop: 4,
            }}
          >
            {role}
          </div>
        </div>
      </div>
    </Glass>
  );
};

export const Quotes: React.FC = () => {
  const f = useCurrentFrame();
  const { height } = useVideoConfig();
  if (f < F.words - 4 || f > F.match + 4) return null;
  const vol =
    ramp(f, F.words, F.words + 12, EASE_IN_OUT) *
    (1 - ramp(f, F.roorda - 8, F.roorda + 4, EASE_IN_OUT));
  const roorda =
    pop(f, F.roorda, 16, 130) *
    (1 - ramp(f, F.doyle - 8, F.doyle + 4, EASE_IN_OUT));
  const doyle =
    pop(f, F.doyle, 16, 130) *
    (1 - ramp(f, F.match - 8, F.match + 2, EASE_IN_OUT));
  const top = height * 0.4;

  return (
    <>
      {vol > 0 ? (
        <div
          style={{
            position: "absolute",
            left: 0,
            right: 0,
            top,
            opacity: vol,
            translate: `0 ${(1 - vol) * 40}px`,
            textAlign: "center",
          }}
        >
          <div
            style={{
              fontFamily: MONO,
              fontSize: 28,
              letterSpacing: 1.5,
              color: "#a9c4ee",
              marginBottom: 40,
            }}
          >
            IN THE VOLUNTEERS’ WORDS
          </div>
          <div
            style={{
              display: "flex",
              flexDirection: "column",
              alignItems: "center",
              gap: 30,
            }}
          >
            <Chip text="teal" at={F.teal - 2} />
            <Chip text="blue-greenish" at={F.blueish - 2} />
            <Chip text="green, a little blue" at={F.little - 6} />
          </div>
          <div
            style={{
              fontFamily: MONO,
              fontSize: 22,
              letterSpacing: 1.5,
              color: "rgba(170,196,238,0.7)",
              marginTop: 40,
            }}
          >
            FONG ET AL., SCIENCE ADVANCES, 2025
          </div>
        </div>
      ) : null}
      <PullQuote
        t={roorda}
        top={top}
        words="It was like a profoundly saturated teal … the most saturated natural color was just pale by comparison."
        from={F.roorda + 14}
        to={F.pale + 10}
        name="AUSTIN ROORDA"
        role="UC BERKELEY · CO-CREATOR OF THE METHOD"
      />
      <PullQuote
        t={doyle}
        top={top + 60}
        words="I've seen olo since, and it's very striking."
        from={F.doyle + 10}
        to={F.striking + 4}
        name="HANNAH DOYLE"
        role="TEAM MEMBER · SAW IT AFTER THE STUDY"
      />
    </>
  );
};
