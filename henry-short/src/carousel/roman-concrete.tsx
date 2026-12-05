import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER } from "../fonts";

// "Pompeii's unfinished building site" (Roman concrete) — a 6-slide carousel for Sat 2026-12-05 (Instagram, TikTok photo
// post, Facebook). 1080x1350 stills, no voice-over. Every body line is a line of script/roman-concrete.txt,
// sourced there and checked in factcheck/roman-concrete.json (A1, A6, A7).
//   npx remotion still roman-concrete-1 out-carousel/roman-concrete/01.png
// Photos: Wikimedia Commons (PD, CC0, CC BY), credited on each slide and declared in public/SOURCES.json.
// Brand: docs/brand.md (headline box, one yellow highlight, red second line).

const W = 1080;
const H = 1350;
const TOTAL = 6;

// Slide 1 picture: AI recreation of a building site (kit_src/roman-concrete-pompeii/README.md).
const SITE_IMG = "img/roman-concrete/pompeii-site-recreation.jpg";
const SITE_CREDIT = "Artist's impression (AI) of a Pompeii building site, 79 AD · from a photo by RealCarlo, CC BY 2.0";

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

// 1. The hook: a building site abandoned mid-job. What the pile shows is held back to slide 4.
const S1: React.FC = () => (
  <Frame n={1}>
    <Img src={staticFile(SITE_IMG)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.55) 10%, rgba(0,0,0,0.4) 38%, transparent 52%, transparent 86%, rgba(0,0,0,0.6))" }} />
    <Headline a="Abandoned" b="mid-job." y={72} />
    <Body text="In 79 AD, Vesuvius buried a Pompeii house halfway through a rebuild. The builders' piles are still there, and one of them goes against the *famous* Roman recipe." bottom={790} size={42} />
    <Swipe />
    <Small left={260} text={SITE_CREDIT} />
  </Frame>
);

// 2. What the dig found.
const S2: React.FC = () => (
  <Frame n={2}>
    <PhotoBand src="img/roman-concrete/ix10-black-room.jpg" top={300} />
    <Headline a="Frozen" b="mid-shovel." />
    <Body text="Dug up in 2023: a half-built wall, stacked stone blocks, roof tiles sorted for reuse, and a heap of dry mix with a *shovel's imprint* in it. The house was still being fixed after an earthquake 17 years earlier." bottom={150} size={40} />
    <Small text="A painted room in the same city block, not the building site · Photo: Chappsnet, CC BY-SA 4.0" />
  </Frame>
);

// 3. The book recipe. Flat diagram.
const S3: React.FC = () => (
  <Frame n={3} bg={COLOR.night}>
    <Img src={staticFile("img/roman-concrete/vitruvius-portrait.jpg")} style={{ position: "absolute", right: 0, top: 0, height: "100%", width: "62%", objectFit: "cover", objectPosition: "50% 30%", opacity: 0.55 }} />
    <AbsoluteFill style={{ background: `linear-gradient(90deg, ${COLOR.night} 38%, rgba(15,20,32,0.2) 75%, rgba(15,20,32,0.6))` }} />
    <AbsoluteFill style={{ background: `linear-gradient(transparent 55%, ${COLOR.night} 85%)` }} />
    <Headline a="The book says:" b="soak it first." />
    <Row y={430} label="THE BOOK RECIPE (VITRUVIUS)" chips={["Lime + water", "Slaked lime", "+ volcanic ash"]} lit />
    <Body text="Vitruvius, a Roman engineer whose handbook survives, says to soak the lime in water first, then mix it with *volcanic ash*." bottom={150} size={46} />
    <Small text="Diagram simplified · Vitruvius: imagined likeness, 19th-century engraving, public domain" />
  </Frame>
);

// 4. The pile: hot mixing. Flat diagram, book recipe dimmed above it.
const S4: React.FC = () => (
  <Frame n={4} bg={COLOR.night}>
    <Headline a="The pile says:" b="mix it dry." />
    <Row y={350} label="THE BOOK RECIPE" chips={["Lime + water", "Slaked lime", "+ volcanic ash"]} />
    <Row y={600} label="THE POMPEII PILE: HOT MIXING" chips={["Quicklime + dry ash", "+ water", "Over 200 °C in hot spots"]} lit />
    <Body text="The pile held small chunks of *quicklime* mixed dry with volcanic ash, ready for water. Add it and the mix heats up, past 200 °C in hot spots." bottom={140} size={42} />
    <Small text="simplified" />
  </Frame>
);

// 5. Why it matters: the crack-healing mechanism plus the lab result.
const S5: React.FC = () => (
  <Frame n={5} bg={COLOR.night}>
    <Headline a="Then it" b="heals itself." />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g transform="translate(0 340)">
        <Panel x={45} step={1} />
        <Panel x={390} step={2} />
        <Panel x={735} step={3} />
      </g>
      <text x={195} y={710} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">1. Water gets in</text>
      <text x={540} y={710} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">2. Lime dissolves</text>
      <text x={885} y={710} fill={COLOR.highlight} fontFamily={CAPTION} fontWeight={900} fontSize={34} textAnchor="middle">3. Mineral fills it</text>
    </svg>
    <Body text="Hot mixing leaves white lumps of lime in the concrete. In a lab test on modern concrete made Roman-style, a 0.5 mm crack filled with new mineral and *stopped leaking* within 1 to 3 weeks." bottom={130} size={40} />
    <Small text="schematic, not to scale · Seymour et al., Science Advances 2023" />
  </Frame>
);

// 6. The open question (Saawan's rule): no answer given.
const S6: React.FC = () => (
  <Frame n={6}>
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
    <Body text="The Pantheon's dome in Rome is Roman concrete with no steel inside. It has stood for about *1,900 years*." bottom={130} size={40} />
    <Small text="The Pantheon, Rome · Photo: Szilas, CC0" />
  </Frame>
);

export const ROMAN_CONCRETE_SLIDES = [S1, S2, S3, S4, S5, S6].map((component, i) => ({
  id: `roman-concrete-${i + 1}`,
  component,
  width: W,
  height: H,
}));
