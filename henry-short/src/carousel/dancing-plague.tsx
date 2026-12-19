import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER } from "../fonts";

// "The dancing plague of 1518" — a 6-slide carousel for Sat 2026-12-05 (Instagram, TikTok photo post,
// Facebook). 1080x1350 stills, no voice-over. Short-hook style (Saawan, 2026-12-05): slide 1 is a headline
// and one short line. Every body line is a line of script/dancing-plague.txt, sourced there.
//   npx remotion still dancing-plague-1 out-carousel/dancing-plague/01.png
// Images: public-domain artworks from Wikimedia Commons, credited on each slide, declared in public/SOURCES.json.

const W = 1080;
const H = 1350;
const TOTAL = 6;

// Images (public/img/dancing-plague/). Null until fetched: the slide falls back to a dark card.
const IMG: Record<string, string | null> = {
  hook: "img/dancing-plague/hondius-bridge.jpg",
  start: "img/dancing-plague/strasbourg-1572.jpg",
  spread: "img/dancing-plague/hondius-epileptics.jpg",
  cure: "img/dancing-plague/hondius-bagpipers.jpg",
  end: "img/dancing-plague/saint-vitus-1.jpg",
  why: "img/dancing-plague/churchyard-dance.jpg",
};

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



const CREDIT: Record<string, string> = {
  hook: "Dancers at Molenbeek, 1564 (a later outbreak) · Hondius after Bruegel, 1642 · CC0",
  start: "Strasbourg, 1572 · Braun & Hogenberg · public domain",
  spread: "Molenbeek, 1564 (a later outbreak), dancers held by helpers · Hondius after Bruegel, 1642 · CC0",
  cure: "Bagpipers at Molenbeek, 1564 (a later outbreak) · Hondius after Bruegel, 1642 · CC0",
  end: "Saint Vitus · Master of Messkirch, about 1535 · public domain",
  why: "Dancing among the graves · German engraving, about 1600 · public domain",
};

// A landscape artwork is shown whole in a band (`band` = top offset); otherwise it fills the slide.
const Bg: React.FC<{ k: string; pos?: string; dim?: number; band?: number }> = ({ k, pos, dim, band }) => {
  const src = IMG[k];
  if (!src) return <AbsoluteFill style={{ background: COLOR.night }} />;
  return band !== undefined ? <PhotoBand src={src} top={band} /> : <Photo src={src} pos={pos} dim={dim} />;
};

// 1. Hook: the cure is held back as the surprise; what caused it is held back to slide 6.
const S1: React.FC = () => (
  <Frame n={1}>
    <Bg k="hook" />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.55) 10%, rgba(0,0,0,0.4) 46%, transparent 58%)" }} />
    <Headline a="A dancing plague hit a city." b="Doctors' cure: more dancing." y={72} />
    <Body text="It really happened, and nobody is *sure* why." bottom={760} size={46} />
    <Swipe />
    <Small left={260} text={CREDIT.hook} />
  </Frame>
);

// 2. One woman.
const S2: React.FC = () => (
  <Frame n={2}>
    <Bg k="start" band={300} />
    <Headline a="It started with" b="one woman." />
    <Body text="Strasbourg, July 1518. A woman started dancing in the street outside her home. She kept going for *days*." bottom={150} size={46} />
    <Small text={CREDIT.start} />
  </Frame>
);

// 3. It spreads.
const S3: React.FC = () => (
  <Frame n={3}>
    <Bg k="spread" />
    <Headline a="Then it" b="spread." />
    <Body text="Within days, more than 30 people had joined in. One family chronicle says it reached *400*." bottom={150} size={46} />
    <Small text={CREDIT.spread} />
  </Frame>
);

// 4. The cure.
const S4: React.FC = () => (
  <Frame n={4}>
    <Bg k="cure" band={260} />
    <Headline a="The cure made" b="it worse." />
    <Body text="Doctors blamed ‘overheated blood’. The city built stages, paid musicians and brought in *healthy* dancers to keep them going. More people joined." bottom={150} size={46} />
    <Small text={CREDIT.cure} />
  </Frame>
);

// 5. How it ended, and the death-toll caveat.
const S5: React.FC = () => (
  <Frame n={5}>
    <Bg k="end" pos="50% 12%" />
    <Headline a="Then came" b="the ban." />
    <Body text="The city banned almost all music and dancing. The worst cases were taken to a saint's shrine and given red shoes. By September it had faded. Later chronicles claim *deaths*; the city's own 1518 records mention none." bottom={150} size={40} />
    <Small text={CREDIT.end} />
  </Frame>
);

// 6. The best explanation, then the open question.
const S6: React.FC = () => (
  <Frame n={6}>
    <Bg k="why" dim={0.5} />
    <Headline a="The leading" b="theory?" />
    <Body text="A historian argues it was mass hysteria, brought on by famine, disease and fear of an *angry saint*." bottom={700} size={44} />
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        bottom: 160,
        background: COLOR.white,
        padding: "36px 40px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: 70,
        lineHeight: 1.1,
        letterSpacing: "-0.02em",
        color: COLOR.ink,
      }}
    >
      Could a dancing plague <span style={{ background: COLOR.highlight, padding: "0 10px" }}>happen</span>{" "}
      <span style={{ color: COLOR.red }}>today?</span>
    </div>
    <Small text={CREDIT.why} />
  </Frame>
);

export const DANCING_PLAGUE_SLIDES = [S1, S2, S3, S4, S5, S6].map((component, i) => ({
  id: `dancing-plague-${i + 1}`,
  component,
  width: W,
  height: H,
}));
