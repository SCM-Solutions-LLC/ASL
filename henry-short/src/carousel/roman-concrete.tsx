import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER } from "../fonts";

// "How Roman concrete heals itself" — an 8-slide carousel for Sat 2026-12-05 (Instagram, TikTok photo
// post, Facebook). 1080x1350 stills, no voice-over. Every body line is a line of script/roman-concrete.txt,
// sourced there and checked in factcheck/roman-concrete.json (A1, A6, A7).
//   npx remotion still roman-concrete-1 out-carousel/roman-concrete/01.png
// Photos: Wikimedia Commons (PD, CC0, CC BY), credited on each slide and declared in public/SOURCES.json.
// Brand: docs/brand.md (headline box, one yellow highlight, red second line).

const W = 1080;
const H = 1350;
const TOTAL = 8;

const Photo: React.FC<{ src: string; pos?: string; dim?: number }> = ({ src, pos = "50% 50%", dim = 0 }) => (
  <>
    <Img src={staticFile(src)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", objectPosition: pos }} />
    <AbsoluteFill style={{ background: "linear-gradient(transparent 45%, rgba(0,0,0,0.78) 82%)" }} />
    {dim ? <AbsoluteFill style={{ background: `rgba(10,12,18,${dim})` }} /> : null}
  </>
);

// A landscape photo shown whole: a blurred, darkened fill behind, the full frame in a band.
const PhotoBand: React.FC<{ src: string; top: number }> = ({ src, top }) => (
  <>
    <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: "calc(100% + 120px)", height: "calc(100% + 120px)", objectFit: "cover", filter: "blur(28px) brightness(0.55)" }} />
    <Img src={staticFile(src)} style={{ position: "absolute", left: 0, top, width: "100%", height: "auto" }} />
    <AbsoluteFill style={{ background: "linear-gradient(transparent 55%, rgba(0,0,0,0.8) 85%)" }} />
  </>
);

const Headline: React.FC<{ a: string; b?: string; y?: number }> = ({ a, b, y = 72 }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      top: y,
      maxWidth: 900,
      background: COLOR.white,
      padding: "22px 36px",
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: 80,
      lineHeight: 1.06,
      letterSpacing: "-0.02em",
      color: COLOR.ink,
    }}
  >
    <div>{a}</div>
    {b ? <div style={{ color: COLOR.red }}>{b}</div> : null}
  </div>
);

// Body copy: `*word*` is the one key word, ink on yellow.
const Body: React.FC<{ text: string; bottom?: number; size?: number }> = ({ text, bottom = 150, size = 50 }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      right: 56,
      bottom,
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: size,
      lineHeight: 1.18,
      letterSpacing: "-0.01em",
      color: COLOR.white,
      textShadow: `0 2px 12px ${COLOR.labelShadow}`,
    }}
  >
    {text.split(/(\*[^*]+\*)/).map((part, i) =>
      part.startsWith("*") ? (
        <span key={i} style={{ background: COLOR.highlight, color: COLOR.ink, padding: "0 10px", textShadow: "none", whiteSpace: "nowrap" }}>
          {part.slice(1, -1)}
        </span>
      ) : (
        <span key={i}>{part}</span>
      ),
    )}
  </div>
);

const Small: React.FC<{ text: string; left?: number }> = ({ text, left = 56 }) => (
  <div
    style={{
      position: "absolute",
      right: 56,
      left,
      bottom: 56,
      textAlign: "right",
      fontFamily: MARKER,
      fontSize: 30,
      lineHeight: 1.2,
      color: COLOR.white,
      opacity: 0.92,
      textShadow: `0 1px 6px ${COLOR.labelShadow}`,
    }}
  >
    {text}
  </div>
);

const Counter: React.FC<{ n: number }> = ({ n }) => (
  <div style={{ position: "absolute", right: 56, top: 84, fontFamily: CAPTION, fontWeight: 900, fontSize: 34, color: COLOR.white, textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
    {n}/{TOTAL}
  </div>
);

const Swipe: React.FC = () => (
  <div style={{ position: "absolute", left: 56, bottom: 64, fontFamily: CAPTION, fontWeight: 900, fontSize: 34, color: COLOR.highlight, textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
    SWIPE →
  </div>
);

const Frame: React.FC<{ n: number; children: React.ReactNode; bg?: string }> = ({ n, children, bg = COLOR.ink }) => (
  <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
    {children}
    <Counter n={n} />
  </AbsoluteFill>
);


// A step chip for the mixing diagram.
const Chip: React.FC<{ text: string; lit?: boolean }> = ({ text, lit }) => (
  <div
    style={{
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: 36,
      lineHeight: 1.1,
      padding: "18px 20px",
      border: `4px solid ${lit ? COLOR.highlight : COLOR.white}`,
      background: lit ? COLOR.highlight : "transparent",
      color: lit ? COLOR.ink : COLOR.white,
      textAlign: "center",
      width: 270,
    }}
  >
    {text}
  </div>
);
const Arrow: React.FC = () => <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 48, color: COLOR.white, opacity: 0.8 }}>→</div>;
const Row: React.FC<{ y: number; label: string; chips: string[]; lit?: boolean }> = ({ y, label, chips, lit }) => (
  <div style={{ position: "absolute", left: 56, right: 56, top: y }}>
    <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: 32, letterSpacing: "0.04em", color: lit ? COLOR.highlight : COLOR.white, opacity: lit ? 1 : 0.75, marginBottom: 16 }}>{label}</div>
    <div style={{ display: "flex", alignItems: "center", gap: 14 }}>
      {chips.map((c, i) => (
        <React.Fragment key={i}>
          {i ? <Arrow /> : null}
          <Chip text={c} lit={lit && i === chips.length - 1} />
        </React.Fragment>
      ))}
    </div>
  </div>
);

// One panel of the crack-healing schematic: a block of concrete, a crack, lime lumps, water.
const Panel: React.FC<{ x: number; step: 1 | 2 | 3 }> = ({ x, step }) => {
  const crack = "M 150 0 L 138 60 L 160 120 L 140 190 L 158 260 L 146 320";
  const lumps: [number, number, number][] = [
    [60, 70, 22],
    [230, 110, 18],
    [80, 230, 20],
    [205, 255, 24],
    [175, 175, 14],
  ];
  return (
    <g transform={`translate(${x} 0)`}>
      <rect x={0} y={0} width={300} height={320} fill="#8a8f98" stroke={COLOR.white} strokeWidth={4} />
      {lumps.map(([cx, cy, r], i) => (
        <circle key={i} cx={cx} cy={cy} r={step === 3 && i === 4 ? r * 0.55 : r} fill="#f4f1ea" stroke={COLOR.ink} strokeWidth={2} />
      ))}
      <path d={crack} fill="none" stroke={step === 3 ? "#f4f1ea" : "#121212"} strokeWidth={step === 3 ? 12 : 14} strokeLinejoin="round" />
      {step === 1 ? [40, 120, 200].map((y, i) => <circle key={i} cx={150 + (i % 2 ? -10 : 8)} cy={y} r={9} fill="#4aa8ff" />) : null}
      {step === 2 ? (
        <>
          <path d="M 175 175 C 168 160 160 150 152 140" stroke="#4aa8ff" strokeWidth={6} fill="none" strokeDasharray="8 8" />
          {[60, 150, 240].map((y, i) => (
            <circle key={i} cx={150} cy={y} r={7} fill="#4aa8ff" />
          ))}
        </>
      ) : null}
    </g>
  );
};

// 1. The hook: a dome with no steel. The answer is held back to slides 3-5.
const S1: React.FC = () => (
  <Frame n={1}>
    <Photo src="img/roman-concrete/dome-construction-recreation.jpg" pos="50% 50%" />
    <Headline a="1,900 years." b="No steel inside." y={420} />
    <Body text="The Pantheon's huge concrete dome was built under the emperor Hadrian, about 1,900 years ago, with no steel inside. What *holds* Roman concrete together?" bottom={150} size={46} />
    <Swipe />
    <Small left={260} text="Artist's impression (AI): the Pantheon dome being built, about 125 AD" />
  </Frame>
);

// 2. The clue nobody took seriously.
const S2: React.FC = () => (
  <Frame n={2}>
    <Photo src="img/roman-concrete/roman-concrete-piece.jpg" pos="50% 50%" />
    <Headline a="What's inside" b="Roman concrete?" />
    <Body text="Roman concrete is dotted with small *white lumps* of lime. Researchers long put them down to things like poor mixing or badly burnt lime." bottom={170} size={46} />
    <Small text="A piece of Roman concrete; its lime lumps aren't visible here · Photo: Tiia Monto, CC BY 4.0" />
  </Frame>
);

// 3. Two ways to mix: the book recipe against hot mixing. Flat diagram.
const S3: React.FC = () => (
  <Frame n={3} bg={COLOR.night}>
    <Headline a="Mixed" b="hot." />
    <Row y={350} label="THE BOOK RECIPE (VITRUVIUS)" chips={["Lime + water", "Slaked lime", "+ volcanic ash"]} />
    <Row y={600} label="HOT MIXING" chips={["Quicklime + dry ash", "+ water", "Over 200 °C in hot spots"]} lit />
    <Body text="A 2023 study argues the lumps are a sign of *hot mixing*: quicklime mixed straight in with volcanic ash, a reaction that can pass 200 °C in hot spots." bottom={130} size={42} />
    <Small text="simplified" />
  </Frame>
);

// 4. The proof: a Pompeii building site stopped by the eruption.
const S4: React.FC = () => (
  <Frame n={4}>
    <PhotoBand src="img/roman-concrete/pompeii-forum.jpg" top={290} />
    <Headline a="Caught" b="mid-job." />
    <Body text="In 79 AD, Vesuvius buried a building site in Pompeii in the middle of the job. Its dry piles of raw material show quicklime *already mixed* with volcanic ash, before any water was added." bottom={150} size={40} />
    <Small text="Pompeii's Forum and Vesuvius, not the building site · Photo: Gary Todd, public domain" />
  </Frame>
);

// 5. The mechanism, as three schematic panels.
const S5: React.FC = () => (
  <Frame n={5} bg={COLOR.night}>
    <Headline a="When it" b="cracks." />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g transform="translate(0 360)">
        <Panel x={45} step={1} />
        <Panel x={390} step={2} />
        <Panel x={735} step={3} />
      </g>
      <text x={195} y={730} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">1. Water gets in</text>
      <text x={540} y={730} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">2. Lime dissolves</text>
      <text x={885} y={730} fill={COLOR.highlight} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">3. Carbonate fills it</text>
    </svg>
    <Body text="The researchers propose that when water gets into a crack, it dissolves lime from the lumps, which re-forms as *calcium carbonate* and fills the crack." bottom={130} size={42} />
    <Small text="schematic, not to scale" />
  </Frame>
);

const Stat: React.FC<{ y: number; big: string; small: string; lit?: boolean }> = ({ y, big, small, lit }) => (
  <div style={{ position: "absolute", left: 56, right: 56, top: y, display: "flex", alignItems: "baseline", gap: 28, fontFamily: CAPTION, fontWeight: 900 }}>
    <span style={{ fontSize: 130, letterSpacing: "-0.04em", lineHeight: 1, whiteSpace: "nowrap", color: lit ? COLOR.ink : COLOR.white, background: lit ? COLOR.highlight : "transparent", padding: lit ? "0 18px" : 0 }}>{big}</span>
    <span style={{ fontSize: 44, color: COLOR.white, lineHeight: 1.1 }}>{small}</span>
  </div>
);

// 6. The lab test in numbers.
const S6: React.FC = () => (
  <Frame n={6} bg={COLOR.night}>
    <Headline a="The test:" b="it sealed." />
    <Stat y={330} big="0.5 mm" small="crack in a modern test mix" />
    <Stat y={510} big="1–3 wks" small="until the flow stopped" lit />
    <Stat y={690} big="No lumps" small="kept leaking" />
    <Body text="In a lab test, water was run through a crack about half a millimetre wide in a modern concrete made with quicklime, Roman-style. Within weeks, the crack filled with new mineral and the flow stopped. A sample made without lime lumps *kept letting water through*." bottom={130} size={36} />
    <Small text="Seymour et al., Science Advances 2023" />
  </Frame>
);

// 7. The caveats.
const S7: React.FC = () => (
  <Frame n={7}>
    <PhotoBand src="img/roman-concrete/pantheon-piazza.jpg" top={260} />
    <Headline a="Not the" b="whole story." />
    <Body text="The lumps are not the whole answer: leftover volcanic ash keeps reacting too. And the best-known Roman recipe, by Vitruvius, slakes the lime with water first, so *not every builder* worked the same way." bottom={150} size={40} />
    <Small text="The Pantheon, Rome · Photo: Warren LeMay, CC0" />
  </Frame>
);

// 8. The open question (Saawan's rule): no answer given.
const S8: React.FC = () => (
  <Frame n={8}>
    <Photo src="img/roman-concrete/dome-ceiling.jpg" pos="50% 40%" dim={0.6} />
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        top: 380,
        background: COLOR.white,
        padding: "40px 44px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: 76,
        lineHeight: 1.1,
        letterSpacing: "-0.02em",
        color: COLOR.ink,
      }}
    >
      Which building from today will still be <span style={{ background: COLOR.highlight, padding: "0 10px" }}>standing</span>{" "}
      <span style={{ color: COLOR.red }}>in 2,000 years?</span>
    </div>
    <Small text="The Pantheon, Rome · Photo: Szilas, CC0" />
  </Frame>
);

export const ROMAN_CONCRETE_SLIDES = [S1, S2, S3, S4, S5, S6, S7, S8].map((component, i) => ({
  id: `roman-concrete-${i + 1}`,
  component,
  width: W,
  height: H,
}));
