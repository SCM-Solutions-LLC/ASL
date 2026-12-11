import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER, SERIF } from "../fonts";

// "The island on the map that was never there" (Sandy Island): a 7-slide carousel for Sat 2026-12-19
// (Instagram, TikTok photo post, Facebook; square copies for a YouTube Community post). 1080x1350 stills,
// no voice-over, short-hook style (Saawan, 2026-12-05). Every line of text is a line of
// script/sandy-island.txt, sourced there.
//   npx remotion still sandy-island-1 out-carousel/sandy-island/01.png
// Pictures (public/img/sandy-island/, all in public/SOURCES.json): seafloor maps drawn from the public-domain
// GEBCO grid with Natural Earth land (tools/sandy_island_maps.py, which also prints every label position
// below, projected from longitude/latitude), and one NASA MODIS image of a pumice raft.

const W = 1080;
const H = 1350;
const TOTAL = 7;

// Sandy Island as the old data sets drew it: ~25 km by ~5 km (Seton et al., Eos 2013), centred near
// 19.15°S 159.93°E. Positions on spot.jpg from tools/sandy_island_maps.py: centre (540, 615), 10.87 px/km.
const ISLE = { x: 540, y: 615, pxPerKm: 10.87 };
const islandPath = () => {
  const { x, y, pxPerKm: k } = ISLE;
  const h = 12.5 * k; // half of 25 km
  const w = 2.5 * k; // half of 5 km
  return [
    `M ${x + 0.1 * w} ${y - h}`,
    `C ${x + 0.9 * w} ${y - 0.8 * h} ${x + 1.1 * w} ${y - 0.35 * h} ${x + 0.95 * w} ${y}`,
    `C ${x + 0.85 * w} ${y + 0.4 * h} ${x + 0.9 * w} ${y + 0.8 * h} ${x + 0.2 * w} ${y + h}`,
    `C ${x - 0.6 * w} ${y + 0.85 * h} ${x - 1.05 * w} ${y + 0.45 * h} ${x - 0.95 * w} ${y + 0.05 * h}`,
    `C ${x - 0.9 * w} ${y - 0.4 * h} ${x - 0.8 * w} ${y - 0.85 * h} ${x + 0.1 * w} ${y - h} Z`,
  ].join(" ");
};

const Photo: React.FC<{ src: string; dim?: number }> = ({ src, dim = 0 }) => (
  <>
    <Img src={staticFile(`img/sandy-island/${src}`)} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
    <AbsoluteFill style={{ background: "linear-gradient(rgba(0,0,0,0.35), transparent 26%, transparent 55%, rgba(0,0,0,0.82) 86%)" }} />
    {dim ? <AbsoluteFill style={{ background: `rgba(10,12,18,${dim})` }} /> : null}
  </>
);

const Headline: React.FC<{ a: string; b?: string; y?: number; size?: number }> = ({ a, b, y = 72, size = 78 }) => (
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
      fontSize: size,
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
const Body: React.FC<{ text: string; bottom?: number; size?: number }> = ({ text, bottom = 120, size = 44 }) => (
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
      fontSize: 26,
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
const Leader: React.FC<{ at: [number, number]; to: [number, number]; text: string; sub?: string; align?: "left" | "right"; dot?: boolean }> = ({
  at,
  to,
  text,
  sub,
  align = "left",
  dot = true,
}) => (
  <>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <line x1={at[0]} y1={at[1]} x2={to[0]} y2={to[1]} stroke={COLOR.white} strokeWidth={5} style={{ filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.6))" }} />
      {dot ? <circle cx={at[0]} cy={at[1]} r={11} fill={COLOR.highlight} stroke={COLOR.ink} strokeWidth={3} /> : null}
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

const MAP_CREDIT = "Seafloor: GEBCO grid (public domain) · land: Natural Earth";

// 1. Hook: the island as the maps drew it. What the ship found is held back.
const S1: React.FC = () => (
  <Frame n={1}>
    <Photo src="spot.jpg" />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <path d={islandPath()} fill="#050505" stroke="rgba(255,255,255,0.25)" strokeWidth={2} />
    </svg>
    <div
      style={{
        position: "absolute",
        left: ISLE.x + 52,
        top: ISLE.y - 24,
        fontFamily: CAPTION,
        fontWeight: 700,
        fontSize: 40,
        color: COLOR.white,
        textShadow: "0 1px 4px rgba(0,0,0,0.9)",
      }}
    >
      Sandy Island
    </div>
    <Headline a="This 'island' was on Google Earth." b="Then a ship sailed past the spot." size={64} />
    <Swipe />
    <Small left={360} text="Island outline approximate (25 × 5 km, as reported) · seafloor: GEBCO grid" />
  </Frame>
);

// 2. Where it was.
const S2: React.FC = () => (
  <Frame n={2}>
    <Photo src="region.jpg" />
    <Leader at={[659, 554]} to={[560, 450]} text="SANDY ISLAND" sub="25 km long" align="right" />
    <Leader at={[995, 688]} to={[860, 790]} text="NEW CALEDONIA" align="right" />
    <div style={{ position: "absolute", left: 40, top: 860, fontFamily: CAPTION, fontWeight: 900, fontSize: 40, letterSpacing: "0.02em", color: COLOR.white, textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>
      AUSTRALIA
    </div>
    <Headline a="25 km long, out" b="in the Coral Sea." />
    <Body text="It sat about *500 km* northwest of New Caledonia, in the data sets scientists use to map the planet. Google Earth showed it too." bottom={110} size={40} />
    <Small text={MAP_CREDIT} />
  </Frame>
);

// 3. Where it came from: an 1876 sighting, a 1908 chart. Map in old-chart colours (own work).
const S3: React.FC = () => (
  <Frame n={3}>
    <Photo src="chart.jpg" />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <ellipse cx={659} cy={554} rx={7} ry={20} fill="#3b2a18" />
    </svg>
    <div style={{ position: "absolute", left: 682, top: 516, fontFamily: SERIF, fontStyle: "italic", fontSize: 44, color: "#3b2a18" }}>
      Sandy I. <span style={{ fontStyle: "normal", fontSize: 34 }}>(E.D.)</span>
    </div>
    <Headline a="It began with" b="a whaling ship." />
    <Body text="In 1876 the whaler Velocity reportedly sighted an island here. A British chart drew it in 1908. Later charts marked it E.D.: *existence doubtful*." bottom={110} size={40} />
    <Small text="Map in old-chart colours · seafloor: GEBCO · land: Natural Earth" />
  </Frame>
);

// 4. The reveal.
const S4: React.FC = () => (
  <Frame n={4}>
    <Photo src="spot.jpg" />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <path d={islandPath()} fill="none" stroke={COLOR.white} strokeWidth={5} strokeDasharray="16 12" style={{ filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.7))" }} />
    </svg>
    <Leader at={[ISLE.x - 26, ISLE.y - 70]} to={[500, 450]} text="WHERE MAPS DREW IT" dot={false} align="right" />
    <Headline a="October 2012:" b="nothing there." />
    <Body text="The research ship Southern Surveyor passed about 5 km south of it. The crew looked out where the island should be: *open ocean*." bottom={110} size={40} />
    <Small text="Seafloor: GEBCO grid (public domain)" />
  </Frame>
);

// 5. How deep: a simplified cross-section, depths to scale (0.5 px per metre).
const SURF = 370;
const PXM = 0.5;
const SEABED = SURF + 1400 * PXM;
const S5: React.FC = () => {
  const bx = 640; // Burj Khalifa centre
  const top = SEABED - 828 * PXM;
  const burj = `M ${bx - 46} ${SEABED} L ${bx - 40} ${top + 300} L ${bx - 28} ${top + 300} L ${bx - 24} ${top + 170} L ${bx - 14} ${top + 170} L ${bx - 10} ${top + 70} L ${bx - 3} ${top + 70} L ${bx} ${top} L ${bx + 3} ${top + 70} L ${bx + 10} ${top + 70} L ${bx + 14} ${top + 170} L ${bx + 24} ${top + 170} L ${bx + 28} ${top + 300} L ${bx + 40} ${top + 300} L ${bx + 46} ${SEABED} Z`;
  const ticks = [0, 500, 1000, 1400];
  return (
    <Frame n={5} bg={COLOR.night}>
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="sea" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#2a74a8" />
            <stop offset="1" stopColor="#0b2747" />
          </linearGradient>
        </defs>
        <rect x={0} y={SURF} width={W} height={SEABED - SURF + 40} fill="url(#sea)" />
        <path d={`M 0 ${SEABED + 8} Q 200 ${SEABED - 14} 420 ${SEABED + 2} T 820 ${SEABED - 6} T ${W} ${SEABED + 6} L ${W} ${H} L 0 ${H} Z`} fill="#3a2a22" />
        <line x1={0} y1={SURF} x2={W} y2={SURF} stroke={COLOR.white} strokeWidth={3} />
        {/* the island as drawn, on the surface, crossed out */}
        <rect x={250} y={SURF - 18} width={260} height={18} fill="#050505" stroke="rgba(255,255,255,0.4)" />
        <line x1={240} y1={SURF - 34} x2={520} y2={SURF + 16} stroke={COLOR.red} strokeWidth={7} />
        <path d={burj} fill="#c9d3dc" opacity={0.92} />
        {ticks.map((t) => (
          <g key={t}>
            <line x1={W - 120} y1={SURF + t * PXM} x2={W - 90} y2={SURF + t * PXM} stroke={COLOR.white} strokeWidth={3} />
            <text x={W - 130} y={SURF + t * PXM + (t === 0 ? 40 : 11)} textAnchor="end" fill={COLOR.white} fontFamily={CAPTION} fontWeight={900} fontSize={30}>
              {t === 0 ? "0 m" : `${t.toLocaleString("en-US")} m`}
            </text>
          </g>
        ))}
        <line x1={W - 90} y1={SURF} x2={W - 90} y2={SEABED} stroke={COLOR.white} strokeWidth={3} />
      </svg>
      <div style={{ position: "absolute", left: 250, top: SURF - 80, fontFamily: MARKER, fontSize: 32, color: COLOR.white }}>the island on the maps</div>
      <div style={{ position: "absolute", left: bx + 60, top: top + 10, fontFamily: CAPTION, fontWeight: 900, fontSize: 32, lineHeight: 1.1, color: COLOR.white, textShadow: `0 1px 6px ${COLOR.labelShadow}` }}>
        Burj Khalifa
        <br />
        <span style={{ fontSize: 28, opacity: 0.9 }}>828 m</span>
      </div>
      <Headline a="Under the 'island':" b="1,400 m of water." size={70} />
      <Body text="Depths measured there are more than 1,400 m. Sink the Burj Khalifa on the spot and its tip would still be over *550 m* underwater." bottom={50} size={36} />
    </Frame>
  );
};

// 6. The twist: sea charts had dropped it long before; the digital world map had not.
const Box: React.FC<{ x: number; y: number; w: number; title: string; sub: string; tone: "plain" | "good" | "bad" }> = ({ x, y, w, title, sub, tone }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      width: w,
      boxSizing: "border-box",
      padding: "18px 22px",
      background: tone === "good" ? "#1f4d36" : tone === "bad" ? "#5a1f17" : "#1d2738",
      border: `3px solid ${tone === "good" ? "#5fd08f" : tone === "bad" ? COLOR.red : "rgba(255,255,255,0.5)"}`,
      fontFamily: CAPTION,
      color: COLOR.white,
    }}
  >
    <div style={{ fontWeight: 900, fontSize: 32, lineHeight: 1.12 }}>{title}</div>
    <div style={{ fontWeight: 600, fontSize: 26, lineHeight: 1.2, marginTop: 6, opacity: 0.92 }}>{sub}</div>
  </div>
);

const S6: React.FC = () => (
  <Frame n={6} bg={COLOR.night}>
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <g stroke={COLOR.highlight} strokeWidth={6} fill="none" strokeLinecap="round">
        <path d="M 540 478 L 540 510 L 290 510 L 290 552 M 274 538 L 290 554 L 306 538" />
        <path d="M 540 510 L 790 510 L 790 552 M 774 538 L 790 554 L 806 538" />
        <path d="M 790 712 L 790 752 M 774 738 L 790 754 L 806 738" />
      </g>
    </svg>
    <Box x={300} y={368} w={480} title="1908: a sea chart draws it" sub="from the 1876 sighting" tone="plain" />
    <Box x={60} y={560} w={460} title="Sea charts" sub="France removed it in 1974, Australia in 1985" tone="good" />
    <Box x={560} y={560} w={460} title="Digital world coastline" sub="made by digitising old paper charts: it stayed" tone="bad" />
    <Box x={560} y={760} w={460} title="Copied into" sub="seafloor maps and satellite data sets" tone="bad" />
    <Headline a="Sailors already knew." b="Computers didn't." size={70} />
    <Body text="Sea charts had dropped it decades earlier. But one error in a digital coastline spread into the data built on it. After 2012 they were *corrected*." bottom={60} size={36} />
  </Frame>
);

// 7. What did the whalers see? Then the open question.
const S7: React.FC = () => (
  <Frame n={7}>
    <Photo src="pumice-raft.jpg" dim={0.25} />
    <Leader at={[530, 656]} to={[640, 560]} text="PUMICE RAFT" sub="Havre volcano, 2012" />
    <Headline a="So what did" b="the whalers see?" />
    <Body text="Maybe a navigation mistake. Or, one idea goes, a raft of floating volcanic rock like this one. Pumice from a 2001 eruption near Tonga drifted within *20 km* of the spot." bottom={420} size={36} />
    <div
      style={{
        position: "absolute",
        left: 56,
        right: 56,
        bottom: 120,
        background: COLOR.white,
        padding: "34px 40px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: 66,
        lineHeight: 1.1,
        letterSpacing: "-0.02em",
        color: COLOR.ink,
      }}
    >
      What else on our maps <span style={{ color: COLOR.red }}>might</span>{" "}
      <span style={{ background: COLOR.highlight, padding: "0 10px" }}>not exist?</span>
    </div>
    <Small text="Pumice raft near the Kermadec Islands, 28 July 2012 · NASA Earth Observatory (MODIS)" />
  </Frame>
);

export const SANDY_ISLAND_SLIDES = [S1, S2, S3, S4, S5, S6, S7].map((component, i) => ({
  id: `sandy-island-${i + 1}`,
  component,
  width: W,
  height: H,
}));
