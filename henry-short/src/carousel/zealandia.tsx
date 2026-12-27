import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER } from "../fonts";

// "Zealandia, the continent hiding under the Pacific": a 7-slide carousel for Sat 2026-12-12 (Instagram,
// TikTok photo post, Facebook; square copies for a YouTube Community post). 1080x1350 stills, no voice-over.
// Short-hook style (Saawan, 2026-12-05). Every line of text is a line of script/zealandia.txt, sourced there.
//   npx remotion still zealandia-1 out-carousel/zealandia/01.png
// Pictures (public/img/zealandia/, all in public/SOURCES.json): three NASA photos, and seafloor maps made
// from the public-domain GEBCO grid with Natural Earth land (tools/zealandia_maps.py). Label positions are
// projected from longitude/latitude by that script (Web Mercator), then placed here.

const W = 1080;
const H = 1350;
const TOTAL = 7;

const Photo: React.FC<{ src: string; dim?: number }> = ({ src, dim = 0 }) => (
  <>
    <Img src={staticFile(`img/zealandia/${src}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35), transparent 26%, transparent 52%, rgba(0,0,0,0.82) 84%)" }} />
    {dim ? <AbsoluteFill style={{ background: `rgba(10,12,18,${dim})` }} /> : null}
  </>
);

const Headline: React.FC<{ a: string; b?: string; y?: number }> = ({ a, b, y = 72 }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      top: y,
      maxWidth: 880,
      background: COLOR.white,
      padding: "22px 36px",
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: 78,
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
const Body: React.FC<{ text: string; bottom?: number; size?: number }> = ({ text, bottom = 120, size = 46 }) => (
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
      bottom: 40,
      textAlign: "right",
      fontFamily: MARKER,
      fontSize: 28,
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
  <div style={{ position: "absolute", left: 56, bottom: 48, fontFamily: CAPTION, fontWeight: 900, fontSize: 34, color: COLOR.highlight, textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
    SWIPE →
  </div>
);

const Frame: React.FC<{ n: number; children: React.ReactNode; bg?: string }> = ({ n, children, bg = COLOR.ink }) => (
  <AbsoluteFill style={{ background: bg, overflow: "hidden" }}>
    {children}
    <Counter n={n} />
  </AbsoluteFill>
);

// A leader label: yellow dot on the place, thin white line, caps label with an optional sub-line.
const Leader: React.FC<{ at: [number, number]; to: [number, number]; text: string; sub?: string; align?: "left" | "right" }> = ({
  at,
  to,
  text,
  sub,
  align = "left",
}) => (
  <>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <line x1={at[0]} y1={at[1]} x2={to[0]} y2={to[1]} stroke={COLOR.white} strokeWidth={5} style={{ filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.6))" }} />
      <circle cx={at[0]} cy={at[1]} r={11} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} />
    </svg>
    <div
      style={{
        position: "absolute",
        top: to[1] - 30,
        ...(align === "left" ? { left: to[0] + 14 } : { right: W - to[0] + 14 }),
        textAlign: align,
        fontFamily: CAPTION,
        fontWeight: 900,
        color: COLOR.white,
        textShadow: `0 2px 10px ${COLOR.labelShadow}, 0 0 3px rgba(0,0,0,0.8)`,
        whiteSpace: "nowrap",
      }}
    >
      <div style={{ fontSize: 40, letterSpacing: "0.02em" }}>{text}</div>
      {sub ? <div style={{ fontSize: 30, opacity: 0.95 }}>{sub}</div> : null}
    </div>
  </>
);

const Tag: React.FC<{ x: number; y: number; text: string; size?: number }> = ({ x, y, text, size = 64 }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      transform: "translate(-50%, -50%)",
      background: COLOR.highlight,
      color: COLOR.ink,
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: size,
      letterSpacing: "0.04em",
      padding: "6px 22px",
      boxShadow: "0 4px 18px rgba(0,0,0,0.45)",
    }}
  >
    {text}
  </div>
);

const MAP_CREDIT = "Seafloor: GEBCO grid (public domain) · land: Natural Earth";

// 1. Hook: New Zealand from orbit. The continent's name and the fact that it is underwater are held back.
const S1: React.FC = () => (
  <Frame n={1}>
    <Photo src="viirs-nz.jpg" />
    <Headline a="A continent almost" b="nobody can point to." />
    <Body text="You've probably seen a *tiny* piece of it." bottom={150} size={48} />
    <Swipe />
    <Small left={300} text="New Zealand from orbit, Jan 2015 · NASA/Goddard/Suomi NPP" />
  </Frame>
);

// 2. The reveal: the left part of the map is drawn as a flat blue sea; the rest is the
// real seafloor.
const SPLIT = 400;
const S2: React.FC = () => (
  <Frame n={2}>
    <Img src={staticFile("img/zealandia/wide.jpg")} style={{ position: "absolute", inset: 0, width: W, height: H }} />
    <div style={{ position: "absolute", left: 0, top: 0, width: SPLIT, height: H, overflow: "hidden" }}>
      <Img src={staticFile("img/zealandia/wide_flat.jpg")} style={{ position: "absolute", left: 0, top: 0, width: W, height: H }} />
    </div>
    <div style={{ position: "absolute", left: SPLIT - 3, top: 0, width: 6, height: H, background: COLOR.white, boxShadow: "0 0 18px rgba(0,0,0,0.6)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.3), transparent 22%, transparent 60%, rgba(0,0,0,0.85) 86%)" }} />
    <div style={{ position: "absolute", left: SPLIT - 24, top: 330, transform: "translateX(-100%)", fontFamily: CAPTION, fontWeight: 900, fontSize: 30, color: COLOR.white, textAlign: "right", textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
      SEA DRAWN
      <br />
      FLAT
    </div>
    <div style={{ position: "absolute", left: SPLIT + 24, top: 330, fontFamily: CAPTION, fontWeight: 900, fontSize: 30, color: COLOR.white, textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
      THE REAL
      <br />
      SEAFLOOR
    </div>
    <Tag x={640} y={640} text="ZEALANDIA" />
    <Headline a="It's hiding" b="under the sea." />
    <Body text="The pale shape around New Zealand is *Zealandia*: about 4.9 million km² of continental crust." bottom={110} size={44} />
    <Small text={MAP_CREDIT} />
  </Frame>
);

// 3. 94% underwater: New Zealand and the drowned plateaus around it.
const S3: React.FC = () => (
  <Frame n={3}>
    <Photo src="nz.jpg" />
    <Leader at={[578, 726]} to={[700, 580]} text="NEW ZEALAND" sub="above water" />
    <Leader at={[200, 316]} to={[330, 420]} text="LORD HOWE RISE" sub="underwater" />
    <Leader at={[861, 783]} to={[880, 900]} text="CHATHAM RISE" sub="underwater" align="right" />
    <Leader at={[502, 1039]} to={[490, 985]} text="CAMPBELL PLATEAU" sub="underwater" align="right" />
    <Headline a="94% of it is" b="underwater." />
    <Body text="Only New Zealand, New Caledonia and a few small islands rise above the waves. Its most common depth is about *1.1 km* below sea level." bottom={100} size={40} />
    <Small text={MAP_CREDIT} />
  </Frame>
);

// 4. What makes it a continent.
const S4: React.FC = () => (
  <Frame n={4}>
    <Photo src="iss-tekapo.jpg" dim={0.15} />
    <Leader at={[210, 760]} to={[300, 600]} text="CONTINENTAL ROCK" sub="New Zealand's South Island" />
    <Headline a="So why call it" b="a continent?" />
    <Body text="Its rocks are continental: granite, limestone, schist, not just ocean-floor basalt. Its crust is thicker than ocean floor. It stands well above the seabed around it. And it is big and *separate*." bottom={100} size={38} />
    <Small text="Lake Tekapo, from the ISS, May 2024 · NASA" />
  </Frame>
);

// 5. The Cato Trough: 25 km from being part of Australia.
const S5: React.FC = () => (
  <Frame n={5}>
    <Photo src="cato.jpg" />
    <Tag x={170} y={980} text="AUSTRALIA" size={40} />
    <Tag x={860} y={560} text="ZEALANDIA" size={40} />
    <Leader at={[503, 746]} to={[560, 640]} text="CATO TROUGH" sub="3,600 m deep" />
    <Headline a="25 km from being" b="part of Australia." />
    <Body text="Here its edge comes within *25 km* of Australia's. A strip of ocean floor 3,600 m deep, the Cato Trough, keeps them apart. Without it, geologists say, Australia would just be 4.9 million km² bigger." bottom={100} size={38} />
    <Small text={MAP_CREDIT} />
  </Frame>
);

// 6. Why it sank: a simplified cross-section in three steps.
const Step: React.FC<{ y: number; label: string; w: number; t: number; drop: number }> = ({ y, label, w, t, drop }) => {
  const sea = y + 40;
  const cx = W / 2;
  return (
    <g>
      <rect x={60} y={sea} width={W - 120} height={110} fill="#1E5A8A" opacity={0.85} />
      <line x1={60} y1={sea} x2={W - 60} y2={sea} stroke={COLOR.white} strokeWidth={3} strokeDasharray="14 10" />
      <rect x={60} y={sea + 110} width={W - 120} height={30} fill="#3A2A22" />
      <path
        d={`M ${cx - w / 2} ${sea - 26 + drop + t} Q ${cx - w / 4} ${sea - 40 + drop} ${cx} ${sea - 46 + drop} Q ${cx + w / 4} ${sea - 40 + drop} ${cx + w / 2} ${sea - 26 + drop + t} L ${cx + w / 2 + 30} ${sea + 110} L ${cx - w / 2 - 30} ${sea + 110} Z`}
        fill="#D6C496"
      />
      <text x={70} y={y - 40} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={40}>
        {label}
      </text>
    </g>
  );
};

const S6: React.FC = () => (
  <Frame n={6} bg={COLOR.night}>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <Step y={385} label="1  Part of Gondwana" w={360} t={0} drop={-20} />
      <Step y={640} label="2  Stretched thin" w={680} t={30} drop={10} />
      <Step y={895} label="3  Cooled and sank" w={760} t={40} drop={70} />
      <g stroke={COLOR.highlight} strokeWidth={8} fill="none" strokeLinecap="round">
        <path d="M 150 710 L 70 710 M 95 690 L 70 710 L 95 730" />
        <path d="M 930 710 L 1010 710 M 985 690 L 1010 710 L 985 730" />
      </g>
      <text x={W - 70} y={413} textAnchor="end" fill={COLOR.white} fontFamily={MARKER} fontSize={30}>
        sea level
      </text>
    </svg>
    <Headline a="Why did" b="it sink?" />
    <Body text="It was part of the supercontinent Gondwana. Between about 105 and 85 million years ago, its crust was stretched *thin* before it broke away. The thinned crust cooled and sank." bottom={60} size={34} />
  </Frame>
);

// 7. The latest chapter, then the open question.
const S7: React.FC = () => (
  <Frame n={7}>
    <Photo src="landsat-new-caledonia.jpg" dim={0.45} />
    <Headline a="Its rock map was" b="finished in 2023." />
    <Body text="A geologist named it in 1995. In 2017 a team made the case that it is a continent. In 2023 geologists finished a first geological map of all of it, helped by rocks dredged up from the *seabed*." bottom={560} size={38} />
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        bottom: 130,
        background: COLOR.white,
        padding: "36px 40px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: 68,
        lineHeight: 1.1,
        letterSpacing: "-0.02em",
        color: COLOR.ink,
      }}
    >
      Should schools teach Zealandia <span style={{ color: COLOR.red }}>as a</span>{" "}
      <span style={{ background: COLOR.highlight, padding: "0 10px" }}>continent?</span>
    </div>
    <Small text="New Caledonia, another piece above water · Landsat 7, May 2001 · NASA" />
  </Frame>
);

export const ZEALANDIA_SLIDES = [S1, S2, S3, S4, S5, S6, S7].map((component, i) => ({
  id: `zealandia-${i + 1}`,
  component,
  width: W,
  height: H,
}));
