import React from "react";
import { AbsoluteFill, Easing, Freeze, OffthreadVideo, Sequence, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HeadlineBox as BrandHeadlineBox, HighlightTag, Leader } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import { Earth } from "../../geo/earth";
import alignment from "../../generated/maya-city-valeriana.alignment.json";
import { ease, ramp } from "../altar-stone/shots";
import type { Short } from "../types";

// Valeriana, the Maya city found in a forest-monitoring lidar survey (Auld-Thomas et al. 2024,
// Antiquity, CC BY 4.0). Revision 4 (owner): a short cut built on what makes the place interesting
// (as of 2024 no scientist had been there and no photo was known; it sat beside a highway), with one
// place name only. Revision 5 (owner): no flat-map look; the pictures are Blender renders
// (tools/blender/maya_survey.py): an overgrown temple at dawn, the survey aircraft and its laser, the
// real scan (PAPER Figure 4) as lit 3D ground for one beat, the city rising from its footprints as it
// may have looked (not labelled on screen since v12), then today, the highway and endless forest. The globe
// snippet is the one place name.
//
// VO: Qwen3 clone of the channel narrator (`npm run tts:qwen -- maya-city-valeriana`), script and
// SOURCES in script/maya-city-valeriana.txt, fact-checked in factcheck/maya-city-valeriana.json.
// No burned-in captions (E5), no credit lines on screen. Every beat hangs off a spoken word.
const edit = makeEdit({ alignment, outro: 96 });
const at = edit.at;

const F = {
  so: at("so"),
  tease: at("and") - 6, // "And the strangest part is what was right next to it."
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
  scan: at("scan"), // "In the scan, they could make out all the hallmarks"
  temple: at("temple"),
  plazas: at("plazas"),
  ballcourt: at("ballcourt") + 8, // the aligner runs about half a second early here
  reservoir: at("reservoir") + 10,
  looks: at("looks") - 16, // "And what looks like"
  y150: at("150"),
  they: at("they", 1), // "They named it"
  wild: at("wilderness") - 50, // "And it wasn't deep in the wilderness"
  highway: at("highway"),
  farm: at("near"), // "near a town where people have been actively farming among the ruins"
  why: at("would"), // "So would scientists go?"
  inah: at("mexico's"), // "Mexico's heritage institute said its team was planning a visit"
  but2: at("but", 1), // "But Auld-Thomas said"
  also: at("isn't") - 14, // "And it isn't only the Maya."
  same: at("same"), // "The same kind of scan has mapped..."
  khmer: at("khmer"),
  up: at("up"), // "...and pyramids up to twenty-two metres tall in the Bolivian Amazon"
  ask: at("so", 3), // the closing question
  voEnd: edit.voEnd,
  end: edit.duration,
};

const X = 8; // shot transition, frames

// The headline box at the top of the frame is switched off (owner, 2026-12-13, as on the Geminids short: it takes
// space and platform captions cover it). The lines stay in the code so the cut can be read; tags and plates remain.
const HEADLINES: boolean = false;
const HeadlineBox: React.FC<React.ComponentProps<typeof BrandHeadlineBox>> = (p) => (HEADLINES ? <BrandHeadlineBox {...p} /> : null);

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

// Rendered in Blender (tools/blender/maya_survey.py → public/3d/maya-*.mp4): the opening temple, the survey
// aircraft and its laser, the scan turning into the city, the city as it may have looked, and the
// return to today. The clips are 1080x1920 and start on the shot's first frame; the beats inside them were timed to this
// cut's words (see the script's docstring). Landscape gets a blurred fill at the sides.
type Clip = "hook" | "flight" | "through" | "reveal" | "city" | "named";
const Render: React.FC<{ name: Clip; a: number; skip?: number }> = ({ name, a, skip = 0 }) => {
  const { W, H, v } = useP();
  const src = staticFile(`3d/maya-${name}.mp4`);
  const w = v ? W : (H * 9) / 16;
  return (
    <Sequence from={a} layout="none">
      <AbsoluteFill style={{ background: "#0b120e", overflow: "hidden" }}>
        {v ? null : <OffthreadVideo muted src={src} trimBefore={skip} style={{ position: "absolute", left: 0, top: (H - W * (16 / 9)) / 2, width: W, height: W * (16 / 9), objectFit: "cover", filter: "blur(40px) brightness(0.45)" }} />}
        <OffthreadVideo muted src={src} trimBefore={skip} style={{ position: "absolute", left: (W - w) / 2, top: 0, width: w, height: H, objectFit: "cover" }} />
      </AbsoluteFill>
    </Sequence>
  );
};

// ---------------------------------------------------------------- 1. hook: a temple under the forest (Blender)

// Dawn mist over unbroken forest, an overgrown temple mound just breaking the canopy. The clip starts
// 76 frames in, so its pyramid outline (clip frames 279 to about 314) draws as the question
// "So how do you map a city you have never seen?" starts, and holds through it. What found it stays the hook's question.
// COLD_OPEN (v10, calm): the first six seconds are ONE picture, a single frame of the temple and its market from the
// city clip (frame 216 of its hold), pushed in very slowly under the reconstruction label. It dissolves once, slowly,
// into the mist, where the outline starts to draw in the pause before the question and holds through it. No cuts and no camera moves (owner, 2026-12-14: the v9
// opening, three shots in six seconds, had "too much movement"). false brings back the v8 opening (mist only).
// v11 (owner, 2026-12-14): "keep the panning of the forest and then add the outline": the cold open is off again.
const COLD_OPEN: boolean = false;
const Hook: React.FC = () => {
  const f = useCurrentFrame();
  const c = F.so - 22; // the dissolve into the mist, over by the time the question starts
  if (!COLD_OPEN) {
    return (
      <>
        {/* skip 76: the outline's first stroke (clip frame 279) lands on frame 203, as "So" is heard (6.74 s, measured) */}
        <Render name="hook" a={0} skip={76} />
        <Light a={0} b={F.tease} warm={0.12} />
      </>
    );
  }
  return (
    <>
      <AbsoluteFill style={{ scale: `${1 + 0.05 * ramp(f, 0, c + 26)}`, transformOrigin: "34% 42%" }}>
        <Freeze frame={0}><Render name="city" a={0} skip={216} /></Freeze>
      </AbsoluteFill>
      <AbsoluteFill style={{ opacity: ease(ramp(f, c, c + 26)) }}>
        <Render name="hook" a={0} skip={96} />
      </AbsoluteFill>
      <Light a={0} b={F.tease} warm={0.12} />
      {/* the label is on from the first frame and fades exactly as the picture does */}
      <AbsoluteFill style={{ opacity: 1 - ease(ramp(f, c, c + 26)) }}>
        <Era from={-8} to={c + 40} text="HOW IT MAY HAVE LOOKED" />
      </AbsoluteFill>
    </>
  );
};

// ---------------------------------------------------------------- 2. where: one place, held

const Globe: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a0 = F.tease - X; // the globe turns in under the tease; the place is named at "It lies"
  const a = F.lies - X;
  const t = inOut(ramp(f, a0, a + 34));
  // v10 (calmer opening): the globe arrives almost in place, a short turn and a small push, not a swing and a zoom
  const lon = lerp(-82, -90, t);
  const lat = lerp(16, 19, t);
  const r = (v ? W * 0.62 : H * 0.42) * lerp(1.25, 1.45, inOut(ramp(f, a0, F.y2013)));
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
      {/* nothing marks the place before it is named (the leader left a dot at the pin during the tease) */}
      {f >= a + 8 ? <Leader from={a + 8} x1={px} y1={py} x2={px + (v ? W * 0.2 : W * 0.12)} y2={py + (v ? H * 0.12 : H * 0.14)} label="Campeche" sub="Mexico" /> : null}
    </>
  );
};

// ---------------------------------------------------------------- 3. the survey: aircraft and laser (3D illustration)

const Flight: React.FC = () => {
  const a = F.y2013 - X;
  return (
    <>
      <Render name="flight" a={a} />
      <Light a={a} b={F.but - X} warm={0.1} />
    </>
  );
};

// Closer: light reaching the ground, then the trees peel away to the shape of the land.
const Through: React.FC = () => {
  const { W, H, v } = useP();
  const a = F.but - X;
  const b = F.later - X;
  return (
    <>
      <Render name="through" a={a} />
      <Light a={a} b={b} warm={0.08} />
      <HighlightTag from={F.online} to={b - 4} x={W * 0.5} y={H * (v ? 0.6 : 0.72)} text="FREE ONLINE" />
    </>
  );
};

// ---------------------------------------------------------------- 4. the data, then the city in it (Blender, on PAPER Figure 4)

// High over the raw dataset he came across (a point cloud of the forest). Name plate, then the pager.
// On "He processed it" the trees drain away to the real scan of the core (PAPER Figure 4), and the
// buildings rise from their footprints into the reconstruction.
const Data: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.later - X;
  const plate = ramp(f, F.luke - 2, F.luke + 8) * (1 - ramp(f, F.page - 8, F.page));
  const pop = useSpring(F.sixteen - 4, 12);
  const page = Math.max(1, Math.min(16, 1 + Math.floor(15 * ramp(f, F.page - 6, F.sixteen))));
  const pager = Math.min(1, ramp(f, F.page - 6, F.page + 2)) * (1 - ramp(f, F.he - 6, F.he));
  return (
    <>
      <Render name="reveal" a={a} />
      <Light a={a} b={F.scan} warm={0.1} />
      <div style={{ position: "absolute", left: v ? 60 : W * 0.12, top: v ? H * 0.5 : H * 0.6, opacity: plate, translate: `0px ${(1 - plate) * 16}px` }}>
        <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 62 : 44, color: COLOR.white, textTransform: "uppercase", textShadow: `0 3px 14px ${COLOR.labelShadow}` }}>Luke Auld-Thomas</div>
        <div style={{ display: "inline-block", marginTop: 10, padding: "6px 16px", background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 36 : 26 }}>PhD student, Tulane University (2024)</div>
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: v ? H * 0.5 : H * 0.62, display: "flex", justifyContent: "center", opacity: pager, scale: `${0.85 + 0.15 * pager}` }}>
        <div style={{ background: "rgba(14,18,28,0.88)", borderRadius: 999, padding: v ? "20px 34px" : "14px 26px", boxShadow: "0 20px 60px rgba(0,0,0,0.45)" }}>
          <Pager page={page} pop={page === 16 ? Math.max(0, 1 - (f - F.sixteen) / 10) + 0 * pop : 0} />
        </div>
      </div>
      {/* Tied to the clip, not the words: the scan is alone on screen for clip frames 236-330, and the ground
          starts turning into the reconstruction at 332. The two labels never share a mixed picture. */}
      <HighlightTag from={a + 242} to={a + 316} x={W * 0.5} y={H * (v ? 0.66 : 0.8)} text="THE REAL LASER SCAN" />
      <Era from={a + 328} to={F.scan} text="HOW IT MAY HAVE LOOKED" />
    </>
  );
};

// ---------------------------------------------------------------- 5. the city as it may have looked (Blender, laid out on PAPER Figure 4)

// A large, steady label for a picture of another time (owner, 2026-12-07): the reconstruction is built
// on the scan's footprints, but its heights, colours and houses are illustrative.
// v12 (owner, 2026-12-14): "i don't think we need the occasional white captions on the bottom of the screen as i
// will be adding captios to all of the videos". Both white labels ("HOW IT MAY HAVE LOOKED", "TODAY") are off; that
// the city is a reconstruction is said in SOURCES and in every post description (GUARDRAILS A6).
const ERA_LABELS: boolean = false;
const Era: React.FC<{ from: number; to: number; text: string }> = ({ from, to, text }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const o = ramp(f, from, from + 8) * (1 - ramp(f, to - 8, to));
  if (!ERA_LABELS || o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: v ? H * 0.8 : H * 0.84, display: "flex", justifyContent: "center", opacity: o }}>
      <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 54 : 40, letterSpacing: "0.02em", color: COLOR.white, textShadow: `0 3px 16px ${COLOR.labelShadow}, 0 0 6px ${COLOR.labelShadow}`, maxWidth: W * 0.9, textAlign: "center" }}>{text}</div>
    </div>
  );
};

const Features: React.FC = () => {
  const { W, H, v } = useP();
  const a = F.scan - X;
  const ty = H * (v ? 0.68 : 0.72);
  return (
    <>
      <Render name="city" a={a} />
      <Light a={a} b={F.they} warm={0.14} />
      <Era from={a} to={F.they - X + 8} text="HOW IT MAY HAVE LOOKED" />
      {/* v11: the temple tag sits on the open plaza floor below the stair and the reservoir tag on the grass above the dam,
          so neither box covers the people (owner, 2026-12-14: "i also want to see the people walking and moving"). */}
      <HighlightTag from={F.temple} to={a + 226} x={W * 0.5} y={v ? H * 0.595 : ty} text="TEMPLE PYRAMID" />
      <HighlightTag from={a + 248} to={a + 304} x={W * 0.5} y={ty} text="PLAZAS AND CAUSEWAY" />
      {/* These three follow the picture, not the word: the camera reaches each a moment after it is named
          (v8 clip frames: market and temple held 172-236, the two plazas 248-310, ballcourt 326-388 (its east range from outside, then the alley),
          reservoir 408-514, early-style group 536-702; quick moves between them). A tag fades out over the
          frames after its `to`, so each `to` is set early enough that the fade ends while its picture is held. */}
      <HighlightTag from={F.ballcourt} to={a + 382} x={W * 0.5} y={ty} text="BALLCOURT" />
      <HighlightTag from={a + 410} to={a + 502} x={W * 0.5} y={v ? H * 0.43 : ty} text="DAM: A RESERVOIR" />
      <HighlightTag from={a + 538} to={a + 692} x={W * 0.5} y={ty} text="EARLY-STYLE BUILDINGS?" />
    </>
  );
};

// ---------------------------------------------------------------- 6. the name, then today, right by the highway (Blender)

// Golden hour over the reconstructed city for the name; then it returns to today (forest over the
// mounds), a highway close past its edge and farm clearings among the ruins; then up to endless
// forest for the why and the closing question (generic forest, not the city, so no place label).
const Named: React.FC = () => {
  const { W, H, v } = useP();
  const a = F.they - X;
  return (
    <>
      <Render name="named" a={a} />
      <Light a={a} b={F.ask} warm={0.12} />
      <Era from={a} to={F.wild + 20} text="HOW IT MAY HAVE LOOKED" />
      <HighlightTag from={F.they + 10} to={F.wild - X} x={W * 0.5} y={H * (v ? 0.5 : 0.55)} text="VALERIANA" />
      <Era from={F.wild + 22} to={F.why} text="TODAY" />
      <Distance />
      {/* v8 clip: the road is in view on clip frames 266-376 (F.highway is clip frame 256). */}
      <HighlightTag from={F.highway + 10} to={F.highway + 106} x={W * 0.5} y={H * (v ? 0.62 : 0.7)} text="THE HIGHWAY" />
      <Plate from={F.inah - 4} to={a + 712} name="INAH" sub="Mexico's heritage institute (2024)" />
    </>
  );
};

// The forest crossing from the city's centre to the highway, measured out: a dot runs along a line
// while the readout climbs to "within about 3 km" (script item 11: within about three kilometres, PAPER Figure 3).
// The same clip picks up where the cut-away left it, for the closing question: endless forest with
// the imagined outlines. NAMED_FRAMES is the clip's length; the resume point leaves enough to reach the end.
const NAMED_FRAMES = 1199;
const NamedEnd: React.FC = () => {
  const a = F.ask - X;
  const skip = Math.max(0, Math.min(F.also - (F.they - X), NAMED_FRAMES - (F.end - a) - 2));
  return (
    <>
      <Render name="named" a={a} skip={skip} />
      <Light a={a} b={F.end} warm={0.12} />
      <AskCard />
    </>
  );
};

// ---------------------------------------------------------------- 6b. the same scan elsewhere: the globe turns to two more finds

// Cambodia: Mahendraparvata on Phnom Kulen, about 13.6 N, 104.1 E (CHEVANCE Figure 1). Bolivia: the Casarabe
// sites of the Llanos de Mojos, about 14.9 S, 64.6 W (PRUMERS Figure 1). Pins are at globe scale only.
const PLACES = { maya: [-89.4, 18.9], khmer: [104.1, 13.6], mojos: [-64.6, -14.9] } as const;
const Elsewhere: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.also - X;
  const tK = inOut(ramp(f, F.same - 2, F.same + 30));
  const tB = inOut(ramp(f, F.up - 30, F.up - 2));
  // Always turning east: Mexico to Cambodia, then on round to South America.
  const lon = PLACES.maya[0] + (PLACES.khmer[0] - PLACES.maya[0]) * tK + (PLACES.mojos[0] + 360 - PLACES.khmer[0]) * tB;
  const lat = lerp(lerp(PLACES.maya[1], PLACES.khmer[1], tK), PLACES.mojos[1], tB);
  const r = (v ? W * 0.6 : H * 0.42) * (1.18 - 0.1 * Math.sin(Math.PI * tK) - 0.1 * Math.sin(Math.PI * tB) + 0.04 * ramp(f, a, F.ask));
  const cx = W / 2;
  const cy = v ? H * 0.56 : H * 0.55;
  const hi = tB > 0.5 ? "Bolivia" : tK > 0.5 ? "Cambodia" : "Mexico";
  const hiO = tB > 0.5 ? ramp(f, F.up - 8, F.up + 4) : tK > 0.5 ? ramp(f, F.same + 24, F.same + 36) * (1 - ramp(f, F.up - 36, F.up - 28)) : 1 - ramp(f, F.same - 6, F.same + 4);
  const dx = v ? W * 0.17 : W * 0.1;
  const dy = v ? H * 0.11 : H * 0.13;
  return (
    <>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse 70% 50% at 30% 20%, rgba(70,95,160,0.25), transparent 70%), ${COLOR.night}` }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <Earth id="vel" cx={cx} cy={cy} r={r} lon={lon} lat={lat} hi={hi} hiO={hiO} />
      </svg>
      <Leader from={a} to={F.same - 8} x1={cx} y1={cy} x2={cx + dx} y2={cy + dy} label="Valeriana" sub="Mexico" />
      {/* A Leader draws a dot at its pin before its start frame, so each is mounted only from that frame (as on the first globe). */}
      {f >= F.same + 30 ? <Leader from={F.same + 30} to={F.up - 34} x1={cx} y1={cy} x2={cx - dx} y2={cy + dy} label="Phnom Kulen" sub="Cambodia" /> : null}
      {f >= F.up - 2 ? <Leader from={F.up - 2} x1={cx} y1={cy} x2={cx + dx} y2={cy + dy} label="Llanos de Mojos" sub="Bolivia" /> : null}
    </>
  );
};

const Distance: React.FC = () => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const a = F.wild + 44;
  const b = F.highway + 2;
  const o = ramp(f, a, a + 8) * (1 - ramp(f, b + 2, b + 10));
  if (o <= 0) return null;
  const t = inOut(ramp(f, a + 6, b - 4));
  const km = 3 * t;
  const w = v ? W * 0.7 : W * 0.4;
  const label: React.CSSProperties = { position: "absolute", top: 26, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 30 : 22, color: COLOR.white, textShadow: `0 3px 12px ${COLOR.labelShadow}`, whiteSpace: "nowrap" };
  return (
    <div style={{ position: "absolute", left: (W - w) / 2, width: w, top: H * (v ? 0.6 : 0.7), opacity: o }}>
      <div style={{ textAlign: "center", marginBottom: 26, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 72 : 52, whiteSpace: "nowrap", color: COLOR.white, textShadow: `0 4px 18px ${COLOR.labelShadow}` }}>
        {km >= 2.95 ? "within about 3 km" : `${km.toFixed(1)} km`}
      </div>
      <div style={{ position: "relative", height: 8, borderRadius: 4, background: "rgba(255,255,255,0.35)" }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${t * 100}%`, borderRadius: 4, background: COLOR.highlight }} />
        <div style={{ position: "absolute", left: `${t * 100}%`, top: 4, width: 26, height: 26, borderRadius: 13, translate: "-50% -50%", background: COLOR.highlight, boxShadow: "0 0 18px rgba(249,210,60,0.7)" }} />
        <div style={{ ...label, left: 0 }}>CITY CENTRE</div>
        <div style={{ ...label, right: 0 }}>HIGHWAY</div>
      </div>
    </div>
  );
};

// A name plate over a moving picture: who is speaking or acting, in the same style as the student's.
const Plate: React.FC<{ from: number; to: number; name: string; sub: string }> = ({ from, to, name, sub }) => {
  const f = useCurrentFrame();
  const { W, H, v } = useP();
  const o = ramp(f, from, from + 10) * (1 - ramp(f, to - 8, to));
  if (o <= 0) return null;
  return (
    <div style={{ position: "absolute", left: v ? 60 : W * 0.12, top: v ? H * 0.5 : H * 0.6, opacity: o, translate: `0px ${(1 - o) * 16}px` }}>
      <div style={{ fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 62 : 44, color: COLOR.white, textTransform: "uppercase", textShadow: `0 3px 14px ${COLOR.labelShadow}` }}>{name}</div>
      <div style={{ display: "inline-block", marginTop: 10, padding: "6px 16px", background: COLOR.highlight, color: COLOR.ink, fontFamily: CAPTION, fontWeight: 900, fontSize: v ? 36 : 26 }}>{sub}</div>
    </div>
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

// ---------------------------------------------------------------- the frame

const Ui: React.FC = () => (
  <AbsoluteFill>
    <Shot a={0} b={F.tease - X}><Hook /></Shot>
    <Shot a={F.tease - X} b={F.y2013 - X}><Globe /></Shot>
    <Shot a={F.y2013 - X} b={F.but - X}><Flight /></Shot>
    <Shot a={F.but - X} b={F.later - X}><Through /></Shot>
    <Shot a={F.later - X} b={F.scan - X}><Data /></Shot>
    <Shot a={F.scan - X} b={F.they - X}><Features /></Shot>
    <Shot a={F.they - X} b={F.also - X}><Named /></Shot>
    <Shot a={F.also - X} b={F.ask - X}><Elsewhere /></Shot>
    <Shot a={F.ask - X} b={F.end + 30}><NamedEnd /></Shot>

    <HeadlineBox line1="A lost Maya city" line2="unknown to science" from={0} to={F.so} />
    <HeadlineBox line1="Map a city" line2="you've never seen?" from={F.so} to={F.tease - X} />
    <HeadlineBox line1="And what was" line2="right next to it?" from={F.tease - X} to={F.lies - X} />
    <HeadlineBox line1="Under forest in" line2="Campeche, Mexico" from={F.lies - X} to={F.y2013 - X} />
    <HeadlineBox line1="2013: an aircraft" line2="firing a laser" from={F.y2013 - X} to={F.wasnt} />
    <HeadlineBox line1="Not looking" line2="for ruins" from={F.wasnt} to={F.but - X} />
    <HeadlineBox line1="Through gaps" line2="in the leaves" from={F.but - X} to={F.later - X} />
    <HeadlineBox line1="Later," line2="a PhD student" from={F.later - X} to={F.page - 8} />
    <HeadlineBox line1="Around page 16" line2="of a Google search" from={F.page - 8} to={F.he} />
    <HeadlineBox line1="Under the trees:" line2="an unknown city" from={F.he} to={F.scan - X} />
    <HeadlineBox line1="A Maya capital's" line2="hallmarks" from={F.scan - X} to={F.scan - X + 536} />
    <HeadlineBox line1="Founded" line2="before AD 150?" from={F.scan - X + 536} to={F.they - X} />
    <HeadlineBox line1="They named it" line2="Valeriana" from={F.they - X} to={F.wild - X} />
    <HeadlineBox line1="Not deep in" line2="the wilderness" from={F.wild - X} to={F.highway} />
    <HeadlineBox line1="Buildings right" line2="beside the highway" from={F.highway} to={F.farm} />
    <HeadlineBox line1="People farm" line2="among the ruins" from={F.farm} to={F.why - X} />
    <HeadlineBox line1="2024: a visit" line2="was planned" from={F.why - X} to={F.also - X} />
    <HeadlineBox line1="Not only" line2="the Maya" from={F.also - X} to={F.same + 30} />
    <HeadlineBox line1="Cambodia: an early" line2="Khmer capital" from={F.same + 30} to={F.up - 2} />
    <HeadlineBox line1="Amazon: pyramids" line2="up to 22 m tall" from={F.up - 2} to={F.ask - X} />
    <HeadlineBox line1="How many more" line2="are hiding?" from={F.ask - X} to={F.voEnd + 4} />
    <FollowCard from={F.voEnd + 8} />
  </AbsoluteFill>
);

export const mayaCityValeriana: Short = {
  slug: "maya-city-valeriana",
  title: "Scientists Mapped a Lost Maya City They Had Never Set Foot In",
  edit,
  looks: [{ id: "Lidar", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "discovery",
  // Owner, 2026-12-15: "increase the music a little bit so that its easier to hear but not loud enough
  // for it to be competing agains the voiceover". 0.18 -> 0.25 is about +2.9 dB under the voice only.
  musicUnderVoice: 0.25,
  sfx: [
    { at: F.so, name: "tap", volume: 0.18 },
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
