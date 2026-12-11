import React from "react";
import { AbsoluteFill, Img, staticFile } from "remotion";
import { COLOR } from "../brand/tokens";
import { CAPTION, MARKER, SERIF } from "../fonts";
import { Diorama, ISLAND_WORLD, TOWER_TOP_WORLD, project } from "./sandy-island-3d";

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

// A yellow tag naming a panel ("ON THE MAP" / "IN REAL LIFE").
const Tag: React.FC<{ text: string; x: number; y: number; tone?: "yellow" | "white" }> = ({ text, x, y, tone = "yellow" }) => (
  <div
    style={{
      position: "absolute",
      left: x,
      top: y,
      background: tone === "yellow" ? COLOR.highlight : COLOR.white,
      color: COLOR.ink,
      padding: "8px 18px",
      fontFamily: CAPTION,
      fontWeight: 900,
      fontSize: 38,
      letterSpacing: "0.03em",
    }}
  >
    {text}
  </div>
);

// 1. Hook: the same spot twice, as the maps drew it and as it really is. Why it was on the maps is held back.
const A_TOP = 300;
const A_H = 440;
const B_TOP = A_TOP + A_H + 12;
const B_H = H - B_TOP;
const S1_CAM: [number, number, number] = [34, 21, 43];
const S1_LOOK: [number, number, number] = [0, -7, 3];
const S1_FOV = 36;
const S1: React.FC = () => {
  const [ox, oy] = project(ISLAND_WORLD, S1_CAM, S1_LOOK, S1_FOV, W, B_H);
  const shift = A_H / 2 - ISLE.y; // centre the island in the top panel
  return (
    <Frame n={1}>
      <div style={{ position: "absolute", left: 0, top: A_TOP, width: W, height: A_H, overflow: "hidden" }}>
        <div style={{ position: "absolute", left: 0, top: shift, width: W, height: H }}>
          <Img src={staticFile("img/sandy-island/spot.jpg")} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover" }} />
          <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
            <path d={islandPath()} fill="#050505" stroke="rgba(255,255,255,0.4)" strokeWidth={2} />
          </svg>
          <div style={{ position: "absolute", left: ISLE.x + 52, top: ISLE.y - 28, fontFamily: CAPTION, fontWeight: 900, fontSize: 44, color: COLOR.white, textShadow: "0 2px 8px rgba(0,0,0,0.9)" }}>
            Sandy Island
          </div>
        </div>
        <Tag text="ON THE MAP" x={40} y={24} />
      </div>
      <div style={{ position: "absolute", left: 0, top: B_TOP, width: W, height: B_H, overflow: "hidden", background: "radial-gradient(circle at 50% 40%, #22324d, #0b0f18 75%)" }}>
        <Diorama width={W} height={B_H} cam={S1_CAM} look={S1_LOOK} fov={S1_FOV} isle="ghost" />
        <svg width={W} height={B_H} style={{ position: "absolute", inset: 0 }}>
          <line x1={ox + 40} y1={oy - 10} x2={ox + 150} y2={oy - 80} stroke={COLOR.white} strokeWidth={4} />
        </svg>
        <div style={{ position: "absolute", left: ox + 160, top: oy - 122, fontFamily: CAPTION, fontWeight: 900, fontSize: 36, lineHeight: 1.1, color: COLOR.white, textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>
          SAME SPOT:
          <br />
          <span style={{ color: COLOR.highlight }}>open ocean</span>
        </div>
        <Tag text="IN REAL LIFE" x={40} y={24} tone="white" />
        <AbsoluteFill style={{ background: "linear-gradient(transparent 62%, rgba(0,0,0,0.85))" }} />
      </div>
      <Headline a="This island was on Google Earth." b="It doesn't exist." y={48} size={58} />
      <Body text="So how did it stay on maps for *100+ years?*" bottom={104} size={44} />
      <Swipe />
      <Small left={420} text="Outline approximate · seafloor: GEBCO" />
    </Frame>
  );
};

// 2. Where it was.
const S2: React.FC = () => (
  <Frame n={2}>
    <Photo src="region.jpg" />
    <Leader at={[659, 554]} to={[560, 450]} text="SANDY ISLAND" sub="25 km long" align="right" />
    <Leader at={[995, 688]} to={[860, 790]} text="NEW CALEDONIA" align="right" />
    <div style={{ position: "absolute", left: 40, top: 860, fontFamily: CAPTION, fontWeight: 900, fontSize: 40, letterSpacing: "0.02em", color: COLOR.white, textShadow: `0 2px 10px ${COLOR.labelShadow}` }}>
      AUSTRALIA
    </div>
    <Headline a="25 km long, out" b="in the Coral Sea." size={74} />
    <Body text="About 500 km from New Caledonia. Scientists' world maps showed it. So did *Google Earth*." bottom={110} size={46} />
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
    <Body text="1876: a whaling ship reports an island here. 1908: a British chart draws it. Later charts add *existence doubtful*." bottom={110} size={46} />
    <Small text="Map in old-chart colours · seafloor: GEBCO · land: Natural Earth" />
  </Frame>
);

// 4. The reveal.
const S4: React.FC = () => (
  <Frame n={4}>
    <Photo src="spot.jpg" />
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <path d={islandPath()} fill="none" stroke={COLOR.white} strokeWidth={7} strokeDasharray="18 12" style={{ filter: "drop-shadow(0 1px 3px rgba(0,0,0,0.7))" }} />
    </svg>
    <Leader at={[ISLE.x - 26, ISLE.y - 70]} to={[500, 450]} text="WHERE MAPS DREW IT" sub="nothing but water" dot={false} align="right" />
    <Headline a="October 2012:" b="nothing there." />
    <Body text="A research ship passed 5 km away. The crew looked where the island should be: *open ocean*." bottom={110} size={46} />
    <Small text="Seafloor: GEBCO grid (public domain)" />
  </Frame>
);

// 5. How deep: the real seafloor under the spot (GEBCO, 3D, heights x6 for seabed and tower alike), with the
// Burj Khalifa (828 m) standing on it under the outline.
const S5_CAM: [number, number, number] = [44, 10, 62];
const S5_LOOK: [number, number, number] = [0, -9, 2];
const S5_FOV = 30;
const S5: React.FC = () => {
  const [ox, oy] = project(ISLAND_WORLD, S5_CAM, S5_LOOK, S5_FOV, W, H);
  const [tx, ty] = project(TOWER_TOP_WORLD, S5_CAM, S5_LOOK, S5_FOV, W, H);
  return (
    <Frame n={5} bg={COLOR.night}>
      <AbsoluteFill style={{ background: "radial-gradient(circle at 50% 50%, #22324d, #0b0f18 75%)" }} />
      <Diorama width={W} height={H} cam={S5_CAM} look={S5_LOOK} fov={S5_FOV} isle="ghost" tower />
      <AbsoluteFill style={{ background: "linear-gradient(transparent 72%, rgba(0,0,0,0.85) 90%)" }} />
      <Leader at={[ox - 60, oy]} to={[ox - 200, oy - 90]} text="THE 'ISLAND'" sub="on the old maps" align="right" dot={false} />
      <Leader at={[tx, ty - 6]} to={[tx + 120, ty - 90]} text="BURJ KHALIFA" sub="828 m tall" />
      <Headline a="Under the 'island':" b="over 1,400 m of water." size={66} />
      <Body text="Sink the Burj Khalifa here and its tip would still be over *550 m* underwater." bottom={110} size={46} />
      <Small text="Real seafloor depths: GEBCO grid" />
    </Frame>
  );
};

// 6. The twist: sea charts had dropped it long before; the digital world map had not.
const Verdict: React.FC<{ y: number; title: string; sub: string; good: boolean }> = ({ y, title, sub, good }) => (
  <div
    style={{
      position: "absolute",
      left: 56,
      right: 56,
      top: y,
      display: "flex",
      alignItems: "center",
      gap: 28,
      padding: "26px 32px",
      background: good ? "rgba(31,77,54,0.92)" : "rgba(90,31,23,0.92)",
      border: `4px solid ${good ? "#5fd08f" : COLOR.red}`,
      fontFamily: CAPTION,
      color: COLOR.white,
    }}
  >
    <div style={{ fontSize: 96, fontWeight: 900, lineHeight: 1, width: 90, textAlign: "center", color: good ? "#5fd08f" : COLOR.red }}>{good ? "✓" : "✗"}</div>
    <div>
      <div style={{ fontWeight: 900, fontSize: 50, lineHeight: 1.05 }}>{title}</div>
      <div style={{ fontWeight: 700, fontSize: 36, lineHeight: 1.15, marginTop: 6 }}>{sub}</div>
    </div>
  </div>
);

const S6: React.FC = () => (
  <Frame n={6}>
    <Photo src="chart.jpg" dim={0.55} />
    <Verdict y={400} good title="SEA CHARTS" sub="Deleted it: France 1974, Australia 1985" />
    <Verdict y={640} good={false} title="DIGITAL MAPS" sub="Still had it in 2012" />
    <Headline a="Sailors already knew." b="Computers didn't." size={70} />
    <Body text="An old chart error was copied into a *digital coastline*, then spread into the data built on it." bottom={110} size={44} />
    <Small text="Background: map in old-chart colours · GEBCO · Natural Earth" />
  </Frame>
);

// 7. What did the whalers see? Then the open question.
const S7: React.FC = () => (
  <Frame n={7}>
    <Photo src="pumice-raft.jpg" dim={0.25} />
    <Leader at={[530, 656]} to={[640, 560]} text="PUMICE RAFT" sub="Havre volcano, 2012" />
    <Headline a="So what did" b="the whalers see?" />
    <Body text="Maybe a navigation mistake. Or maybe *floating volcanic rock*, like this pumice raft." bottom={420} size={46} />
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
