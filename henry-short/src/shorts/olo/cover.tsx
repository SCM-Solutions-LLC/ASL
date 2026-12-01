import React from "react";
import { AbsoluteFill } from "remotion";
import { Grade, Grain, INK, Kinetic, Vignette } from "./fx";
import { ColourWheel } from "./swatch";

// The post cover: the YouTube title, the wheel and the olo ring, nothing else. Everything sits in
// the centre 3:4 band (y 240-1680) so TikTok's and Instagram's grid crops keep it.
export const OloCover: React.FC = () => (
  <AbsoluteFill style={{ background: INK.ground }}>
    <div style={{ position: "absolute", left: 0, right: 0, top: 200 }}>
      <Kinetic
        text={"A colour you've\nnever seen"}
        at={-60}
        size={160}
        accent={{ words: ["never"], color: INK.accent }}
      />
    </div>
    <div style={{ position: "absolute", left: -81, top: 610 }}>
      <ColourWheel size={1150} reveal={1} ring={1} labels={0} noteScale={1.5} />
    </div>
    <Grade />
    <Vignette strength={0.5} />
    <Grain opacity={0.08} />
  </AbsoluteFill>
);
