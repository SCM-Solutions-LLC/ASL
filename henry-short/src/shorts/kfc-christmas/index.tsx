import React from "react";
import { AbsoluteFill, interpolate, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FollowCard } from "../../brand/ui";
import { makeEdit } from "../../edit";
import alignment from "../../generated/kfc-christmas.alignment.json";
import type { Short } from "../types";

// Why Japan eats fried chicken at Christmas, told as a clay animation: the 1970 shop in Nagoya,
// the nun's party and the manager as Santa, the NHK question and the "yes", the 1974 campaign, the
// queues today, and KFC Japan's other version (foreigners who could not find a turkey).
//
// Every picture is a Blender render (tools/blender/kfc_style.py --shot N, EEVEE, clay look) in
// public/3d/kfc-sNN.mp4. Each clip starts on its shot's first frame and runs 0.6 s past its cut,
// for the dissolve. No on-screen text but the shop's plain FRIED CHICKEN sign and the end card;
// captions are the platforms' job (GUARDRAILS E5).
//
// VO: Qwen3-TTS channel voice, script/kfc-christmas.txt (fact-checked in factcheck/kfc-christmas.json).
const edit = makeEdit({ alignment, outro: 110 });
const FPS = 30;

// Cuts land on the sentence starts as measured on the audio (where speech energy begins), 0.15 s
// early, so the picture changes just before the first word. The aligner's word starts run about
// 0.25 s ahead of the sound, so they are not used for the cuts.
const SHOTS: { n: number; at: number; fade?: number }[] = [
  { n: 1, at: 0 }, // In Japan, Christmas dinner ...
  { n: 2, at: 6.34 }, // And the man who helped start it ...
  { n: 3, at: 12.26 }, // It's 1970 ...
  { n: 4, at: 19.86 }, // And almost nobody is buying.
  { n: 5, at: 22.18 }, // Then, as Okawara tells it, a nun ...
  { n: 6, at: 28.34 }, // So he dresses up as Santa ...
  { n: 7, at: 33.7 }, // The party is a hit.
  { n: 8, at: 35.78 }, // He starts selling fried chicken ...
  { n: 9, at: 40.46 }, // Word spreads ... Is fried chicken really ...?
  { n: 10, at: 49.22 }, // He knows the real answer is turkey. But he says yes.
  { n: 11, at: 54.02 }, // Years later ... It was a lie.
  { n: 12, at: 58.58 }, // In December 1974 ... And the idea sticks.
  { n: 13, at: 67.3, fade: 24 }, // In 2023 ...: a slow dissolve from 1974 to today
  { n: 14, at: 74.98 }, // But KFC Japan tells the story another way too. In that version ...
  { n: 15, at: 82.5 }, // ... so they bought its fried chicken instead.
];
const SPLIT = 85.3; // So who really started it ...?
const X = 6; // dissolve, frames
const f = (s: number) => Math.round(s * FPS);

// A long dissolve starts half its length before the cut, so it is half done on the cut.
const fadeOf = (i: number) => SHOTS[i].fade ?? X;
const startOf = (i: number) => f(SHOTS[i].at) - (fadeOf(i) > X ? fadeOf(i) / 2 : 0);

const Clip: React.FC<{ n: number; skip?: number }> = ({ n, skip = 0 }) => {
  const { width: W, height: H } = useVideoConfig();
  const v = H > W;
  const src = staticFile(`3d/kfc-s${String(n).padStart(2, "0")}.mp4`);
  const w = v ? W : (H * 9) / 16;
  return (
    <AbsoluteFill style={{ background: "#140d08", overflow: "hidden" }}>
      {v ? null : (
        <OffthreadVideo
          muted
          src={src}
          trimBefore={skip}
          style={{ position: "absolute", left: 0, top: (H - W * (16 / 9)) / 2, width: W, height: W * (16 / 9), objectFit: "cover", filter: "blur(40px) brightness(0.45)" }}
        />
      )}
      <OffthreadVideo muted src={src} trimBefore={skip} style={{ position: "absolute", left: (W - w) / 2, top: 0, width: w, height: H, objectFit: "cover" }} />
    </AbsoluteFill>
  );
};

const FadeIn: React.FC<{ frames: number; children: React.ReactNode }> = ({ frames, children }) => {
  const frame = useCurrentFrame();
  const k = frames ? interpolate(frame, [0, frames], [0, 1], { extrapolateRight: "clamp" }) : 1;
  return <AbsoluteFill style={{ opacity: k }}>{children}</AbsoluteFill>;
};

// The closing question: the manager as Santa against the family with their bucket. Stacked on a
// phone, side by side on a wide screen; each half pushes in slowly.
const Half: React.FC<{ n: number; skip?: number }> = ({ n, skip = 0 }) => {
  const frame = useCurrentFrame();
  const s = interpolate(frame, [0, 300], [1, 1.06], { extrapolateRight: "clamp" });
  const src = staticFile(`3d/kfc-s${String(n).padStart(2, "0")}.mp4`);
  return (
    <div style={{ flex: 1, overflow: "hidden", position: "relative" }}>
      <OffthreadVideo muted src={src} trimBefore={skip} style={{ position: "absolute", inset: 0, width: "100%", height: "100%", objectFit: "cover", scale: `${s}` }} />
    </div>
  );
};

const Split: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  const v = H > W;
  return (
    <FadeIn frames={8}>
      <AbsoluteFill style={{ display: "flex", flexDirection: v ? "column" : "row", gap: 8, background: "#f4ead8" }}>
        <Half n={16} />
        <Half n={15} skip={f(SPLIT - 82.5)} />
      </AbsoluteFill>
    </FadeIn>
  );
};

const Ui: React.FC = () => (
  <AbsoluteFill>
    {SHOTS.map((s, i) => {
      const a = startOf(i);
      const end = i + 1 < SHOTS.length ? startOf(i + 1) + fadeOf(i + 1) : f(SPLIT) + 8;
      return (
        <Sequence key={s.n} from={a} durationInFrames={end - a} layout="none">
          <FadeIn frames={i === 0 ? 0 : fadeOf(i)}>
            <Clip n={s.n} />
          </FadeIn>
        </Sequence>
      );
    })}
    <Sequence from={f(SPLIT)} layout="none">
      <Split />
    </Sequence>
    <FollowCard from={edit.voEnd + 8} />
  </AbsoluteFill>
);

export const kfcChristmas: Short = {
  slug: "kfc-christmas",
  title: "Why Japan Eats Fried Chicken at Christmas",
  edit,
  looks: [{ id: "Clay", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "christmas",
  musicUnderVoice: 0.25,
};
