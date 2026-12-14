import React from "react";
import { AbsoluteFill, Img, getInputProps, staticFile, useVideoConfig } from "remotion";
import { CAPTION } from "./fonts";
import { useLayout } from "./layout";
import { GRS, Planet } from "./shorts/great-red-spot/planet";
import { ThreeOrbit, companionOnScreen } from "./shorts/betelgeuse/three";
import { BURST_Y, Diorama, toScreen, type V3 } from "./shorts/tunguska/three";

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

// Andrée 1897: the real launch photo (the Eagle lifting off over the water at Danes Island). The hook is
// literally true and holds back what the film showed.
const ANDREE_IMG = { w: 1200, h: 853, balloonX: 0.515 };
const ANDREE_TONE = "sepia(0.3) contrast(1.15) brightness(1.02)";
const AndreeCover: React.FC = () => {
  const h = 1920;
  const w = (h * ANDREE_IMG.w) / ANDREE_IMG.h;
  return (
    <AbsoluteFill style={{ background: "#0b0a09", overflow: "hidden" }}>
      <Img src={staticFile("img/andree-balloon/launch-1897.jpg")} style={{ position: "absolute", height: h, width: w, top: 0, left: 540 - w * ANDREE_IMG.balloonX, filter: ANDREE_TONE }} />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.7) 0%, rgba(0,0,0,0.05) 34%, rgba(0,0,0,0.05) 62%, rgba(0,0,0,0.75) 100%)" }} />
      <div style={{ ...word(64, "#fff3d6"), top: 300, letterSpacing: "0.08em" }}>ARCTIC, 1897</div>
      <div style={{ ...word(112), top: 380, whiteSpace: "nowrap" }}>3 MEN VANISHED</div>
      <div style={{ ...word(112), top: 500, whiteSpace: "nowrap" }}>FOR 33 YEARS</div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1380, display: "flex", justifyContent: "center" }}>
        <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 96, padding: "10px 34px", lineHeight: 1.05, textAlign: "center", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>
          THEN THEIR
          <br />
          FILM WAS FOUND
        </div>
      </div>
      <div style={{ ...word(30, "#ccc"), top: 1660, letterSpacing: "0.04em", textTransform: "none" }}>Photo: G. V. E. Swedenborg, 11 July 1897 · Grenna Museum (CC0)</div>
    </AbsoluteFill>
  );
};
const AndreeYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#0b0a09", overflow: "hidden" }}>
    <Img src={staticFile("img/andree-balloon/launch-1897.jpg")} style={{ position: "absolute", width: 1500, height: 1066, top: -230, left: -230, filter: ANDREE_TONE }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 38%, rgba(0,0,0,0.75) 100%)" }} />
    <div style={{ position: "absolute", left: 640, right: 36, top: 150, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.02, textAlign: "right" }}>
      <div style={{ fontSize: 40, color: "#fff3d6", letterSpacing: "0.06em" }}>ARCTIC, 1897</div>
      <div style={{ fontSize: 76, marginTop: 14 }}>3 MEN VANISHED FOR 33 YEARS</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 62, padding: "6px 18px" }}>THEN THEIR FILM WAS FOUND</div>
    </div>
  </AbsoluteFill>
);

// Aztec capital vs Oxford: the Codex Mendoza founding page (eagle on the cactus). Holds back what is older (G1).
const AZTEC_TONE = "sepia(0.15) contrast(1.12) brightness(1.04)";
const AztecCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#0b0a09", overflow: "hidden" }}>
    <Img src={staticFile("img/aztec-oxford/mendoza-2r.jpg")} style={{ position: "absolute", width: 2200, height: 3208, left: 540 - 2200 * 0.5, top: 960 - 3208 * 0.3, filter: AZTEC_TONE }} />
    <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(0,0,0,0.75) 0%, rgba(0,0,0,0.05) 30%, rgba(0,0,0,0.05) 62%, rgba(0,0,0,0.8) 100%)" }} />
    <div style={{ ...word(64, "#fff3d6"), top: 300, letterSpacing: "0.08em" }}>FOUNDED 1325</div>
    <div style={{ ...word(94), top: 380, whiteSpace: "nowrap" }}>THE AZTEC CAPITAL</div>
    <div style={{ position: "absolute", left: 0, right: 0, top: 1360, display: "flex", justifyContent: "center" }}>
      <div style={{ background: "#f9d23c", color: "#121212", fontFamily: CAPTION, fontWeight: 900, fontSize: 104, padding: "10px 34px", lineHeight: 1.05, textAlign: "center", boxShadow: "0 20px 60px rgba(0,0,0,0.5)" }}>
        IS YOUNGER
        <br />
        THAN... ?
      </div>
    </div>
    <div style={{ ...word(30, "#ccc"), top: 1660, letterSpacing: "0.04em", textTransform: "none" }}>Codex Mendoza, about 1541 · scan: Bodleian Libraries · public domain</div>
  </AbsoluteFill>
);
const AztecYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#0b0a09", overflow: "hidden" }}>
    <Img src={staticFile("img/aztec-oxford/mendoza-2r.jpg")} style={{ position: "absolute", width: 1300, height: 1896, top: -1896 * 0.3 + 360, left: -260, filter: AZTEC_TONE }} />
    <AbsoluteFill style={{ background: "linear-gradient(90deg, rgba(0,0,0,0) 38%, rgba(0,0,0,0.8) 100%)" }} />
    <div style={{ position: "absolute", left: 640, right: 36, top: 170, fontFamily: CAPTION, fontWeight: 900, color: "#fff", textShadow: SHADOW, lineHeight: 1.02, textAlign: "right" }}>
      <div style={{ fontSize: 40, color: "#fff3d6", letterSpacing: "0.06em" }}>FOUNDED 1325</div>
      <div style={{ fontSize: 84, marginTop: 14 }}>THE AZTEC CAPITAL</div>
      <div style={{ display: "inline-block", marginTop: 26, background: "#f9d23c", color: "#121212", textShadow: "none", fontSize: 76, padding: "6px 18px" }}>IS YOUNGER THAN... ?</div>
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
  { id: "thumb-andree-balloon", component: AndreeCover },
  { id: "thumb-andree-balloon-youtube", component: AndreeYouTube, width: 1280, height: 720 },
  { id: "thumb-aztec-oxford", component: AztecCover },
  { id: "thumb-aztec-oxford-youtube", component: AztecYouTube, width: 1280, height: 720 },
];
