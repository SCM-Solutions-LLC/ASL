import React from "react";
import { AbsoluteFill } from "remotion";
import { CAPTION } from "../../fonts";
import { Fridge, INK, Kid, Room, Tray } from "./cartoon";

// Cartoon covers for the Mpemba short: the boy at the freezer with his steaming tray while two
// classmates laugh. The hook holds back what happened (literally true: MO69, the class laughed at his question about it).
const Scene: React.FC = () => (
  <Room wall="#f1dfbf" band="#d9b98d" floor="#c98f5a">
    <Fridge x={720} y={1520} s={0.95} open={1}>
      <Tray x={0} y={-860} s={1.1} t={0.35} steam={1} />
    </Fridge>
    <Kid x={110} y={1880} s={0.95} skin="#4f2e1c" mood="laugh" armR={-100} armL={10} />
    <Kid x={980} y={1880} s={0.95} skin="#7a4a2e" shirt="#eef2f7" mood="laugh" armL={100} armR={-10} />
    <Kid x={330} y={1600} s={1.2} mood="sad" brow={1} armR={-118} armL={16} look={-1} />
  </Room>
);
const Hook: React.FC<{ size: number; align?: "center" | "right" }> = ({ size, align = "center" }) => (
  <div style={{ fontFamily: CAPTION, fontWeight: 900, color: INK, lineHeight: 1.02, textAlign: align }}>
    <div style={{ fontSize: size, background: "#fff", display: "inline-block", padding: "6px 22px", border: `6px solid ${INK}` }}>HE GOT LAUGHED</div>
    <br />
    <div style={{ fontSize: size, background: "#f9d23c", display: "inline-block", padding: "6px 22px", marginTop: 14, border: `6px solid ${INK}` }}>AT FOR THIS</div>
  </div>
);

export const MpembaCover: React.FC = () => (
  <AbsoluteFill style={{ background: "#fff" }}>
    <svg viewBox="0 0 1080 1920" width="100%" height="100%">
      <g transform="translate(540 1060) scale(1.08) translate(-560 -1000)">
        <Scene />
      </g>
    </svg>
    <div style={{ position: "absolute", left: 0, right: 0, top: 150, textAlign: "center" }}>
      <Hook size={100} />
    </div>
  </AbsoluteFill>
);

export const MpembaYouTube: React.FC = () => (
  <AbsoluteFill style={{ background: "#f1dfbf" }}>
    <svg viewBox="0 500 1060 1004" width={760} height={720} preserveAspectRatio="xMidYMid slice" style={{ position: "absolute", left: 0, top: 0 }}>
      <Scene />
    </svg>
    <div style={{ position: "absolute", left: 700, right: 30, top: 220 }}>
      <Hook size={64} align="right" />
    </div>
  </AbsoluteFill>
);
