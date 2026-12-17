import React from "react";
import { AbsoluteFill, Easing, Img, OffthreadVideo, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/dinosaurs-spring.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";
import { BoneDisc, BurrowScene, CRATER, DayEarth, NestScene, TANIS, YEARS, discPoint, ringFrac, surf, surfV, toScreen, type V3 } from "./three";

// The dinosaurs died in spring. The idea (B3) is a detective story told through one fossil site:
// the asteroid and the open question (what season?), the clue (fish at Tanis, North Dakota, killed
// minutes after the impact with glass beads in their gills), the bones as a calendar, the verdict
// (northern spring) and why the season may have mattered for who survived.
// Real pictures carry the proof beats: the published 3D scan of a Tanis paddlefish with the beads in
// its gills, the thin sections of the bones with their growth lines, and the carbon record (During
// et al. 2022, Nature, CC BY 4.0). 3D carries what no camera saw: the impact, the river surge, the
// bone as a calendar, the seasons on the globe, a nest and a burrow.
//
// VO: Qwen3-TTS channel voice (`npm run tts:qwen -- dinosaurs-spring`), script/dinosaurs-spring.txt.
// No burned-in captions (E5). No on-screen "3D illustration" labels (A6); credits in the captions.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  start: 0,
  hit: at("ended"), // "an asteroid ended the age of dinosaurs"
  later: at("minutes", 0), // "Minutes later, these fish had glass stuck in their gills."
  hookGlass: at("glass", 0),
  they: at("they", 0), // "They hold a clue to what season it hit."
  season: at("season", 0),
  that: at("that", 0), // "And that season may help explain who survived."
  survived: at("survived", 0),
  clue: at("clue", 0),
  fish: at("fish", 0),
  dakota: at("dakota"),
  thousand: at("thousand"),
  crater: at("crater"),
  tanis: at("tanis"),
  minutes: at("minutes", 1),
  surge: at("surge"),
  beads: at("beads", 0),
  rained: at("rained"),
  paddlefish: at("paddlefish", 0),
  buried: at("buried"),
  gills: at("gills", 1),
  feed: at("feed"),
  straining: at("straining"),
  so1: at("so", 0),
  feeding: at("feeding", 0),
  bones: at("bones", 0),
  calendar: at("calendar"),
  like: at("like"),
  thick: at("thick"),
  pause: at("pause"),
  winter0: at("winter", 0),
  team: at("team"),
  microscope: at("microscope"),
  xrays: at("x-rays"),
  inAll: at("all", 1),
  winter1: at("winter", 1),
  thin: at("thin", 1),
  chemistry: at("chemistry"),
  jawbone: at("jawbone"),
  peaked: at("peaked"),
  so2: at("so", 1),
  spring0: at("spring", 0),
  north: at("north", 1),
  south0: at("south", 0),
  autumn: at("autumn"),
  timing: at("timing"),
  breed: at("breed"),
  dinosaurs: at("dinosaurs", 1),
  eggs: at("eggs"),
  vulnerable: at("vulnerable"),
  south1: at("south", 1),
  mammals: at("mammals"),
  burrows: at("burrows"),
  forests: at("patagonia", 0),
  insects: at("insects"),
  four: at("four"),
  nine: at("nine"),
  ask: at("so", 2),
  lastWord: at("here"),
  end: edit.duration,
};
const FOLLOW = F.lastWord + 16; // the card comes up as the closing question ends; nothing is spoken over it

const X = 8; // shot transition, frames

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
const mix3 = (a: V3, b: V3, k: number): V3 => [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k];

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.06 - 0.06 * i) * (1 + 0.08 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

const Vignette: React.FC<{ k?: number }> = ({ k = 0.7 }) => <AbsoluteFill style={{ background: `radial-gradient(ellipse 75% 60% at 50% 48%, transparent 45%, rgba(0,0,0,${k}) 100%)` }} />;

// A crop of a picture placed in a box on screen, with a slow push-in about a focus point that stays
// put. `pt` maps a point of the picture (fractions of its width and height) to the screen, so
// leaders land exactly on what they point at.
type Crop = { x0: number; y0: number; x1: number; y1: number };
const cropLayout = (aspect: number, c: Crop, box: { l: number; t: number; w: number }, focus: [number, number], z: number) => {
  const iw = (box.w / (c.x1 - c.x0)) * z;
  const ih = iw / aspect;
  const h = (box.w * ((c.y1 - c.y0) / aspect)) / (c.x1 - c.x0);
  const sx = box.l + ((focus[0] - c.x0) / (c.x1 - c.x0)) * box.w;
  const sy = box.t + ((focus[1] - c.y0) / (c.y1 - c.y0)) * h;
  const left = sx - focus[0] * iw;
  const top = sy - focus[1] * ih;
  return { iw, ih, h, left, top, pt: (x: number, y: number): [number, number] => [left + x * iw, top + y * ih] };
};
const CropPhoto: React.FC<{ src: string; L: ReturnType<typeof cropLayout>; box: { l: number; t: number; w: number }; filter?: string; bg?: string }> = ({
  src,
  L,
  box,
  filter = "contrast(1.05) brightness(1.04)",
  bg = "#0b0d12",
}) => {
  const { W, H } = useP();
  return (
    <AbsoluteFill style={{ background: bg }}>
      <Img src={staticFile(src)} style={{ position: "absolute", inset: -60, width: W + 120, height: H + 120, objectFit: "cover", filter: `${filter} blur(34px) brightness(0.35)` }} />
      <div style={{ position: "absolute", left: box.l, top: box.t, width: box.w, height: L.h, overflow: "hidden", boxShadow: "0 30px 90px rgba(0,0,0,0.6)", borderRadius: 10 }}>
        <Img src={staticFile(src)} style={{ position: "absolute", left: L.left - box.l, top: L.top - box.t, width: L.iw, height: L.ih, maxWidth: "none", filter }} />
      </div>
      <Vignette k={0.3} />
    </AbsoluteFill>
  );
};

// ---------------------------------------------------------------- pictures (During et al. 2022, CC BY 4.0)
// Sizes and the points the leaders use were measured on the files in public/img/dinosaurs-spring/.
// Fig. 1 (1049×1372): a, the 3D scan of paddlefish FAU.DGS.ND.161.4559.T (top 46%); b, its gills
// (green) with the impact spherules (yellow) (bottom half). A spherule cluster sits at (0.625, 0.767).
const FIG1 = { src: "img/dinosaurs-spring/during2022-fig1.png", aspect: 1049 / 1372, bead: [0.632, 0.739] as [number, number], skull: [0.42, 0.22] as [number, number] };
// Fig. 2 (1051×591): thin sections of five fish, outer (last-formed) bone at the top, red arrows on the growth lines.
const FIG2 = { src: "img/dinosaurs-spring/during2022-fig2.png", aspect: 1051 / 591 };
// Fig. 3 (1047×514): a, the carbon record (0 mm = the bone's surface at death, top); c, the synchrotron cell-density map.
const FIG3 = { src: "img/dinosaurs-spring/during2022-fig3.png", aspect: 1047 / 514, top: [0.168, 0.117] as [number, number] };
// Extended Data Fig. 1 (1860×2518): e, sampled Tanis fish fossils in the ground (top right).
const EXT1 = { src: "img/dinosaurs-spring/during2022-extfig1.jpg", aspect: 1860 / 2518, fossil: [0.796, 0.158] as [number, number] };
// A living American paddlefish (USFWS, public domain), 2160×1440.
const LIVE = { src: "img/dinosaurs-spring/paddlefish-usfws.jpg", aspect: 1.5, mouth: [0.44, 0.47] as [number, number] };
// Saawan, Dec 11: no white headline box (platform captions carry the words).
const HEADLINES = false;
const SCAN = "video/dinosaurs-spring/during2022-sv1-gills.mp4"; // Supplementary Video 1 from 0:26: gills (green) and spherules (yellow)

// ---------------------------------------------------------------- shots

// Hook: the asteroid comes in over the Gulf of Mexico in daylight and hits (today's coastlines).
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const hit = F.hit + 4;
  const asteroid = interpolate(f, [0, hit], [0.72, 1], clamp);
  const flash = f >= hit ? ramp(f, hit, hit + 50) : 0;
  const k = inOut(ramp(f, 0, F.later + 20));
  const crater = surfV(CRATER.lon, CRATER.lat, 100);
  const pos = mix3(surfV(-82, 30, 152), surfV(-84, 24, 230), k);
  const look = mix3(surfV(-88, 24, 96), crater, k);
  const shake = f >= hit && f < hit + 14 ? Math.sin(f * 3.1) * 6 * (1 - (f - hit) / 14) : 0;
  return (
    <AbsoluteFill style={{ translate: `${shake}px ${shake * 0.6}px` }}>
      <DayEarth W={W} H={H} t={t} pos={pos} look={look} fov={v ? 56 : 40} sunLon={-80} sunDecl={12} asteroid={asteroid} flash={flash} burn={ramp(f, hit + 20, hit + 60)} />
      <Vignette k={0.25} />
      <Tagline text="TODAY'S COASTLINES" from={6} />
    </AbsoluteFill>
  );
};

// After the hit: the camera pulls back to the whole lit globe, the question on screen.
const Question: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.they - X, F.dakota));
  const pos = mix3(surfV(-84, 24, 230), surfV(-70, 18, 420), k);
  const look: V3 = mix3(surfV(CRATER.lon, CRATER.lat, 100), [0, 0, 0], k);
  return (
    <>
      <DayEarth W={W} H={H} t={t} pos={pos} look={look} fov={v ? 50 : 36} sunLon={-80 + 30 * k} sunDecl={12} burn={1 - 0.5 * k} />
      <Vignette k={0.25} />
      <HighlightTag from={F.season + 4} x={W / 2} y={H * (v ? 0.74 : 0.84)} text="WHAT TIME OF YEAR?" />
    </>
  );
};

/** A small caption line under the headline for the honesty labels (today's map, a reconstruction). */
const Tagline: React.FC<{ text: string; from: number; to?: number }> = ({ text, from, to = Infinity }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const o = interpolate(f, [from, from + 10], [0, 1], clamp) * (Number.isFinite(to) ? interpolate(f, [to, to + 8], [1, 0], clamp) : 1);
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        width: W,
        top: v ? H * 0.235 : H * 0.2,
        textAlign: "center",
        fontFamily: CAPTION,
        fontWeight: 800,
        fontSize: v ? 30 : 24,
        letterSpacing: 2,
        color: COLOR.white,
        opacity: 0.85 * o,
        textShadow: `0 2px 8px ${COLOR.labelShadow}`,
      }}
    >
      {text}
    </div>
  );
};

// The clue: the published 3D scan of a Tanis paddlefish.
const Clue: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.12 * inOut(ramp(f, F.clue - X, F.dakota));
  const box = v ? { l: 40, t: H * 0.3, w: W - 80 } : { l: W * 0.2, t: H * 0.24, w: W * 0.6 };
  const L = cropLayout(FIG1.aspect, { x0: 0, y0: 0.02, x1: 1, y1: 0.44 }, box, FIG1.skull, z);
  return (
    <>
      <CropPhoto src={FIG1.src} L={L} box={box} bg="#000" />
      <HighlightTag from={F.fish} x={W / 2} y={box.t + L.h + 80} text="A FOSSIL FISH, SCANNED" />
    </>
  );
};

// Where: North America from orbit, Tanis and the crater pinned, the arc drawn between them.
const Where: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.dakota - X, F.minutes));
  const mid = { lon: (TANIS.lon + CRATER.lon) / 2, lat: (TANIS.lat + CRATER.lat) / 2 };
  const pos = mix3(surfV(mid.lon - 6, mid.lat - 6, 300), surfV(mid.lon - 2, mid.lat - 2, 215), k);
  const look = surfV(mid.lon, mid.lat, 100);
  const fov = v ? 50 : 36;
  const arc = interpolate(f, [F.thousand - 6, F.crater + 6], [0, 1], clamp);
  const [tx, ty] = toScreen(W, H, pos, look, fov, surfV(TANIS.lon, TANIS.lat, 101));
  const [cx, cy] = toScreen(W, H, pos, look, fov, surfV(CRATER.lon, CRATER.lat, 101));
  return (
    <>
      <DayEarth W={W} H={H} t={t} pos={pos} look={look} fov={fov} sunLon={-95} sunDecl={12} arc={arc} pins={ramp(f, F.dakota - 4, F.dakota + 8)} />
      <Vignette k={0.25} />
      <Tagline text="TODAY'S MAP" from={F.dakota} to={F.minutes - X} />
      <Leader from={F.dakota + 4} x1={tx} y1={ty} x2={tx + W * 0.16} y2={ty - H * 0.07} label="Tanis" sub="North Dakota" />
      <Leader from={F.crater} x1={cx} y1={cy} x2={cx + W * 0.12} y2={cy + H * 0.08} label="The crater" sub="Yucatán, Mexico" />
      <HighlightTag from={F.thousand + 2} x={(tx + cx) / 2 - (v ? 0 : 60)} y={(ty + cy) / 2} text="ABOUT 3,000 KM" />
    </>
  );
};

// Minutes later: the surge runs up the river under a sky of falling glass beads.
// The clip is rendered by tools/cpp-river with this shot's frame numbers baked in (its film.cpp): if the
// voice-over is re-timed, update them there and render it again.
const RIVER = "video/dinosaurs-spring/river-cpp.mp4";
const River: React.FC = () => {
  const { W, H, v } = useP();
  return (
    <>
      {/* Cover fit; on the wide frame the crop keeps the horizon and the surge. */}
      <Sequence from={F.minutes - X} layout="none">
        <OffthreadVideo src={staticFile(RIVER)} muted style={{ position: "absolute", width: W, height: H, objectFit: "cover", objectPosition: v ? "50% 50%" : "50% 30%" }} />
      </Sequence>
      <Vignette k={0.35} />
      <HighlightTag from={F.surge + 4} x={W / 2} y={H * (v ? 0.62 : 0.7)} text="A SURGE OF WATER" />
      <HighlightTag from={F.beads + 6} x={W / 2} y={H * (v ? 0.7 : 0.82)} text="GLASS BEADS FALLING" />
    </>
  );
};

// The Tanis clock (DP19's calculated arrival times): shaking, then glass, then the fish buried.
const MinuteChip: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.minutes - X + 4;
  const z = F.feed - X;
  if (f < a || f > z + 10) return null;
  const o = interpolate(f, [a, a + 8, z, z + 8], [0, 1, 1, 0], clamp);
  const n = Math.round(interpolate(f, [F.beads - 2, F.beads + 14], [6, 15], { ...clamp, easing: Easing.out(Easing.cubic) }));
  const late = f >= F.buried;
  const big = late ? "UNDER 1 HOUR" : `~${n} MIN`;
  const sub = late ? "FISH BURIED" : f >= F.beads ? "GLASS BEGINS TO FALL" : "THE GROUND SHAKES";
  const pop = 1 + 0.08 * Math.max(0, 1 - Math.abs(f - (late ? F.buried : f >= F.beads ? F.beads + 14 : a + 4)) / 6);
  return (
    <div style={{ position: "absolute", left: 0, width: W, top: v ? H * 0.085 : H * 0.06, textAlign: "center", opacity: o }}>
      <div style={{ display: "inline-block", background: "rgba(10,12,14,0.72)", borderRadius: 18, padding: v ? "18px 34px" : "12px 26px", scale: `${pop}` }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 800, fontSize: v ? 26 : 20, letterSpacing: 3, color: COLOR.white, opacity: 0.8 }}>AFTER THE IMPACT</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 84 : 60, lineHeight: 1.05, color: COLOR.highlight, fontVariantNumeric: "tabular-nums" }}>{big}</div>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 34 : 26, color: COLOR.white }}>{sub}</div>
      </div>
    </div>
  );
};

// The beads in the gills: the published scan turning (Supplementary Video 1).
const Gills: React.FC<{ a?: number; b?: number; tag?: number }> = ({ a = F.gills - 12 - X, b = F.feed, tag = F.gills + 2 }) => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const z = 1.25 + 0.15 * inOut(ramp(f, a, b));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Sequence from={a} layout="none">
        <OffthreadVideo src={staticFile(SCAN)} muted startFrom={12 * fps} playbackRate={1} style={{ position: "absolute", left: 0, top: v ? H * 0.28 : 0, width: W, height: v ? (W * 9) / 16 : H, objectFit: "cover", scale: `${z}` }} />
      </Sequence>
      <Vignette k={0.35} />
      <HighlightTag from={tag} x={W / 2} y={v ? H * 0.28 + (W * 9) / 16 + 90 : H * 0.84} text="IMPACT BEADS IN ITS GILLS" />
          </AbsoluteFill>
  );
};

// Buried alive: the sampled fish fossils in the Tanis rock (D22 Extended Data Fig. 1e).
const Slab: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.2 * inOut(ramp(f, F.paddlefish - X, F.gills));
  const box = v ? { l: 40, t: H * 0.25, w: W - 80 } : { l: W * 0.3, t: H * 0.2, w: W * 0.4 };
  const L = cropLayout(EXT1.aspect, { x0: 0.495, y0: 0.0, x1: 1, y1: 0.46 }, box, EXT1.fossil, z);
  const [fx, fy] = L.pt(...EXT1.fossil);
  return (
    <>
      <CropPhoto src={EXT1.src} L={L} box={box} />
      <Leader from={F.buried} x1={fx} y1={fy} x2={fx - W * 0.25} y2={fy + H * 0.2} label="Fish fossils" sub="in the Tanis rock" />
    </>
  );
};

// How a paddlefish feeds: a living one today (USFWS photo), mouth open.
const Live: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1.15 + 0.25 * inOut(ramp(f, F.feed - X, F.so1));
  const box = v ? { l: 0, t: H * 0.28, w: W } : { l: W * 0.12, t: H * 0.16, w: W * 0.76 };
  const L = cropLayout(LIVE.aspect, { x0: 0.0, y0: 0.15, x1: 1, y1: 0.85 }, box, LIVE.mouth, z);
  const [mx, my] = L.pt(...LIVE.mouth);
  return (
    <>
      <CropPhoto src={LIVE.src} L={L} box={box} filter="contrast(1.08) brightness(1.1) saturate(1.05)" />
      <Tagline text="A PADDLEFISH TODAY" from={F.feed - X} />
      <Leader from={F.straining} x1={mx} y1={my} x2={mx + W * 0.1} y2={box.t + L.h + 80} label="Mouth open" sub="how it strains food" />
    </>
  );
};

// The X-ray view: the synchrotron's cell-density map of the jawbone (D22 Fig. 3c).
const Xray: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.15 * inOut(ramp(f, F.xrays - X, F.inAll));
  const box = v ? { l: W * 0.17, t: H * 0.25, w: W * 0.66 } : { l: W * 0.38, t: H * 0.2, w: W * 0.24 };
  const L = cropLayout(FIG3.aspect, { x0: 0.492, y0: 0.06, x1: 0.712, y1: 0.84 }, box, [0.6, 0.2], z);
  return (
    <>
      <CropPhoto src={FIG3.src} L={L} box={box} />
      <HighlightTag from={F.xrays} x={W / 2} y={Math.min(H * 0.9, box.t + L.h + 70)} text="X-RAY SCAN, FRANCE" />
    </>
  );
};

// Alive and feeding: back on the still scan, close on the gill basket.
const Alive: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.25 * inOut(ramp(f, F.so1 - X, F.bones));
  const box = v ? { l: 30, t: H * 0.3, w: W - 60 } : { l: W * 0.2, t: H * 0.22, w: W * 0.6 };
  const L = cropLayout(FIG1.aspect, { x0: 0, y0: 0.5, x1: 1, y1: 1 }, box, FIG1.bead, z);
  const [gx, gy] = L.pt(...FIG1.bead);
  return (
    <>
      <CropPhoto src={FIG1.src} L={L} box={box} bg="#000" />
      <Leader from={F.so1 + 6} x1={gx} y1={gy} x2={gx - W * 0.2} y2={box.t + L.h + 90} label="Caught in the gills" sub="not swallowed: still feeding" />
    </>
  );
};

// The bone calendar: a slice of bone, its growth bands appearing year by year.
const Calendar: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.bones) / fps;
  const k = inOut(ramp(f, F.bones - X, F.team));
  const reveal = interpolate(f, [F.like - 6, F.winter0 + 20], [0.15, 1], clamp);
  const pos: V3 = mix3([0, 26, 22], [0, 30, 14], k);
  const look: V3 = [0, 0, 0];
  const fov = v ? 52 : 34;
  const spin = t * 0.08;
  const p1 = toScreen(W, H, pos, look, fov, discPoint(ringFrac(4) + 0.03, 0.4, spin));
  const p2 = toScreen(W, H, pos, look, fov, discPoint(ringFrac(5) - 0.006, 2.4, spin));
  return (
    <>
      <BoneDisc W={W} H={H} t={t} pos={pos} look={look} fov={fov} reveal={reveal} last={0} />
      <Leader from={F.thick} x1={p1[0]} y1={p1[1]} x2={p1[0] + W * 0.12} y2={p1[1] - H * 0.12} label="Thick band" sub="food is plentiful" />
      <Leader from={F.winter0 - 4} x1={p2[0]} y1={p2[1]} x2={p2[0] - W * 0.1} y2={p2[1] + H * 0.13} label="Thin line" sub="a winter pause" />
    </>
  );
};

// The real thin sections: five fish, growth lines marked by the authors' red arrows.
const Sections: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.18 * inOut(ramp(f, F.team - X, F.inAll));
  const box = v ? { l: 30, t: H * 0.27, w: W - 60 } : { l: W * 0.16, t: H * 0.22, w: W * 0.68 };
  const L = cropLayout(FIG2.aspect, { x0: 0, y0: 0, x1: 1, y1: 1 }, box, [0.47, 0.1], z);
  return (
    <>
      <CropPhoto src={FIG2.src} L={L} box={box} />
      <HighlightTag from={F.microscope - 4} x={W / 2} y={box.t + L.h + 80} text="UNDER THE MICROSCOPE" />
    </>
  );
};

// The verdict on the bone: the camera closes on the outer edge, the last band only just begun.
const Edge: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = (f - F.bones) / fps;
  const k = inOut(ramp(f, F.inAll - X, F.chemistry));
  const spin = t * 0.08;
  const edge = discPoint(0.97, -1.57 - spin, spin);
  const pos: V3 = mix3([0, 30, 14], [edge[0] * 0.35, 24, edge[2] * 0.35 + 9], k);
  const look: V3 = [edge[0] * 0.3, 0, edge[2] * 0.3];
  const fov = v ? 50 : 34;
  const last = interpolate(f, [F.thin - 10, F.thin + 16], [0, 1], clamp);
  const pL = toScreen(W, H, pos, look, fov, discPoint(ringFrac(YEARS) - 0.008, -1.8 - spin, spin));
  const pN = toScreen(W, H, pos, look, fov, discPoint(ringFrac(YEARS) + 0.022, -1.35 - spin, spin));
  return (
    <>
      <BoneDisc W={W} H={H} t={t} pos={pos} look={look} fov={fov} reveal={1} last={last} />
      <Leader from={F.winter1} x1={pL[0]} y1={pL[1]} x2={pL[0] - W * 0.08} y2={pL[1] + H * 0.1} label="Last winter line" />
      <Leader from={F.thin} x1={pN[0]} y1={pN[1]} x2={pN[0] + W * 0.14} y2={pN[1] + H * 0.12} label="New band" sub="only just started" />
    </>
  );
};

// The carbon record from one jawbone (D22 Fig. 3a).
const Carbon: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const z = 1 + 0.1 * inOut(ramp(f, F.chemistry - X, F.so2));
  const box = v ? { l: W * 0.17, t: H * 0.25, w: W * 0.66 } : { l: W * 0.38, t: H * 0.2, w: W * 0.24 };
  const L = cropLayout(FIG3.aspect, { x0: 0, y0: 0, x1: 0.27, y1: 0.84 }, box, FIG3.top, z);
  const [px, py] = L.pt(...FIG3.top);
  return (
    <>
      <CropPhoto src={FIG3.src} L={L} box={box} bg="#f4f1ea" filter="contrast(1.02)" />
      <Leader from={F.jawbone} x1={px} y1={py} x2={px + W * 0.12} y2={py - H * 0.06} label="Its last growth" />
      <HighlightTag from={F.peaked - 4} x={W / 2} y={Math.min(H * 0.9, box.t + L.h + 70)} text="FEEDING NOT YET PEAKED" />
    </>
  );
};

// Spring in the north, autumn in the south: the globe tipped to the Sun as it is in late April.
const Seasons: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.so2 - X, F.timing));
  const pos: V3 = mix3(surfV(-60, 30, 340), surfV(-40, 4, 360), k);
  const look: V3 = [0, 0, 0];
  const fov = v ? 52 : 38;
  const n = toScreen(W, H, pos, look, fov, surfV(-75, 42, 101));
  const s = toScreen(W, H, pos, look, fov, surfV(-62, -30, 101));
  return (
    <>
      <DayEarth W={W} H={H} t={t} pos={pos} look={look} fov={fov} sunLon={-40 + 20 * k} sunDecl={13} />
      <Vignette k={0.2} />
      <Tagline text="TODAY'S MAP" from={F.so2} to={F.timing - X} />
      <Leader from={F.north} x1={n[0]} y1={n[1]} x2={n[0] + W * 0.14} y2={n[1] - H * 0.08} label="North: spring" />
      <Leader from={F.autumn - 4} x1={s[0]} y1={s[1]} x2={s[0] + W * 0.14} y2={s[1] + H * 0.08} label="South: autumn" />
    </>
  );
};

// The north: a spring nest of eggs.
const Nest: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.timing - X, F.south1));
  const a = 0.5 + 0.9 * k;
  const pos: V3 = [Math.cos(a) * (11 - 3 * k), 6.5 - 2 * k, Math.sin(a) * (11 - 3 * k)];
  return (
    <>
      <NestScene W={W} H={H} t={t} pos={pos} look={[0, 0.6, 0]} fov={v ? 50 : 36} />
      <Vignette k={0.3} />
      <HighlightTag from={F.eggs - 2} x={W / 2} y={H * (v ? 0.7 : 0.82)} text="SLOW-HATCHING EGGS" />
    </>
  );
};

// The south: a small mammal asleep in its burrow, autumn leaves above.
const Burrow: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = inOut(ramp(f, F.south1 - X, F.forests));
  const pos: V3 = mix3([-2, 1.5, 22], [1.2, -3.2, 11], k);
  const look: V3 = mix3([-1, -2, 0], [1.2, -4.8, 0], k);
  return (
    <>
      <BurrowScene W={W} H={H} t={t} pos={pos} look={look} fov={v ? 46 : 32} fire={ramp(f, F.mammals, F.burrows)} />
      <Vignette k={0.3} />
      <HighlightTag from={F.mammals} x={W / 2} y={H * (v ? 0.76 : 0.84)} text="THEIR SUGGESTION" />
    </>
  );
};

// One study: plant-eating insects bounced back in about 4 million years in Patagonia, 9 in North America.
const Recovery: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = interpolate(f, [F.four - 10, F.four + 20], [0, 4], { ...clamp, easing: Easing.out(Easing.cubic) });
  const b = interpolate(f, [F.nine - 10, F.nine + 30], [0, 9], { ...clamp, easing: Easing.out(Easing.cubic) });
  const left = v ? 80 : W * 0.2;
  const full = v ? W - 160 : W * 0.6;
  const unit = full / 9;
  const row = (y: number, val: number, label: string, color: string, from: number) => {
    const o = interpolate(f, [from - 10, from], [0, 1], clamp);
    return (
      <div style={{ position: "absolute", left, top: y, opacity: o }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 44 : 34, color: COLOR.white, textTransform: "uppercase", marginBottom: 14 }}>{label}</div>
        <div style={{ position: "relative", width: full, height: v ? 64 : 50, background: "rgba(255,255,255,0.08)", borderRadius: 10 }}>
          <div style={{ width: unit * val, height: "100%", background: color, borderRadius: 10, boxShadow: `0 0 30px ${color}55` }} />
          <div style={{ position: "absolute", left: unit * val + 18, top: 0, height: "100%", display: "flex", alignItems: "center", fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 40 : 30, color: COLOR.white, whiteSpace: "nowrap" }}>
            {val >= 0.5 ? `~${Math.round(val)} million yrs` : ""}
          </div>
        </div>
      </div>
    );
  };
  return (
    <AbsoluteFill style={{ background: "radial-gradient(ellipse at 50% 30%, #1f2a22 0%, #0d120f 70%)" }}>
      <div style={{ position: "absolute", left, top: v ? H * 0.3 : H * 0.26, fontFamily: CAPTION, fontWeight: 800, fontSize: v ? 34 : 26, color: COLOR.white, opacity: 0.8, letterSpacing: 1 }}>
        PLANT-EATING INSECTS: TIME TO BOUNCE BACK
      </div>
      {row(v ? H * 0.38 : H * 0.38, a, "Patagonia (south)", COLOR.highlight, F.forests + 10)}
      {row(v ? H * 0.52 : H * 0.6, b, "Western North America", COLOR.red, F.forests + 20)}
    </AbsoluteFill>
  );
};

// The open question, over the asteroid coming in again.
const Ask: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v, fps } = useP();
  const t = f / fps;
  const k = spring({ frame: f - F.ask, fps, config: { damping: 12, mass: 0.8 } });
  const m = inOut(ramp(f, F.ask - X, F.end));
  const pos = mix3(surfV(-70, 34, 260), surfV(-78, 28, 200), m);
  return (
    <>
      <DayEarth W={W} H={H} t={t} pos={pos} look={surfV(CRATER.lon, CRATER.lat, 96)} fov={v ? 56 : 40} sunLon={-80} sunDecl={-18} asteroid={0.2 + 0.25 * m} />
      <Vignette k={0.3} />
      {f >= F.ask ? (
        <div
          style={{
            position: "absolute",
            left: v ? W * 0.08 : W * 0.25,
            right: v ? W * 0.08 : W * 0.25,
            top: H * 0.68,
            padding: v ? "30px 36px" : "22px 28px",
            background: COLOR.highlight,
            color: COLOR.ink,
            borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
            fontFamily: CAPTION,
            fontWeight: 900,
            fontSize: v ? 62 : 46,
            lineHeight: 1.1,
            textAlign: "center",
            scale: `${0.85 + 0.15 * Math.min(1, k)}`,
            opacity: Math.min(1, k * 1.5),
            boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
          }}
        >
          A different season: would we be here?
        </div>
      ) : null}
    </>
  );
};
void surf;
void Clue; // v4 cut the "clue" line; kept for the headline-on variant

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.later - X}><Hook /></Shot>
    <Shot a={F.later - X} b={F.they - X}><Gills a={F.later - X} b={F.they} tag={F.hookGlass} /></Shot>
    <Shot a={F.they - X} b={F.dakota - X}><Question /></Shot>
    <Shot a={F.dakota - X} b={F.minutes - X}><Where /></Shot>
    <Shot a={F.minutes - X} b={F.paddlefish - X}><River /></Shot>
    <Shot a={F.paddlefish - X} b={F.gills - 12 - X}><Slab /></Shot>
    <Shot a={F.gills - 12 - X} b={F.feed - X}><Gills /></Shot>
    <Shot a={F.feed - X} b={F.so1 - X}><Live /></Shot>
    <Shot a={F.so1 - X} b={F.bones - X}><Alive /></Shot>
    <Shot a={F.bones - X} b={F.team - X}><Calendar /></Shot>
    <Shot a={F.team - X} b={F.xrays - X}><Sections /></Shot>
    <Shot a={F.xrays - X} b={F.inAll - X}><Xray /></Shot>
    <Shot a={F.inAll - X} b={F.chemistry - X}><Edge /></Shot>
    <Shot a={F.chemistry - X} b={F.so2 - X}><Carbon /></Shot>
    <Shot a={F.so2 - X} b={F.timing - X}><Seasons /></Shot>
    <Shot a={F.timing - X} b={F.south1 - X}><Nest /></Shot>
    <Shot a={F.south1 - X} b={F.forests - X}><Burrow /></Shot>
    <Shot a={F.forests - X} b={F.ask - X}><Recovery /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Ask /></Shot>

    <MinuteChip />
    <FollowCard from={FOLLOW} />
    {HEADLINES ? (
      <>
      <HeadlineBox line1="66 million years ago" line2="What season?" from={0} to={F.clue - X} />
      <HeadlineBox line1="The clue:" line2="a fossil fish" from={F.clue - X} to={F.dakota - X} />
      <HeadlineBox line1="Tanis," line2="North Dakota" from={F.dakota - X} to={F.minutes - X} />
      <HeadlineBox line1="Minutes after" line2="the impact" from={F.minutes - X} to={F.paddlefish - X} />
      <HeadlineBox line1="Buried alive" line2="beads in the gills" from={F.paddlefish - X} to={F.bones - X} />
      <HeadlineBox line1="Their bones:" line2="a calendar" from={F.bones - X} to={F.team - X} />
      <HeadlineBox line1="Six fish" line2="checked" from={F.team - X} to={F.inAll - X} />
      <HeadlineBox line1="Every one:" line2="just after winter" from={F.inAll - X} to={F.so2 - X} />
      <HeadlineBox line1="Their verdict:" line2="spring" from={F.so2 - X} to={F.timing - X} />
      <HeadlineBox line1="North:" line2="breeding season" from={F.timing - X} to={F.south1 - X} />
      <HeadlineBox line1="South:" line2="ready for winter" from={F.south1 - X} to={F.forests - X} />
      <HeadlineBox line1="Patagonia" line2="bounced back faster" from={F.forests - X} to={F.ask - X} />
      </>
    ) : null}
  </AbsoluteFill>
);

export const dinosaursSpring: Short = {
  slug: "dinosaurs-spring",
  title: "The dinosaurs died in spring",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.22 },
    { at: F.hit + 4, name: "rumble", volume: 0.35 },
    { at: F.hookGlass, name: "pop", volume: 0.18 },
    { at: F.thousand, name: "pop", volume: 0.16 },
    { at: F.surge, name: "rumble", volume: 0.22 },
    { at: F.gills, name: "pop", volume: 0.18 },
    { at: F.calendar, name: "tap", volume: 0.2 },
    { at: F.thin, name: "pop", volume: 0.18 },
    { at: F.spring0, name: "sparkle", volume: 0.22 },
    { at: F.nine, name: "thud", volume: 0.2 },
    { at: F.ask, name: "pop", volume: 0.2 },
  ],
};
