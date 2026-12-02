import React from "react";
import {
  AbsoluteFill,
  Composition,
  Easing,
  interpolate,
  useCurrentFrame,
} from "remotion";
import { DISPLAY, MONO } from "../fonts";

// Meta ad parts for the shorts as posted. The ad videos themselves are cut from the posted MP4s
// with ffmpeg (tools/meta-ads.sh), and the images are the shorts' own thumbnails; this entry only
// draws the brand end card those files do not have.
// Separate entry so the posting pipeline's Root stays untouched: `npx remotion render src/ads/index.ts`.

const BG = "#0b0b0f";

const EndCard: React.FC = () => {
  const f = useCurrentFrame();
  const rise = (d: number) => {
    const t = interpolate(f, [d, d + 14], [0, 1], {
      extrapolateLeft: "clamp",
      extrapolateRight: "clamp",
      easing: Easing.out(Easing.cubic),
    });
    return { opacity: t, transform: `translateY(${(1 - t) * 24}px)` };
  };
  return (
    <AbsoluteFill
      style={{
        background: BG,
        color: "#f4f1ea",
        alignItems: "center",
        justifyContent: "center",
        textAlign: "center",
      }}
    >
      {/* Kept inside the centre 4:5 and above Reels' bottom overlay. */}
      <div style={{ marginTop: -260 }}>
        <div
          style={{
            fontFamily: DISPLAY,
            fontStyle: "italic",
            fontSize: 170,
            lineHeight: 1,
            ...rise(0),
          }}
        >
          huhnestly
        </div>
        <div
          style={{
            fontFamily: DISPLAY,
            fontSize: 64,
            lineHeight: 1.15,
            marginTop: 40,
            color: "#d9d4c7",
            ...rise(6),
          }}
        >
          Strange history. Real science.
          <br />
          <span style={{ color: "#e8b04a" }}>Stay curious.</span>
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontWeight: 500,
            fontSize: 34,
            letterSpacing: 2,
            marginTop: 70,
            ...rise(12),
          }}
        >
          <span
            style={{
              border: "2px solid #f4f1ea",
              borderRadius: 999,
              padding: "18px 40px",
            }}
          >
            WATCH THE FULL SHORT
          </span>
        </div>
        <div
          style={{
            fontFamily: MONO,
            fontSize: 28,
            marginTop: 70,
            color: "#9a958a",
            lineHeight: 1.6,
            ...rise(18),
          }}
        >
          Instagram @huhnestly_
          <br />
          YouTube · TikTok @huhnestly
        </div>
      </div>
    </AbsoluteFill>
  );
};

export const AdsRoot: React.FC = () => (
  <>
    <Composition
      id="endcard"
      component={EndCard}
      durationInFrames={75}
      fps={30}
      width={1080}
      height={1920}
    />
  </>
);
