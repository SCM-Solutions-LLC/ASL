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
// scene with clay figures, rendered on the owner's Mac (kit_src/carrion-clay/, clips in public/3d/carrion/);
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
  daniel: at("daniel"),
  peru1: at("peru", 1),
  on: at("on", 0),
  august: at("august"),
  when: at("when"),
  four: at("four"),
  then0: at("then", 0),
  three: at("three"),
  died: at("died"),
  october0: at("october", 0),
  illness: at("illness"),
  one: at("one"),
  came: at("came", 1),
  carries: at("carries"),
  would: at("would"),
  end: edit.voEnd,
};
const FOLLOW = F.end + 20; // the card comes up once the question has been asked; nothing is spoken over it

// Shot list: clip file in public/3d/carrion/ and the second it starts. The clips are rendered to these
// slots plus 0.5 s for the crossfade (kit_src/carrion-clay/SHOTS.md), so a new narration needs new clips.
const CUTS: [string, number][] = [
  ["01a-plea", 0],
  ["01b-refused", 5.6],
  ["01c-anyway", 6.7],
  ["02-ward", 8.85],
  ["03-railway", 12.45],
  ["04-warts", 17.35],
  ["05-suspicion", 22.45],
  ["06-prep", 26.3],
  ["07-inoculation", 31.5],
  ["08-writing", 38.4],
  ["09-fever", 40.1],
  ["10-notebook", 44.9],
  ["11-caught", 49.35],
  ["12-transfusion", 51.95],
  ["13-empty-bed", 56],
  ["14-evidence", 59.35],
  ["15a-clerk", 64.15],
  ["15b-crowd", 69.1],
  ["16-today", 71.6],
  ["17-lancet", 77.05],
];
type ShotSpec = { clip: string; a: number; b: number };
const SHOTS: ShotSpec[] = CUTS.map(([clip, start], i) => ({
  clip,
  a: Math.round(start * edit.fps),
  b: i + 1 < CUTS.length ? Math.round(CUTS[i + 1][1] * edit.fps) : edit.duration,
}));

// A shot fades in over the one before it and keeps a gentle push of its own (the clips already
// carry their camera move, so this stays small).
const Shot: React.FC<{ spec: ShotSpec }> = ({ spec }) => {
  const f = useCurrentFrame();
  const { a, b, clip } = spec;
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  return (
    <AbsoluteFill style={{ opacity: i }}>
      <Sequence from={a}>
        <OffthreadVideo src={staticFile(`3d/carrion/${clip}.mp4`)} muted style={{ width: "100%", height: "100%", objectFit: "cover" }} />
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
        <Shot key={s.clip} spec={s} />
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
