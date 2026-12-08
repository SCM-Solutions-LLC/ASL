import React from "react";
import { AbsoluteFill, Easing, Img, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import { Earth } from "../../geo/earth";
import { Jungle, Relief, reliefPoint, toScreen, type ReliefRing, type V3 } from "./three";
import alignment from "../../generated/maya-city-valeriana.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";

// Valeriana, the Maya city found in a forest-monitoring lidar survey (Auld-Thomas et al. 2024,
// Antiquity, CC BY 4.0). Revision 4 (owner): a short cut built on what makes the place interesting
// (as of 2024 no scientist had been there and no photo was known; it sat beside a highway), with one
// place name only. The idea (B3): the only real pictures of this city are the paper's lidar figures,
// so the short flies a camera over them. They are laid flat as the ground of a 3D scene (unaltered,
// nothing raised into relief) and rings mark only what the authors labelled (A6). Around them: a
// globe snippet, the 3D survey aircraft and its laser (three.tsx), and one stand-in forest still for
// the closing question, labelled as not the city.
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- maya-city-valeriana`), script and
// SOURCES in script/maya-city-valeriana.txt, fact-checked in factcheck/maya-city-valeriana.json.
// No burned-in captions (E5), no credit lines on screen. Every beat hangs off a spoken word.
const edit = makeEdit({ alignment, outro: 96 });
const at = edit.at;

const F = {
  photo: at("photo") - 22, // "Not one known photo"
  yet: at("yet"),
  so: at("so"),
  lies: at("lies") - 8, // "It lies under forest"
  y2013: at("2013") - 14, // "In 2013"
  laser: at("laser"),
  wasnt: at("wasn't") - 8,
  but: at("but"),
  ground: at("ground"),
  online: at("freely"),
  later: at("later"),
  luke: at("luke"),
  page: at("page"),
  sixteen: at("sixteen"),
  he: at("he"),
  under: at("under", 1),
  temple: at("temple"),
  ballcourt: at("ballcourt", 1),
  reservoir: at("reservoir"),
  looks: at("looks") - 16, // "And what looks like"
  y150: at("150"),
  they: at("they", 1),
  wild: at("wilderness") - 50, // "And it wasn't deep in the wilderness"
  highway: at("highway"),
  ask: at("so", 1),
  voEnd: edit.voEnd,
  end: edit.duration,
};

const X = 8; // shot transition, frames

const useP = () => {
  const { width: W, height: H, fps } = useVideoConfig();
  return { W, H, v: H > W, fps };
};
const useSpring = (a: number, damping = 13, mass = 0.8) => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return f < a ? 0 : spring({ frame: f - a, fps, config: { damping, mass } });
};
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const lerp = (a: number, b: number, t: number) => a + (b - a) * t;

// A shot settles in from a slight zoom and keeps pushing as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  const s = (1.05 - 0.05 * i) * (1 + 0.06 * o);
  return <AbsoluteFill style={{ opacity: i * (1 - o), scale: `${s}` }}>{children}</AbsoluteFill>;
};

// Soft light falling across the frame: a slow-moving warm glow and a vignette, for depth.
const Light: React.FC<{ a: number; b: number; warm?: number }> = ({ a, b, warm = 0.18 }) => {
  const f = useCurrentFrame();
  const t = ramp(f, a, b);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 60% 45% at ${lerp(20, 70, t)}% ${lerp(18, 30, t)}%, rgba(255,214,150,${warm}), transparent 70%)`, mixBlendMode: "screen" }} />
      <AbsoluteFill style={{ background: "radial-gradient(ellipse 85% 75% at 50% 45%, transparent 55%, rgba(0,0,0,0.55) 100%)" }} />
    </AbsoluteFill>
  );
};

// The paper's figures (resampled up 2x from the PDF, see SOURCES.json) and points on them (nx, ny).
const FIGS = {
  fig3: { src: "img/maya-city-valeriana/fig3-block2.jpg", ar: 1583 / 1157 },
  fig4: { src: "img/maya-city-valeriana/fig4-site-core.jpg", ar: 1583 / 1154 },
} as const;
type Fig = keyof typeof FIGS;
const P4 = {
  core: [0.5, 0.22],
  ballcourt: [0.562, 0.325],
  dam: [0.407, 0.311],
  egroup: [0.7, 0.21],
} as const;
const P3 = { core: [0.83, 0.08], highway: [0.17, 0.33] } as const;
const G = (fig: Fig, p: readonly [number, number], y = 0): V3 => reliefPoint(p[0], p[1], FIGS[fig].ar, y);
// A camera offset from a point on a figure: `back` units toward the viewer (south), `up` above it.
const over = (fig: Fig, p: readonly [number, number], up: number, back: number, side = 0): V3 => {
  const g = G(fig, p);
  return [g[0] + side, up, g[2] + back];
};

// A 3D camera that moves between keyed poses (eased).
type Pose = { pos: V3; look: V3 };
const poseAt = (keys: { f: number; p: Pose }[], f: number): Pose => {
  if (f <= keys[0].f) return keys[0].p;
  for (let i = 1; i < keys.length; i++) {
    if (f <= keys[i].f) {
      const t = inOut((f - keys[i - 1].f) / Math.max(1, keys[i].f - keys[i - 1].f));
      const a = keys[i - 1].p;
      const b = keys[i].p;
      const l3 = (u: V3, w: V3): V3 => [lerp(u[0], w[0], t), lerp(u[1], w[1], t), lerp(u[2], w[2], t)];
      return { pos: l3(a.pos, b.pos), look: l3(a.look, b.look) };
    }
  }
  return keys[keys.length - 1].p;
};

const Fly: React.FC<{ fig: Fig; c: Pose; dim?: number; rings?: ReliefRing[] }> = ({ fig, c, dim, rings }) => {
  const { W, H, v } = useP();
  return <Relief W={W} H={H} src={staticFile(FIGS[fig].src)} ar={FIGS[fig].ar} pos={c.pos} look={c.look} fov={v ? 58 : 40} dim={dim} rings={rings} />;
};
const ring = (f: number, p: readonly [number, number], a: number, b: number): ReliefRing => ({
  nx: p[0],
  ny: p[1],
  r: 5 + 0.5 * Math.sin(f / 6),
  o: ramp(f, a, a + 8) * (1 - ramp(f, b - 4, b + 4)),
});

// ---------------------------------------------------------------- a drawn search page (behind the quote) and its pager

// The page pager from a search page, drawn for the short (no logo): it stops on 16.
const Pager: React.FC<{ page: number; pop: number }> = ({ page, pop }) => {
  const { v } = useP();
  const sz = v ? 58 : 40;
  const shown = [page - 3, page - 2, page - 1, page, page + 1].filter((n) => n >= 1);
  return (
    <div style={{ display: "flex", gap: v ? 18 : 12, alignItems: "center", fontFamily: CAPTION, fontWeight: 900 }}>
      <span style={{ color: "#8a93a6", fontSize: sz * 0.6, marginRight: 6 }}>PAGE</span>
      {shown.map((n) => {
        const cur = n === page;
        return (
          <div
            key={n}
            style={{
              minWidth: sz * 1.25,
              height: sz * 1.25,
              borderRadius: sz,
              display: "flex",
              alignItems: "center",
              justifyContent: "center",
              fontSize: cur ? sz : sz * 0.72,
              color: cur ? COLOR.ink : "#cfd6e4",
              background: cur ? COLOR.highlight : "rgba(255,255,255,0.06)",
              scale: cur ? `${1 + 0.18 * pop}` : "1",
              boxShadow: cur ? "0 10px 30px rgba(249,210,60,0.35)" : "none",
            }}
          >
            {n}
          </div>
        );
      })}
      <span style={{ color: "#cfd6e4", fontSize: sz * 0.7 }}>›</span>
    </div>
  );
};

// ---------------------------------------------------------------- 1. hook: flying over the only picture of the city

// From frame 0 the camera is low over the authors' real lidar of the city's core, moving toward the
// big buildings. No tag says what the picture is yet: "how" is the question the hook leaves open.
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const c = poseAt(
    [
      { f: 0, p: { pos: over("fig4", [0.36, 0.66], 26, 34), look: G("fig4", [0.47, 0.3]) } },
      { f: F.yet, p: { pos: over("fig4", [0.44, 0.44], 24, 30), look: G("fig4", P4.core) } },
      { f: F.lies, p: { pos: over("fig4", [0.6, 0.38], 28, 28, 10), look: G("fig4", [0.52, 0.24]) } },
    ],
    f,
  );
  return (
    <>
      <Fly fig="fig4" c={c} />
      <Light a={0} b={F.lies} warm={0.16} />
    </>
  );
};

// ---------------------------------------------------------------- 2. where: one place, held

const Globe: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.lies - X;
  const t = inOut(ramp(f, a, a + 34));
  const lon = lerp(-70, -90, t);
  const lat = lerp(12, 19, t);
  const r = (v ? W * 0.62 : H * 0.42) * lerp(1.1, 1.6, inOut(ramp(f, a, F.y2013)));
  const cx = W / 2;
  const cy = v ? H * 0.56 : H * 0.55;
  // Campeche, Valeriana's state, about 18.9 N, 89.4 W (PAPER Figure 1)
  const lo = -89.4;
  const la = 18.9;
  const rad = Math.PI / 180;
  const px = cx + r * Math.cos(la * rad) * Math.sin((lo - lon) * rad);
  const py = cy - r * (Math.cos(lat * rad) * Math.sin(la * rad) - Math.sin(lat * rad) * Math.cos(la * rad) * Math.cos((lo - lon) * rad));
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 70% 20%, rgba(70,95,160,0.25), transparent 70%), ${COLOR.night}` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Earth id="vgl" cx={cx} cy={cy} r={r} lon={lon} lat={lat} hi="Mexico" hiO={ramp(f, a + 2, a + 12)} />
      </svg>
      <Leader from={a + 8} x1={px} y1={py} x2={px + (v ? W * 0.2 : W * 0.12)} y2={py + (v ? H * 0.12 : H * 0.14)} label="Campeche" sub="Mexico" />
    </>
  );
};

// ---------------------------------------------------------------- 3. the survey: aircraft and laser (3D illustration)

const Flight: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.y2013 - X;
  const b = F.but - X;
  const planeX = lerp(-250, 160, ramp(f, a, b));
  const beams = ramp(f, F.laser - 4, F.laser + 6);
  const wide = ease(ramp(f, F.wasnt, F.wasnt + 30));
  const pos: V3 = [planeX - lerp(70, 120, wide), lerp(150, 230, wide), lerp(190, 260, wide)];
  const look: V3 = [planeX + 25, lerp(70, 30, wide), -10];
  return (
    <>
      <Jungle W={W} H={H} pos={pos} look={look} fov={v ? 52 : 40} haze={0.6} drift={f / 30} survey={{ planeX, frame: f, beams, cloud: beams }} />
      <Light a={a} b={b} warm={0.14} />
    </>
  );
};

// Closer: light reaching the ground, then the trees peel away to the shape of the land.
const Through: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.but - X;
  const b = F.later - X;
  const planeX = lerp(150, 300, ramp(f, a, F.ground + 20));
  const beams = 1 - ramp(f, F.ground + 10, F.ground + 24);
  const sweep = lerp(110, 330, ease(ramp(f, F.ground - 2, F.online + 10)));
  const k = ramp(f, a, b);
  return (
    <>
      <Jungle W={W} H={H} pos={[lerp(140, 160, k), lerp(95, 125, k), lerp(130, 160, k)]} look={[220, 25, -10]} fov={v ? 56 : 42} bare={{ sweep }} survey={beams > 0 ? { planeX, frame: f, beams, cloud: beams } : undefined} />
      <Light a={a} b={b} warm={0.12} />
      <HighlightTag from={F.online} to={b - 4} x={W * 0.5} y={H * (v ? 0.6 : 0.72)} text="FREE ONLINE" />
    </>
  );
};

// ---------------------------------------------------------------- 4. the data, then the city in it (PAPER Figure 3)

// High over the whole survey block, dimmed: the dataset he came across. Name plate, then the pager.
// On "He processed it" the picture brightens and the camera dives toward the city's core.
const Data: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.later - X;
  const c = poseAt(
    [
      { f: a, p: { pos: [0, 205, 95], look: [0, 0, 0] } },
      { f: F.he, p: { pos: [10, 170, 85], look: [10, 0, -8] } },
      { f: F.under, p: { pos: over("fig3", [0.7, 0.42], 70, 55), look: G("fig3", [0.74, 0.22]) } },
      { f: F.temple, p: { pos: over("fig3", [0.8, 0.26], 26, 34), look: G("fig3", P3.core) } },
    ],
    f,
  );
  const dim = 0.5 * (1 - ease(ramp(f, F.he, F.he + 24)));
  const plate = ramp(f, F.luke - 2, F.luke + 8) * (1 - ramp(f, F.page - 8, F.page));
  const pop = useSpring(F.sixteen - 4, 12);
  const page = Math.max(1, Math.min(16, 1 + Math.floor(15 * ramp(f, F.page - 6, F.sixteen))));
  const pager = Math.min(1, ramp(f, F.page - 6, F.page + 2)) * (1 - ramp(f, F.he - 6, F.he));
  return (
    <>
      <Fly fig="fig3" c={c} dim={dim} />
      <Light a={a} b={F.temple} warm={0.1} />
      <div style={{ position: "absolute", left: v ? 60 : W * 0.12, top: v ? H * 0.5 : H * 0.6, opacity: plate, translate: `0px ${(1 - plate) * 16}px` }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 62 : 44, color: COLOR.white, textTransform: "uppercase", textShadow: `0 3px 14px ${COLOR.labelShadow}` }}>Luke Auld-Thomas</div>
        <div style={{ display: "inline-block", marginTop: 10, padding: "6px 16px", background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 36 : 26 }}>PhD student, Tulane University (2024)</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: v ? H * 0.5 : H * 0.62, display: "flex", justifyContent: "center", opacity: pager, scale: `${0.85 + 0.15 * pager}` }}>
        <div style={{ background: "rgba(14,18,28,0.88)", borderRadius: 999, padding: v ? "20px 34px" : "14px 26px", boxShadow: "0 20px 60px rgba(0,0,0,0.45)" }}>
          <Pager page={page} pop={page === 16 ? Math.max(0, 1 - (f - F.sixteen) / 10) + 0 * pop : 0} />
        </div>
      </div>
      <HighlightTag from={F.under} to={F.temple - X} x={W * 0.5} y={H * (v ? 0.66 : 0.8)} text="THE REAL LASER SCAN" />
    </>
  );
};

// ---------------------------------------------------------------- 5. the city's features (PAPER Figure 4)

// Low over the site core, moving to each feature as it is named; a ring lies on the ground around the
// feature the authors labelled.
const Features: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.temple - X;
  const c = poseAt(
    [
      { f: a, p: { pos: over("fig4", [0.5, 0.4], 30, 32), look: G("fig4", P4.core) } },
      { f: F.ballcourt - 6, p: { pos: over("fig4", P4.core, 26, 30, -6), look: G("fig4", P4.core) } },
      { f: F.reservoir - 6, p: { pos: over("fig4", P4.ballcourt, 26, 30, 5), look: G("fig4", P4.ballcourt) } },
      { f: F.looks - 4, p: { pos: over("fig4", P4.dam, 26, 30, -4), look: G("fig4", P4.dam) } },
      { f: F.y150, p: { pos: over("fig4", P4.egroup, 26, 30, 4), look: G("fig4", P4.egroup) } },
      { f: F.they, p: { pos: over("fig4", P4.egroup, 29, 33, 8), look: G("fig4", P4.egroup) } },
    ],
    f,
  );
  const rings = [
    ring(f, P4.core, F.temple, F.ballcourt - 4),
    ring(f, P4.ballcourt, F.ballcourt, F.reservoir - 4),
    ring(f, P4.dam, F.reservoir, F.looks - 2),
    ring(f, P4.egroup, F.looks + 12, F.they),
  ];
  const ty = H * (v ? 0.68 : 0.8);
  return (
    <>
      <Fly fig="fig4" c={c} rings={rings} />
      <Light a={a} b={F.they} warm={0.14} />
      <HighlightTag from={F.temple + 2} to={F.ballcourt - 6} x={W * 0.5} y={ty} text="SITE CORE" />
      <HighlightTag from={F.ballcourt} to={F.reservoir - 6} x={W * 0.5} y={ty} text="BALLCOURT" />
      <HighlightTag from={F.reservoir} to={F.looks - 4} x={W * 0.5} y={ty} text="DAM: A RESERVOIR" />
      <HighlightTag from={F.looks + 12} to={F.they - 4} x={W * 0.5} y={ty} text="E-GROUP" />
    </>
  );
};

// The name: the camera lifts off the core and the whole scan comes into view.
const Named: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.they - X;
  const c = poseAt(
    [
      { f: a, p: { pos: over("fig4", P4.egroup, 29, 33, 8), look: G("fig4", P4.egroup) } },
      { f: F.wild, p: { pos: [0, 118, 92], look: [0, 0, -4] } },
    ],
    f,
  );
  return (
    <>
      <Fly fig="fig4" c={c} />
      <Light a={a} b={F.wild} warm={0.14} />
      <HighlightTag from={F.they + 10} to={F.wild - X} x={W * 0.5} y={H * (v ? 0.5 : 0.55)} text="VALERIANA" />
    </>
  );
};

// ---------------------------------------------------------------- 6. right by the highway (PAPER Figure 3)

// From the city's core, the camera flies west across the block to the highway at its edge.
const Highway: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.wild - X;
  const fov = v ? 58 : 40;
  const c = poseAt(
    [
      { f: a, p: { pos: over("fig3", P3.core, 30, 40, -6), look: G("fig3", P3.core) } },
      { f: F.highway - 30, p: { pos: over("fig3", [0.55, 0.3], 44, 50), look: G("fig3", [0.45, 0.22]) } },
      { f: F.highway + 20, p: { pos: over("fig3", [0.27, 0.44], 30, 36, 8), look: G("fig3", P3.highway) } },
      { f: F.ask, p: { pos: over("fig3", [0.25, 0.42], 26, 32, 6), look: G("fig3", P3.highway) } },
    ],
    f,
  );
  const [hx, hy] = toScreen(W, H, c.pos, c.look, fov, G("fig3", P3.highway));
  return (
    <>
      <Fly fig="fig3" c={c} />
      <Light a={a} b={F.ask} warm={0.1} />
      <HighlightTag from={a + 10} to={F.highway - 40} x={W * 0.5} y={H * (v ? 0.66 : 0.8)} text="VALERIANA'S CORE" />
      {f >= F.highway + 14 ? <Leader from={F.highway + 14} x1={hx} y1={hy} x2={hx + (v ? 150 : 200)} y2={hy + (v ? 240 : 160)} label="Highway" sub="CAM 269" /> : null}
    </>
  );
};

// ---------------------------------------------------------------- 7. the question, then follow

const AskCard: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = useSpring(F.ask + 6, 12);
  if (f < F.ask + 6) return null;
  return (
    <div
      style={{
        position: "absolute",
        left: v ? W * 0.08 : W * 0.25,
        right: v ? W * 0.08 : W * 0.25,
        top: v ? H * 0.44 : H * 0.5,
        padding: v ? "30px 36px" : "22px 28px",
        background: COLOR.highlight,
        color: COLOR.ink,
        borderRadius: v ? "34px 34px 34px 8px" : "26px 26px 26px 6px",
        fontFamily: CAPTION,
        fontWeight: 900,
        fontSize: v ? 58 : 44,
        lineHeight: 1.1,
        textAlign: "center",
        scale: `${0.85 + 0.15 * Math.min(1, k)}`,
        opacity: Math.min(1, k * 1.5),
        boxShadow: "0 20px 60px rgba(0,0,0,0.5)",
      }}
    >
      How many more cities are still hiding?
    </div>
  );
};

// The question over a steady still of unbroken canopy, with a slow push (no moving footage: the
// aerial clip was shaky). It is not the city, and the label says so without naming another place.
const Closing: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const k = ramp(f, F.ask - X, F.end);
  const o = ramp(f, F.ask, F.ask + 8) * (1 - ramp(f, F.voEnd, F.voEnd + 8));
  return (
    <>
      <AbsoluteFill style={{ overflow: "hidden", background: "#0d1310" }}>
        <Img src={staticFile("img/maya-city-valeriana/canopy-still.jpg")} style={{ width: "100%", height: "100%", objectFit: "cover", scale: `${1.02 + 0.1 * k}`, filter: "saturate(1.1) brightness(1.04)" }} />
      </AbsoluteFill>
      <Light a={F.ask - X} b={F.end} warm={0.14} />
      <div style={{ position: "absolute", left: v ? 60 : W * 0.06, top: v ? H * 0.69 : H * 0.82, opacity: o, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 38 : 28, lineHeight: 1.2, letterSpacing: "0.02em", color: COLOR.white, textShadow: `0 2px 12px ${COLOR.labelShadow}, 0 0 4px ${COLOR.labelShadow}` }}>
        NOT THE CITY.
        <br />
        NO KNOWN FOOTAGE OF IT (2024)
      </div>
      <AskCard />
    </>
  );
};

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.lies - X}><Hook /></Shot>
    <Shot a={F.lies - X} b={F.y2013 - X}><Globe /></Shot>
    <Shot a={F.y2013 - X} b={F.but - X}><Flight /></Shot>
    <Shot a={F.but - X} b={F.later - X}><Through /></Shot>
    <Shot a={F.later - X} b={F.temple - X}><Data /></Shot>
    <Shot a={F.temple - X} b={F.they - X}><Features /></Shot>
    <Shot a={F.they - X} b={F.wild - X}><Named /></Shot>
    <Shot a={F.wild - X} b={F.ask - X}><Highway /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><Closing /></Shot>

    <HeadlineBox line1="A lost Maya city" line2="unknown to science" from={0} to={F.photo} />
    <HeadlineBox line1="Not one" line2="known photo" from={F.photo} to={F.yet} />
    <HeadlineBox line1="Yet they mapped" line2="its pyramids" from={F.yet} to={F.so} />
    <HeadlineBox line1="Map a city" line2="you've never seen?" from={F.so} to={F.lies - X} />
    <HeadlineBox line1="Under forest in" line2="Campeche, Mexico" from={F.lies - X} to={F.y2013 - X} />
    <HeadlineBox line1="2013: an aircraft" line2="firing a laser" from={F.y2013 - X} to={F.wasnt} />
    <HeadlineBox line1="Not looking" line2="for ruins" from={F.wasnt} to={F.but - X} />
    <HeadlineBox line1="Through gaps" line2="in the leaves" from={F.but - X} to={F.later - X} />
    <HeadlineBox line1="Later," line2="a PhD student" from={F.later - X} to={F.page - 8} />
    <HeadlineBox line1="Around page 16" line2="of a Google search" from={F.page - 8} to={F.he} />
    <HeadlineBox line1="Under the trees:" line2="an unknown city" from={F.he} to={F.temple - X} />
    <HeadlineBox line1="A Maya capital's" line2="hallmarks" from={F.temple - X} to={F.looks} />
    <HeadlineBox line1="Founded" line2="before AD 150?" from={F.looks} to={F.they - X} />
    <HeadlineBox line1="They named it" line2="Valeriana" from={F.they - X} to={F.wild - X} />
    <HeadlineBox line1="Right by" line2="the highway" from={F.wild - X} to={F.ask - X} />
    <HeadlineBox line1="How many more" line2="are hiding?" from={F.ask - X} to={F.voEnd + 4} />
    <FollowCard from={F.voEnd + 8} />
  </AbsoluteFill>
);

export const mayaCityValeriana: Short = {
  slug: "maya-city-valeriana",
  title: "The lost Maya city its discoverers had never set foot in",
  edit,
  looks: [{ id: "Lidar", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  sfx: [
    { at: F.photo, name: "tap", volume: 0.18 },
    { at: F.lies - X, name: "whoosh", volume: 0.15 },
    { at: F.laser, name: "whoosh", volume: 0.12 },
    { at: F.ground, name: "whoosh", volume: 0.15 },
    { at: F.online, name: "tap", volume: 0.2 },
    { at: F.sixteen, name: "pop", volume: 0.25 },
    { at: F.he + 4, name: "whoosh", volume: 0.15 },
    { at: F.under, name: "sparkle", volume: 0.22 },
    { at: F.ballcourt, name: "tap", volume: 0.18 },
    { at: F.reservoir, name: "tap", volume: 0.18 },
    { at: F.looks + 12, name: "tap", volume: 0.18 },
    { at: F.they + 10, name: "pop", volume: 0.2 },
    { at: F.highway + 14, name: "flick", volume: 0.22 },
    { at: F.ask + 6, name: "pop", volume: 0.2 },
  ],
};
