import React from "react";
import { AbsoluteFill, OffthreadVideo, Sequence, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { FollowCard, HighlightTag } from "../../brand/ui";
import { makeEdit } from "../../edit";
import alignment from "../../generated/carrion-self-experiment.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";

// Daniel Carrión, Lima 1885: the medical student who had himself inoculated from a wart to prove
// the warts and the deadly railway fever were one disease. A stakes story told in order (owner,
// Dec 15/21): one person, the risk, what happened next, the twist. Every picture is a Blender
// scene rendered on the owner's Mac (tools/blender/carrion_world.py, clips in public/3d/carrion/);
// no likeness of the real Carrión is claimed, and the inoculation is shown without blood (C1).
//
// VO: a male Qwen3 narrator, the owner's pick for this short and accelerator-head (Dec 25), not the usual channel voice
// (`npm run tts:qwen -- carrion-self-experiment --ref public/vo/voice/huhnestly-narrator-male.wav`), script in
// script/carrion-self-experiment.txt, fact-checked in factcheck/carrion-self-experiment.json.
// No burned-in captions (E5), no headline box, no white text blocks (owner, Dec 11/14): only yellow
// tags, kept above the bottom fifth where the platforms draw their captions.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const X = 8; // crossfade between shots, frames

const F = {
  name: at("name"),
  daniel: at("daniel"),
  peru1: at("peru", 1),
  and: at("and", 0),
  doctors0: at("doctors", 0),
  on: at("on", 0),
  august: at("august"),
  when: at("when"),
  four: at("four"),
  then0: at("then", 0),
  three: at("three"),
  soon: at("soon"),
  fromWart: at("from", 2),
  doctors1: at("doctors", 1),
  died: at("died"),
  october0: at("october", 0),
  illness: at("illness"),
  one: at("one"),
  came: at("came", 1),
  publicOp: at("public"),
  today: at("today"),
  carries: at("carries"),
  would: at("would"),
  end: edit.voEnd,
};
const FOLLOW = F.end + 20; // the card comes up once the question has been asked; nothing is spoken over it

// Shot list: [clip file in public/3d/carrion/, first frame, last frame]. Each clip is slowed (never
// sped up) to fill its slot, so no shot freezes on its last frame.
type ShotSpec = { clip: string; a: number; b: number; len: number };
const S = (clip: string, a: number, b: number, len: number): ShotSpec => ({ clip, a, b, len });
// len = clip length in seconds as rendered (see kit_src/carrion-shots/)
const SHOTS: ShotSpec[] = [
  S("01-plea", 0, F.name - 6, 10),
  S("02-ward", F.name - 6, F.peru1 - 4, 5),
  S("03-railway", F.peru1 - 4, F.and - 4, 6),
  S("04-warts", F.and - 4, F.doctors0 - 4, 5),
  S("05-suspicion", F.doctors0 - 4, F.on - 4, 4.5),
  S("06-prep", F.on - 4, F.when - 4, 7),
  S("07-inoculation", F.when - 4, F.then0 - 4, 8),
  S("08-writing", F.then0 - 4, F.three - 4, 3.5),
  S("09-fever", F.three - 4, F.soon - 4, 6.5),
  S("10-notebook", F.soon - 4, F.fromWart - 4, 6),
  S("11-caught", F.fromWart - 4, F.doctors1 - 4, 4.5),
  S("12-transfusion", F.doctors1 - 4, F.died - 8, 6),
  S("13-empty-bed", F.died - 8, F.illness - 8, 4),
  S("14-evidence", F.illness - 8, F.came - 10, 7),
  S("15a-clerk", F.came - 10, F.publicOp - 4, 4.5),
  S("15b-crowd", F.publicOp - 4, F.today - 4, 4.5),
  S("16-today", F.today - 4, F.would - 6, 8.5),
  S("17-lancet", F.would - 6, edit.duration, 4),
];

// A shot fades in over the one before it and keeps a gentle push of its own (the clips already
// carry their camera move, so this stays small).
const Shot: React.FC<{ spec: ShotSpec; fps: number }> = ({ spec, fps }) => {
  const f = useCurrentFrame();
  const { a, b, clip, len } = spec;
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const slot = (b + X - a) / fps;
  const rate = Math.min(1, len / slot);
  return (
    <AbsoluteFill style={{ opacity: i }}>
      <Sequence from={a}>
        <OffthreadVideo src={staticFile(`3d/carrion/${clip}.mp4`)} muted playbackRate={rate} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
      </Sequence>
    </AbsoluteFill>
  );
};

const Ui: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  const v = H > W;
  const y = H * (v ? 0.7 : 0.82);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {SHOTS.map((s) => (
        <Shot key={s.clip} spec={s} fps={edit.fps} />
      ))}
      <HighlightTag from={F.daniel - 2} to={F.peru1 - 10} x={W / 2} y={y} text="DANIEL CARRIÓN, LIMA 1885" />
      <HighlightTag from={F.august - 2} to={F.when - 10} x={W / 2} y={y} text="AUGUST 27, 1885" />
      <HighlightTag from={F.four - 2} to={F.then0 - 6} x={W / 2} y={y} text="BOTH ARMS, 4 TIMES" />
      <HighlightTag from={F.october0 - 2} to={F.illness - 12} x={W / 2} y={y} text="OCTOBER 5, 1885" />
      <HighlightTag from={F.one - 2} to={F.came - 14} x={W / 2} y={y} text="ONE DISEASE" />
      <HighlightTag from={F.carries - 2} to={F.would - 10} x={W / 2} y={y} text="CARRIÓN'S DISEASE" />
      <FollowCard from={FOLLOW} />
    </AbsoluteFill>
  );
};

export const carrionSelfExperiment: Short = {
  slug: "carrion-self-experiment",
  title: "The medical student who infected himself on purpose",
  edit,
  looks: [{ id: "Blender", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "history",
  sfx: [
    { at: F.on, name: "thud", volume: 0.18 },
    { at: F.when, name: "tap", volume: 0.18 },
    { at: F.three, name: "rumble", volume: 0.2 },
    { at: F.died, name: "thud", volume: 0.2 },
    { at: F.came, name: "whoosh", volume: 0.18 },
  ],
};
