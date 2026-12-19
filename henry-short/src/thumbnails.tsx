import React from "react";
import { AbsoluteFill, Img, getInputProps, random, staticFile, useVideoConfig } from "remotion";
import { CAPTION } from "./fonts";
import { useLayout } from "./layout";
import { GRS, Planet } from "./shorts/great-red-spot/planet";
import { ThreeOrbit, companionOnScreen } from "./shorts/betelgeuse/three";
import { BURST_Y, Diorama, toScreen, type V3 } from "./shorts/tunguska/three";
import { WoodScene } from "./shorts/solar-storm-vikings/three";
import { CH_FLOOR, TombScene } from "./shorts/newgrange-solstice/three";

// Custom 9:16 thumbnails for the uploaded shorts, rendered with `npx remotion still thumb-<slug> --scale=2`
// (2160x3840, YouTube's recommended Shorts size). Every picture is one the short already ships and
// declares in public/SOURCES.json. Words and positions stay inside the middle 4:5 band (y 285-1635), the
// part every feed shows; the Shorts shelf lays the title over the bottom of the card.

const GOLD = "#f1c74f";
const SHADOW = "0 6px 24px rgba(0,0,0,0.95), 0 0 48px rgba(0,0,0,0.8)";
const word = (size: number, color = "#fff"): React.CSSProperties => ({
  fontFamily: CAPTION,
  fontWeight: 900,
  fontSize: size,
  lineHeight: 1,
  color,
  textTransform: "uppercase",
  textShadow: SHADOW,
  textAlign: "center",
  width: "100%",
  position: "absolute",
});

// Kola: the museum's 25.6 cm dinner plate with the 21 cm bit drawn on it to scale, as the short does.
const PLATE_CM = 25.6;
const BIT_CM = 21;
const PLATE = { cx: 485, cy: 462, r: 398 }; // the plate's rim in plate.jpg pixels (deepest-hole-cutout)
const DeepestHole: React.FC = () => {
  const r = 450;
  const [cx, cy] = [540, 1090];
  const k = r / PLATE.r;
  const bit = (r * BIT_CM) / PLATE_CM;
  return (
    <AbsoluteFill
      style={{
        background:
          "radial-gradient(circle at 50% 55%, #3a2616 0%, #0b0705 70%)",
      }}
    >
      <Img
        src={staticFile("cutout/hole/plate.jpg")}
        style={{
          position: "absolute",
          left: cx - PLATE.cx * k,
          top: cy - PLATE.cy * k,
          width: 960 * k,
          height: 896 * k,
          clipPath: `circle(${PLATE.r * k}px at ${PLATE.cx * k}px ${PLATE.cy * k}px)`,
        }}
      />
      <div
        style={{
          position: "absolute",
          left: cx - bit,
          top: cy - bit,
          width: 2 * bit,
          height: 2 * bit,
          borderRadius: "50%",
          border: `14px solid ${GOLD}`,
          boxSizing: "border-box",
          background: "rgba(10,6,4,0.55)",
          boxShadow: "0 0 40px rgba(0,0,0,0.8)",
        }}
      />
      <div style={{ ...word(170, GOLD), top: cy - 110 }}>21 CM</div>
      <div style={{ ...word(80), top: cy + 75 }}>BIT</div>
      <div style={{ ...word(140, GOLD), top: 400, whiteSpace: "nowrap" }}>
        12 KM DOWN
      </div>
      <div
        style={{ ...word(56, "#d9cbb5"), top: 1575, letterSpacing: "0.08em" }}
      >
        ON A DINNER PLATE, TO SCALE
      </div>
    </AbsoluteFill>
  );
};

// Sun: two messages from the core, by how long ago they left it (the long cut's core claim).
const SUN = { cx: 640, cy: 620, r: 505 }; // the disc in sun304.jpg pixels
const NeutrinosSun: React.FC = () => {
  const k = 640 / SUN.r;
  const [cx, cy] = [540, 1330];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img
        src={staticFile("cutout/sunlight/sun304.jpg")}
        style={{
          position: "absolute",
          left: cx - SUN.cx * k,
          top: cy - SUN.cy * k,
          width: 1280 * k,
          height: 1222 * k,
        }}
      />
      <div
        style={{ ...word(64, "#ffd9a0"), top: 300, letterSpacing: "0.12em" }}
      >
        SUNLIGHT
      </div>
      <div style={{ ...word(112, "#ffb347"), top: 385, whiteSpace: "nowrap" }}>
        40,000+ YEARS
      </div>
      <div
        style={{ ...word(64, "#aee9ff"), top: 560, letterSpacing: "0.12em" }}
      >
        NEUTRINOS
      </div>
      <div style={{ ...word(170, "#5fd4ff"), top: 640 }}>8 MINUTES</div>
    </AbsoluteFill>
  );
};

// Jupiter: the real Great Red Spot (NASA Cassini map, unaltered) asked about, never Cassini's 1665 oval.
const GreatRedSpot: React.FC = () => {
  const [cx, cy, r] = [540, 1000, 480];
  const gy = cy - r * Math.sin(GRS.lat * (Math.PI / 180));
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Planet
        cx={cx}
        cy={cy}
        r={r}
        res={2}
        lon={GRS.lon}
        today={1}
        spots={[]}
      />
      <div
        style={{
          position: "absolute",
          left: cx - 120,
          top: gy - 70,
          width: 240,
          height: 140,
          borderRadius: "50%",
          border: `10px solid ${GOLD}`,
          boxSizing: "border-box",
          boxShadow: "0 0 24px rgba(0,0,0,0.9)",
        }}
      />
      <div style={{ ...word(110), top: 300 }}>SEEN SINCE</div>
      <div style={{ ...word(230, GOLD), top: 420 }}>1665?</div>
      <div style={{ ...word(70), top: 1520 }}>RECORD STARTS 1831</div>
    </AbsoluteFill>
  );
};

// Stonehenge: the open question (source and route) over the CC BY photo the short uses, credited as the licence asks.
const AltarStone: React.FC = () => {
  const k = 1.6;
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img
        src={staticFile("img/stonehenge-red-sky.jpg")}
        style={{
          position: "absolute",
          left: 540 - 1000 * k,
          top: 1400 - 1170 * k,
          width: 1920 * k,
          height: 1440 * k,
        }}
      />
      <div style={{ ...word(190), top: 330 }}>6 TONNES</div>
      <div style={{ ...word(190, GOLD), top: 560 }}>700+ KM?</div>
      <div
        style={{
          ...word(26, "#bbb"),
          top: 1860,
          textTransform: "none",
          fontWeight: 400,
        }}
      >
        Photo: Stonehenge Stone Circle (Flickr), CC BY 2.0
      </div>
    </AbsoluteFill>
  );
};

// Great Pyramid: one face seen straight on, split down the apex. Left, the stepped core as it stands
// today; right, the same face cased, as in the short, with Cleopatra's portrait (the Berlin marble
// head the short shows, public domain). Both halves are our own 3D renders from one camera
// (tools/blender/cleopatra_world.py), so the split lines up. Title it as a pair: the title names
// "Cleopatra's day"; the picture shows which pyramid that was.
const CleopatraPyramid: React.FC = () => {
  const split = 540; // the apex: the camera faces the south face square on
  const half = (clip: string): React.CSSProperties => ({
    position: "absolute",
    left: 0,
    top: 0,
    width: 1080,
    height: 1920,
    clipPath: clip,
  });
  const chip = (
    bg: string,
    color: string,
    size: number,
  ): React.CSSProperties => ({
    ...word(size, color),
    position: "absolute",
    width: "auto",
    padding: "14px 28px 18px",
    borderRadius: 18,
    background: bg,
    textShadow: "none",
    whiteSpace: "nowrap",
    translate: "-50% 0",
  });
  const d = 280; // the portrait's diameter
  const [mx, my] = [810, 1215];
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      <Img
        src={staticFile("img/cleopatra-thumb-core.jpg")}
        style={half(`inset(0 ${1080 - split}px 0 0)`)}
      />
      <Img
        src={staticFile("img/cleopatra-thumb-cased.jpg")}
        style={half(`inset(0 0 0 ${split}px)`)}
      />
      <div
        style={{
          position: "absolute",
          left: split - 5,
          top: 560,
          width: 10,
          height: 770,
          background: GOLD,
          boxShadow: "0 0 18px rgba(0,0,0,0.8)",
        }}
      />
      {/* The script's opening question. "In" her day, not "to" her: no source says she saw it. */}
      <div style={{ ...word(78), top: 300, whiteSpace: "nowrap" }}>
        WHAT DID IT LOOK LIKE
      </div>
      <div style={{ ...word(90, GOLD), top: 395, whiteSpace: "nowrap" }}>
        IN CLEOPATRA&apos;S DAY?
      </div>
      <div
        style={{
          ...chip("rgba(15,12,10,0.82)", "#fff", 84),
          left: 270,
          top: 1360,
        }}
      >
        TODAY
      </div>
      <div
        style={{
          position: "absolute",
          left: mx - d / 2,
          top: my,
          width: d,
          height: d,
          borderRadius: "50%",
          overflow: "hidden",
          border: `12px solid ${GOLD}`,
          boxSizing: "border-box",
          boxShadow: "0 10px 40px rgba(0,0,0,0.75)",
          background: "#a8afb1",
        }}
      >
        {/* The whole head, centred: hair to chin, bun to nose. */}
        <Img
          src={staticFile("img/cleopatra-berlin.jpg")}
          style={{
            position: "absolute",
            width: d * 1.15,
            left: -d * 0.098,
            top: -d * 0.098,
          }}
        />
      </div>
      <div style={{ ...chip(GOLD, "#1d1208", 60), left: mx, top: my + d + 8 }}>
        CLEOPATRA
      </div>
    </AbsoluteFill>
  );
};

// Betelgeuse: the short's own 3D scene (three.js, as in its orbit shots), the companion ringed: the
// twist the title names ("hiding a companion star"). Words in the middle band every feed shows.
const BETEL_ANGLE = 160; // the companion front-left of the star, clear of it
const BetelgeuseCover: React.FC = () => {
  const L = useLayout();
  const box = { x: 0, y: 0, w: 1080, h: 1920 };
  const c = companionOnScreen(BETEL_ANGLE, box, "low", 1.0);
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <ThreeOrbit
        L={L}
        t={60}
        box={box}
        view="low"
        angle={BETEL_ANGLE}
        fill={1.0}
      />
      <div
        style={{
          position: "absolute",
          left: c.x - 70,
          top: c.y - 70,
          width: 140,
          height: 140,
          borderRadius: "50%",
          border: `9px solid ${GOLD}`,
          boxSizing: "border-box",
          boxShadow: "0 0 30px rgba(241,199,79,0.9)",
        }}
      />
      <div style={{ ...word(64, "#ffb36b"), top: 300, letterSpacing: "0.1em" }}>
        BETELGEUSE
      </div>
      <div style={{ ...word(150), top: 385, whiteSpace: "nowrap" }}>
        IT&apos;S NOT
      </div>
      <div style={{ ...word(200, GOLD), top: 535, whiteSpace: "nowrap" }}>
        ALONE
      </div>
    </AbsoluteFill>
  );
};


// Voyager: NASA's artist's concept of the craft in deep space (PIA21839, which the short ends on),
// with an open-loop hook (a command that hasn't arrived); the answer is held back for the short itself.
const VOYAGER_IMG = { w: 1280, h: 720, craftX: 0.66 }; // craft's x as a fraction of the image width
const VoyagerCover: React.FC = () => {
  const h = 1920;
  const w = (h * VOYAGER_IMG.w) / VOYAGER_IMG.h;
  return (
    <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
      <Img
        src={staticFile("img/voyager-deep-space-concept.jpg")}
        style={{ position: "absolute", height: h, width: w, top: 0, left: 540 - w * VOYAGER_IMG.craftX }}
      />
      <AbsoluteFill
        style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0.1) 45%, rgba(0,0,0,0.1) 70%, rgba(0,0,0,0.7) 100%)" }}
      />
      <div style={{ ...word(100, GOLD), top: 300, whiteSpace: "nowrap" }}>NASA RADIOS</div>
      <div style={{ ...word(100, GOLD), top: 405, whiteSpace: "nowrap" }}>VOYAGER 1…</div>
      {/* Mission-control style status panel: the hook's image (a command that hasn't landed yet). */}
      <div style={{ position: "absolute", right: 60, top: 560, background: "rgba(5,15,10,0.85)", border: "3px solid #3ddc84", borderRadius: 18, padding: "22px 34px", fontFamily: "monospace", fontWeight: 700, fontSize: 46, lineHeight: 1.35, color: "#3ddc84", boxShadow: "0 12px 40px rgba(0,0,0,0.6)" }}>
        <div>&gt; COMMAND SENT ✓</div>
        <div>&gt; ARRIVAL: ??:??:??</div>
      </div>
      <div style={{ ...word(96), top: 1300, whiteSpace: "nowrap" }}>IT WON&apos;T ARRIVE</div>
      <div style={{ ...word(120, GOLD), top: 1410, whiteSpace: "nowrap" }}>UNTIL ______</div>
      <div style={{ ...word(34, "#bbb"), top: 1580, letterSpacing: "0.06em", textTransform: "none" }}>
        Artist&apos;s concept: NASA/JPL-Caltech
      </div>
    </AbsoluteFill>
  );
};


// Tunguska: one 3D frame made for the thumbnail. Seen from high up so the radial fall of the forest reads
// at a glance, with the burst still glowing above the centre and the shock front knocking the outer trees
// down. The hook holds back the answer and stays literally true: it asks where the crater is.
const TunguskaArt: React.FC<{ pos: V3; look: V3; fov: number; burst?: number }> = ({ pos, look, fov, burst = 1 }) => {
  const { width: W, height: H } = useVideoConfig();
  const t = Number((getInputProps() as { t?: number }).t ?? 1.6);
  const [bx, by] = toScreen(W, H, pos, look, fov, [0, BURST_Y, 0]);
  const r = Math.min(W, H) * 0.36 * burst;
  return (
    <AbsoluteFill style={{ filter: "contrast(1.12) saturate(1.25)" }}>
      <Diorama W={W} H={H} t={t} lead={2} pos={pos} look={look} fov={fov} />
      {/* the burst, still glowing over the centre as the shock front spreads out */}
      <div style={{ position: "absolute", left: bx - r, top: by - r, width: r * 2, height: r * 2, borderRadius: "50%", mixBlendMode: "screen",
        background: "radial-gradient(circle, rgba(255,255,240,1) 0%, rgba(255,236,170,0.95) 12%, rgba(255,170,60,0.75) 28%, rgba(255,90,20,0.35) 52%, rgba(255,60,0,0) 72%)" }} />
    </AbsoluteFill>
  );
};
const TunguskaCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#0c0a08", overflow: "hidden" }}>
    <TunguskaArt pos={[0, 140, 215]} look={[0, BURST_Y * 0.55, -20]} fov={62} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.6) 0%, rgba(0,0,0,0) 30%, rgba(0,0,0,0) 66%, rgba(0,0,0,0.55) 100%)" }} />
    <div style={{ ...word(64, "#fff3d6"), top: 300, letterSpacing: "0.08em" }}>SIBERIA, 1908</div>
    <div style={{ ...word(120), top: 380, whiteSpace: "nowrap" }}>MILLIONS OF</div>
    <div style={{ ...word(120), top: 500, whiteSpace: "nowrap" }}>TREES DOWN</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1440, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 104, padding: "10px 34px", lineHeight: 1.05, textAlign: "center", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>
        WHERE&apos;S THE
        <br />
        CRATER?
      </div>
    </div>
  </AbsoluteFill>
);
const TunguskaYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#0c0a08", overflow: "hidden" }}>
    <TunguskaArt pos={[-95, 115, 205]} look={[60, BURST_Y * 0.3, 45]} fov={44} burst={0.8} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.72) 100%)" }} />
    <div style={{ position: "absolute", left: 700, right: 36, top: 150, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.02, textAlign: "right" }}>
      <div style={{ fontSize: 40, color: "#fff3d6", letterSpacing: "0.06em" }}>SIBERIA, 1908</div>
      <div style={{ fontSize: 78, marginTop: 14 }}>MILLIONS OF TREES DOWN</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 70, padding: "6px 18px" }}>WHERE&apos;S THE CRATER?</div>
    </div>
  </AbsoluteFill>
);

// Geminids: a night sky full of meteors streaming from one point in Gemini, drawn like the short's own
// sky, with the real NASA all-sky photo on the 16:9 card. The hook asks what makes them; the answer
// (an asteroid, not a comet) stays in the video.
const GemSky: React.FC<{ rx: number; ry: number; n?: number }> = ({ rx, ry, n = 26 }) => {
  const { width: W, height: H } = useVideoConfig();
  const diag = Math.hypot(W, H);
  const stars = Array.from({ length: 420 }, (_, i) => ({ x: random(`gt-x${i}`) * W, y: random(`gt-y${i}`) * H * 0.85, r: 0.6 + 1.8 * random(`gt-r${i}`) ** 3, o: 0.3 + 0.7 * random(`gt-o${i}`) }));
  const hill = (k: number, amp: number, base: number) => {
    const pts = Array.from({ length: 161 }, (_, i) => {
      const u = i / 160;
      return `${u * W},${H * base - amp * (0.55 + 0.3 * Math.sin(u * 7 * k + k) + 0.12 * Math.sin(u * 23 * k + 2 * k))}`;
    });
    return `M0,${H} L${pts.join(" L")} L${W},${H} Z`;
  };
  return (
    <AbsoluteFill style={{ background: "linear-gradient(to bottom, #04060f 0%, #0b1330 55%, #1d2c52 80%, #33446a 100%)" }}>
      <AbsoluteFill style={{ background: "linear-gradient(120deg, transparent 30%, rgba(170,180,230,0.12) 45%, rgba(200,190,230,0.16) 52%, rgba(170,180,230,0.09) 60%, transparent 72%)" }} />
      <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
        <defs>
          <linearGradient id="gt-m" x1="0" y1="0" x2="1" y2="0">
            <stop offset="0" stopColor="#ffffff" stopOpacity="0" />
            <stop offset="0.85" stopColor="#fff6d0" stopOpacity="0.9" />
            <stop offset="1" stopColor="#ffffff" stopOpacity="1" />
          </linearGradient>
        </defs>
        {stars.map((st, i) => <circle key={i} cx={st.x} cy={st.y} r={st.r} fill="#fff" opacity={st.o} />)}
        {Array.from({ length: n }, (_, i) => {
          const ang = (i / n) * Math.PI * 2 + random(`gt-a${i}`) * 0.4;
          const d0 = (0.05 + 0.3 * random(`gt-d${i}`)) * diag;
          const len = (0.06 + 0.12 * random(`gt-l${i}`)) * diag;
          const b = 0.55 + 0.45 * random(`gt-b${i}`);
          return (
            <g key={i} transform={`translate(${rx + Math.cos(ang) * d0},${ry + Math.sin(ang) * d0}) rotate(${(ang * 180) / Math.PI})`} opacity={b}>
              <rect x={0} y={-4 * b} width={len} height={8 * b} rx={4} fill="url(#gt-m)" />
              <circle cx={len} cy={0} r={7 * b} fill="#fffbe8" />
              <circle cx={len} cy={0} r={28 * b} fill="#fff1b8" opacity={0.2} />
            </g>
          );
        })}
        <path d={hill(1.3, H * 0.06, 0.86)} fill="#0c1324" />
        <path d={hill(2.1, H * 0.045, 0.92)} fill="#070b16" />
      </svg>
    </AbsoluteFill>
  );
};
const GeminidsCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#04060f", overflow: "hidden" }}>
    <GemSky rx={640} ry={1000} n={30} />
    <div style={{ ...word(64, "#fff3d6"), top: 300, letterSpacing: "0.08em" }}>GEMINIDS 2026</div>
    <div style={{ ...word(120), top: 380, whiteSpace: "nowrap" }}>UP TO 150</div>
    <div style={{ ...word(120), top: 500, whiteSpace: "nowrap" }}>AN HOUR</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1420, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 104, padding: "10px 34px", lineHeight: 1.05, textAlign: "center", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>
        WHAT MAKES
        <br />
        THEM?
      </div>
    </div>
  </AbsoluteFill>
);
const GeminidsYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <Img src={staticFile("img/geminids/allsky-geminids-nasa-msfc.jpg")} style={{ position: "absolute", left: -330, top: -300, width: 1700, filter: "contrast(1.15) brightness(1.1)" }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 20%, rgba(0,0,0,0.85) 100%)" }} />
    <div style={{ position: "absolute", left: 420, right: 40, top: 170, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.02, textAlign: "right" }}>
      <div style={{ fontSize: 40, color: "#fff3d6", letterSpacing: "0.06em" }}>GEMINIDS 2026</div>
      <div style={{ fontSize: 76, marginTop: 14, whiteSpace: "nowrap" }}>UP TO 150 AN HOUR</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 68, padding: "6px 20px", whiteSpace: "nowrap" }}>WHAT MAKES THEM?</div>
    </div>
  </AbsoluteFill>
);

// Solar storm + Vikings: the short's own log with the 993 ring lit. The year stays hidden (open loop).
const VikingLog: React.FC<{ pos: V3; look: V3; fov: number }> = ({ pos, look, fov }) => {
  const { width, height } = useVideoConfig();
  return <WoodScene W={width} H={height} t={0.4} pos={pos} look={look} fov={fov} logs={[{ seed: "log-a", at: [0, 0, 0], scale: 1, rot: 0.32, glow: 1 }]} />;
};
const VikingsCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#0d0a08", overflow: "hidden" }}>
    <AbsoluteFill style={{ translate: "0 280px" }}>
      <VikingLog pos={[0.25, 3.3, 2.6]} look={[0, 0, 0.35]} fov={50} />
    </AbsoluteFill>
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0) 36%, rgba(0,0,0,0) 66%, rgba(0,0,0,0.6) 100%)" }} />
    <div style={{ ...word(58, "#fff3d6"), top: 300, letterSpacing: "0.06em" }}>A TREE RING REVEALS</div>
    <div style={{ ...word(112), top: 380, whiteSpace: "nowrap" }}>A YEAR</div>
    <div style={{ ...word(112), top: 494, whiteSpace: "nowrap" }}>VIKINGS WERE</div>
    <div style={{ ...word(112), top: 608, whiteSpace: "nowrap" }}>IN AMERICA</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1440, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 120, padding: "8px 40px", lineHeight: 1.05, boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>1 0 ? ?</div>
    </div>
  </AbsoluteFill>
);
const VikingsYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#0d0a08", overflow: "hidden" }}>
    <VikingLog pos={[-0.9, 2.9, 2.5]} look={[0.55, 0, 0.3]} fov={40} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 40%, rgba(0,0,0,0.78) 100%)" }} />
    <div style={{ position: "absolute", left: 620, right: 40, top: 130, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.04, textAlign: "right" }}>
      <div style={{ fontSize: 38, color: "#fff3d6", letterSpacing: "0.05em" }}>A TREE RING REVEALS</div>
      <div style={{ fontSize: 66, marginTop: 14 }}>A YEAR VIKINGS</div>
      <div style={{ fontSize: 66 }}>WERE IN AMERICA</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 84, padding: "4px 26px" }}>1 0 ? ?</div>
    </div>
  </AbsoluteFill>
);

// Newgrange: inside the chamber looking back down the passage, the solstice beam on the floor (the
// short's own 3D model). The words ask how the light gets in without saying (the roof-box stays hidden).
const NewgrangeCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <TombScene W={1080} H={1920} pos={[25.8, CH_FLOOR + 1.7, -0.6]} look={[15, CH_FLOOR + 0.9, 0]} fov={50} sunAlt={1.5} beam={1} beamWidth={0.8} chamberGlow={0.9} exposure={1.15} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0) 38%, rgba(0,0,0,0) 62%, rgba(0,0,0,0.7) 100%)" }} />
    <div style={{ ...word(58, "#fff3d6"), top: 300, letterSpacing: "0.06em" }}>A 5,000-YEAR-OLD TOMB</div>
    <div style={{ ...word(118), top: 380, whiteSpace: "nowrap" }}>THE SUN</div>
    <div style={{ ...word(118), top: 500, whiteSpace: "nowrap" }}>GETS IN</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1420, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 76, padding: "8px 32px", lineHeight: 1.05, whiteSpace: "nowrap", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>NOT THROUGH THE DOOR</div>
    </div>
  </AbsoluteFill>
);
const NewgrangeYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
    <TombScene W={1280} H={720} pos={[25.8, CH_FLOOR + 1.5, -0.9]} look={[15, CH_FLOOR + 0.9, 0.6]} fov={34} sunAlt={1.5} beam={1} beamWidth={0.8} chamberGlow={0.9} exposure={1.15} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0.8) 0%, rgba(0,0,0,0) 58%)" }} />
    <div style={{ position: "absolute", left: 50, width: 640, top: 120, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.04 }}>
      <div style={{ fontSize: 38, color: "#fff3d6", letterSpacing: "0.05em" }}>A 5,000-YEAR-OLD TOMB</div>
      <div style={{ fontSize: 96, marginTop: 14 }}>THE SUN</div>
      <div style={{ fontSize: 96 }}>GETS IN</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 44, padding: "6px 20px", whiteSpace: "nowrap" }}>NOT THROUGH THE DOOR</div>
    </div>
  </AbsoluteFill>
);

export const THUMBS: { id: string; component: React.FC; width?: number; height?: number }[] = [
  { id: "thumb-altar-stone", component: AltarStone },
  { id: "thumb-deepest-hole-long", component: DeepestHole },
  { id: "thumb-age-of-sunlight-long", component: NeutrinosSun },
  { id: "thumb-great-red-spot", component: GreatRedSpot },
  { id: "thumb-cleopatra-pyramid", component: CleopatraPyramid },
  { id: "thumb-betelgeuse", component: BetelgeuseCover },
  { id: "thumb-voyager-light-day", component: VoyagerCover },
  { id: "thumb-tunguska", component: TunguskaCover },
  { id: "thumb-tunguska-youtube", component: TunguskaYouTube, width: 1280, height: 720 },
  { id: "thumb-geminids", component: GeminidsCover },
  { id: "thumb-geminids-youtube", component: GeminidsYouTube, width: 1280, height: 720 },
  { id: "thumb-solar-storm-vikings", component: VikingsCover },
  { id: "thumb-solar-storm-vikings-youtube", component: VikingsYouTube, width: 1280, height: 720 },
  { id: "thumb-newgrange-solstice", component: NewgrangeCover },
  { id: "thumb-newgrange-solstice-youtube", component: NewgrangeYouTube, width: 1280, height: 720 },
];
