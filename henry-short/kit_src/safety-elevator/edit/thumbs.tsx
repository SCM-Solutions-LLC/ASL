// Cover (9:16) and YouTube thumbnail (16:9): a clay still with the question on it. Stills: scenes.py --shot cover / wide.
//   npx remotion still kit_src/safety-elevator/edit/thumbs.tsx cover OUT.png --props='{"src":"data:image/jpeg;base64,..."}'
import { AbsoluteFill, Composition, Img, registerRoot } from "remotion";
import { CAPTION } from "../../../src/fonts";
import { COLOR } from "../../../src/brand/tokens";

const LINES = ["HE CUT THE ROPE", "ON PURPOSE"];

const Thumb: React.FC<{ src: string; size: number; x: string; y: string }> = ({ src, size, x, y }) => (
  <AbsoluteFill>
    <Img src={src} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
    <div style={{ position: "absolute", left: x, top: y, transform: "translate(-50%, -50%)", fontFamily: CAPTION, fontWeight: 900, fontSize: size, lineHeight: 1.12, letterSpacing: "-0.02em", textAlign: "center", whiteSpace: "nowrap" }}>
      <div style={{ color: COLOR.white, textShadow: "0 4px 22px rgba(0,0,0,0.85), 0 2px 5px rgba(0,0,0,0.8)" }}>{LINES[0]}</div>
      <div style={{ color: COLOR.ink, background: COLOR.highlight, width: "fit-content", fontSize: "1.22em", padding: "0.06em 0.24em", margin: "0.08em auto 0" }}>{LINES[1]}</div>
    </div>
  </AbsoluteFill>
);

registerRoot(() => (
  <>
    <Composition id="cover" component={Thumb} width={1080} height={1920} fps={30} durationInFrames={1} defaultProps={{ src: "", size: 112, x: "50%", y: "74%" }} />
    <Composition id="youtube" component={Thumb} width={1280} height={720} fps={30} durationInFrames={1} defaultProps={{ src: "", size: 74, x: "73%", y: "63%" }} />
  </>
));
