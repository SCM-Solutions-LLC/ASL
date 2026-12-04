import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { Leader } from "../brand/ui";
import { CAPTION, MARKER } from "../fonts";

// "Did the moai walk?" — an 8-slide carousel for Sat 2026-12-05 (Instagram, TikTok photo post,
// Facebook). 1080x1350 stills, no voice-over. Every line on a slide is a line of script/moai-walk.txt,
// sourced there and checked in factcheck/moai-walk.json (A1, A6, A7).
//   npx remotion still moai-walk-1 out-carousel/moai-walk/01.png
// Pictures are frames of the channel's own Blender render (public/img/moai-walk, own work), each marked
// "3D illustration". Brand: docs/brand.md (headline box, one yellow highlight, red second line).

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

// 1. The hook: the fallen road statues. The answer (walking) is held back to slides 2-4.
const S1: React.FC = () => (
  <Frame n={1}>
    <PhotoBand src="img/moai-walk/photo-fallen.jpg" top={250} />
    <Headline a="Why are so many" b="lying down?" />
    <Body text="Dozens of statues lie beside Easter Island's old roads from the quarry. Some archaeologists think they were dropped on the way. Their *shape* may give away how they travelled." bottom={150} size={46} />
    <Swipe />
    <Small left={260} text="A fallen moai, site not recorded · Photo: TravelingOtter, CC BY 2.0" />
  </Frame>
);

// 2. The islanders' own answer, as one word.
const S2: React.FC = () => (
  <Frame n={2}>
    <Photo src="img/moai-walk/render-26.jpg" pos="50% 40%" dim={0.55} />
    <Headline a="So how did" b="they move?" />
    <div style={{ position: "absolute", left: 56, right: 56, top: 470, fontFamily: CAPTION, fontWeight: 900, color: COLOR.white, textShadow: `0 2px 14px ${COLOR.labelShadow}` }}>
      <div style={{ fontSize: 52, lineHeight: 1.2 }}>Rapa Nui oral tradition says the statues</div>
      <div style={{ marginTop: 18 }}>
        <span style={{ background: COLOR.highlight, color: COLOR.ink, fontSize: 168, letterSpacing: "-0.03em", padding: "0 24px", textShadow: "none" }}>walked.</span>
      </div>
    </div>
    <Small text="Oral tradition as reported by Lipo & Hunt 2025, citing Métraux 1940 · 3D illustration, simplified: no lean" />
  </Frame>
);

// Outline of a statue, standing on y = 0, centred on x = 0, `lean` degrees forward (to the right).
const Statue: React.FC<{ x: number; y: number; base: number; shoulder: number; lean: number; h: number }> = ({ x, y, base, shoulder, lean, h }) => {
  const sh = h * 0.42; // shoulder line
  const d = `M ${-base / 2} 0 L ${-shoulder / 2} ${-sh} L ${-shoulder * 0.42} ${-h} L ${shoulder * 0.42} ${-h} L ${shoulder / 2} ${-sh} L ${base / 2} 0 Z`;
  return (
    <g transform={`translate(${x} ${y}) rotate(${lean})`}>
      <path d={d} fill="rgba(255,255,255,0.08)" stroke={COLOR.white} strokeWidth={6} strokeLinejoin="round" />
      <line x1={-shoulder / 2} y1={-sh} x2={shoulder / 2} y2={-sh} stroke={COLOR.white} strokeWidth={3} strokeDasharray="10 10" opacity={0.8} />
    </g>
  );
};

// 3. Built to lean: road statue against platform statue, flat diagram.
const S3: React.FC = () => (
  <Frame n={3} bg={COLOR.night}>
    <Headline a="Made" b="to lean?" />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <line x1={80} y1={930} x2={1000} y2={930} stroke={COLOR.white} strokeWidth={3} opacity={0.5} />
      <Statue x={220} y={930} base={190} shoulder={196} lean={10} h={500} />
      <Statue x={860} y={930} base={150} shoulder={210} lean={0} h={500} />
      <text x={220} y={990} fill={COLOR.highlight} fontFamily={CAPTION} fontWeight={900} fontSize={40} textAnchor="middle">ON THE ROAD</text>
      <text x={860} y={990} fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={40} textAnchor="middle">ON A PLATFORM</text>
    </svg>
    <Leader from={-30} x1={315} y1={925} x2={400} y2={800} label="Wide base" sub="≈ shoulder width" />
    <Leader from={-30} x1={300} y1={470} x2={420} y2={400} label="Leans" sub="forward" />
    <Body text="On average, the road statues have bases almost as wide as their shoulders, and they *lean forward*." bottom={130} size={44} />
    <Small text="not to scale" />
  </Frame>
);

// 4. The mechanism, as the channel's own 3D still.
const S4: React.FC = () => (
  <Frame n={4}>
    <Photo src="img/moai-thumb-rope.jpg" pos="40% 42%" />
    <Headline a="Lean it, rock it," b="and it steps." />
    <Leader from={-30} x1={110} y1={640} x2={140} y2={860} label="Side ropes" />
    <Leader from={-30} x1={760} y1={905} x2={800} y2={1010} label="Crews" />
    <Body text="Rocked side to side with ropes, a statue like that *steps forward*." bottom={130} size={50} />
    <Small text="3D illustration · simplified: no rear rope or lean" />
  </Frame>
);

// 5. The test, in numbers.
const Stat: React.FC<{ y: number; big: string; small: string; lit?: boolean }> = ({ y, big, small, lit }) => (
  <div style={{ position: "absolute", left: 56, right: 56, top: y, display: "flex", alignItems: "baseline", gap: 28, fontFamily: CAPTION, fontWeight: 900 }}>
    <span style={{ fontSize: 150, letterSpacing: "-0.04em", lineHeight: 1, color: lit ? COLOR.ink : COLOR.white, background: lit ? COLOR.highlight : "transparent", padding: lit ? "0 18px" : 0 }}>{big}</span>
    <span style={{ fontSize: 46, color: COLOR.white, lineHeight: 1.1 }}>{small}</span>
  </div>
);

const S5: React.FC = () => (
  <Frame n={5} bg={COLOR.night}>
    <Headline a="The test:" b="40 minutes." />
    <Stat y={340} big="18" small="people on the ropes" />
    <Stat y={540} big="4.35 t" small="scaled-down copy" />
    <Stat y={740} big="100 m" small="in 40 minutes" lit />
    <Body text="In a test, eighteen people walked a scaled-down copy weighing 4.35 tonnes a hundred metres in forty minutes. The original statue it copies is *7.35 metres* tall." bottom={130} size={40} />
    <Small text="Lipo & Hunt, J. Archaeol. Sci. 2025" />
  </Frame>
);

// 6. What changed on arrival.
const S6: React.FC = () => (
  <Frame n={6}>
    <Photo src="img/moai-walk/photo-tongariki.jpg" pos="8% 50%" />
    <Headline a="On the platform," b="a different shape." />
    <Leader from={-30} x1={518} y1={405} x2={640} y2={365} label="Eye sockets" sub="carved last" />
    <Body
      text="The statues on the platforms were made to stand straight, and on average their bases are narrower than their shoulders. Eye sockets were carved only once a statue stood on its platform. *None* of the road statues have them."
      bottom={130}
      size={42}
    />
    <Small text="Ahu Tongariki · Photo: Arian Zwegers, CC BY 2.0 (cropped)" />
  </Frame>
);

// 7. The other side.
const S7: React.FC = () => (
  <Frame n={7}>
    <Photo src="img/moai-walk/render-62.jpg" pos="50% 35%" dim={0.25} />
    <Headline a="Not everyone" b="agrees." />
    <Body text="Two archaeologists argue the shape built for walking was carved away at the end of the journey. Other scholars reject the walking idea. Some think many road statues were set up along the roads *on purpose*." bottom={130} size={46} />
    <Small text="3D illustration · positions illustrative" />
  </Frame>
);

// 8. The open question (Saawan's rule b): no answer given.
const S8: React.FC = () => (
  <Frame n={8}>
    <Photo src="img/moai-walk/render-26.jpg" pos="50% 55%" dim={0.6} />
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        top: 360,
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
      If the statues could <span style={{ background: COLOR.highlight, padding: "0 10px" }}>walk</span>,{" "}
      <span style={{ color: COLOR.red }}>why were dozens left lying by the road?</span>
    </div>
    <Small text="3D illustration · simplified: no lean" />
  </Frame>
);

export const MOAI_WALK_SLIDES = [S1, S2, S3, S4, S5, S6, S7, S8].map((component, i) => ({
  id: `moai-walk-${i + 1}`,
  component,
  width: W,
  height: H,
}));
