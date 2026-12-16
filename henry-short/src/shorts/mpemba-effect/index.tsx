import React from "react";
import { AbsoluteFill, Easing, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { COLOR } from "../../brand/tokens";
import { FollowCard, HighlightTag } from "../../brand/ui";
import { makeEdit } from "../../edit";
import { CAPTION } from "../../fonts";
import alignment from "../../generated/mpemba-effect.alignment.json";
import { ramp, ease } from "../altar-stone/shots";
import type { Short } from "../types";
import { Adult, Beaker, Bubble, Chalkboard, Clock, Desk, Fridge, INK, Kid, Mug, Pot, Room, Tray, blinkAt } from "./cartoon";

// The Mpemba effect v2 (Dec 16): about a minute, told as Erasto Mpemba's story in flat cartoon
// scenes, ending on the channel's own freezer test. The story is MO69's own account; the cartoons
// do not claim to show what anyone looked like (A6, disclosed in the captions). The freezer-test
// shots are a placeholder until the owner's phone footage arrives; the result line is added then,
// stating only what the footage shows. No headline box, no bottom labels, no burned-in captions.
const edit = makeEdit({ alignment, outro: 110 });
const at = edit.at;

const F = {
  laughed0: at("laughed", 0),
  scientists: at("scientists"),
  name: at("name"),
  y1963: at("1963"),
  boiled: at("boiled", 0),
  freezer1: at("freezer", 1),
  oneDay: at("one", 0),
  racing: at("racing"),
  stillHot: at("hot", 1),
  hour: at("hour"),
  frozen: at("frozen"),
  another: at("another"),
  teacher: at("teacher"),
  confused: at("confused"),
  years: at("years"),
  physicist0: at("physicist", 0),
  laughed1: at("laughed", 1),
  but0: at("but", 0),
  tested0: at("tested", 0),
  froze: at("froze"),
  y1969: at("1969"),
  called: at("called"),
  but1: at("but", 1),
  y2016: at("2016"),
  freezingPt: at("freezing"),
  so0: at("so", 0),
  mugs: at("mugs"),
  tap: at("tap"),
  so1: at("so", 1),
  ask: at("hot", 3),
  end: edit.duration,
};
const FOLLOW = edit.duration - 100; // the card comes up as the closing question ends; nothing is spoken over it

const X = 8; // shot transition, frames
const inOut = (t: number) => Easing.inOut(Easing.cubic)(Math.max(0, Math.min(1, t)));
const pop = (f: number, from: number, fps: number) => (f < from ? 0 : spring({ frame: f - from, fps, config: { damping: 14, mass: 0.6 } }));

// A shot settles in from a slight zoom and fades as the next one comes over it.
const Shot: React.FC<{ a: number; b: number; children: React.ReactNode }> = ({ a, b, children }) => {
  const f = useCurrentFrame();
  if (f < a || f > b + X) return null;
  const i = a <= 0 ? 1 : ease(ramp(f, a, a + X));
  const o = ease(ramp(f, b, b + X));
  return <AbsoluteFill style={{ opacity: i * (1 - o) }}>{children}</AbsoluteFill>;
};

// One 1080 x 1920 drawing with a slow camera: [centre x, centre y, zoom] eased from `from` to `to`.
type CamK = [number, number, number];
const Stage: React.FC<{ a: number; b: number; from: CamK; to: CamK; children: React.ReactNode }> = ({ a, b, from, to, children }) => {
  const f = useCurrentFrame();
  const k = inOut(ramp(f, a, b));
  const c = from.map((v, i) => v + (to[i] - v) * k);
  return (
    <AbsoluteFill style={{ background: "#fff" }}>
      <svg viewBox="0 0 1080 1920" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
        <g transform={`translate(540 960) scale(${c[2]}) translate(${-c[0]} ${-c[1]})`}>{children}</g>
      </svg>
    </AbsoluteFill>
  );
};

const useT = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  return { f, fps, t: f / fps };
};
const talk = (f: number, a: number, b: number) => (f >= a && f <= b ? 0.5 + 0.5 * Math.sin(f * 0.9) : 0);
const ROOM = { wall: "#f1dfbf", band: "#d9b98d", floor: "#c98f5a" };
const SCHOOL = { wall: "#e7ecd9", band: "#b9c79a", floor: "#a98463" };
const MATES = [
  { skin: "#4f2e1c", shirt: "#f7f5ee", x: 150 },
  { skin: "#7a4a2e", shirt: "#eef2f7", x: 930 },
  { skin: "#5d3722", shirt: "#f7f5ee", x: 330 },
];

// ---------------------------------------------------------------- shots

// He puts the steaming tray in; on "laughed" the other boys point and laugh.
const Hook: React.FC = () => {
  const { f, fps, t } = useT();
  const k = pop(f, F.laughed0 - 4, fps);
  return (
    <Stage a={0} b={F.scientists} from={[620, 1050, 1.25]} to={[560, 1000, 1.05]}>
      <Room {...ROOM}>
        <Fridge x={720} y={1520} s={0.95} open={1}>
          <Tray x={0} y={-860} s={1.1} t={t} steam={1} />
        </Fridge>
        {MATES.slice(0, 2).map((m, i) => (
          <g key={i} opacity={k} transform={`translate(0 ${(1 - k) * 60})`}>
            <Kid x={i ? 980 : 110} y={1880} s={0.95} skin={m.skin} shirt={m.shirt} mood="laugh" armR={i ? -10 : -100} armL={i ? 100 : 10} bob={Math.abs(Math.sin(f * 0.5 + i)) * -14} />
          </g>
        ))}
        <Kid x={330} y={1600} s={1.2} mood={k > 0.3 ? "sad" : "open"} brow={k > 0.3 ? 1 : 0.4} armR={-118} armL={16} look={k > 0.3 ? -1 : 1} blink={blinkAt(f)} />
      </Room>
    </Stage>
  );
};

// Two scientists, two answers.
const Argue: React.FC = () => {
  const { f, fps } = useT();
  const a = F.scientists - X;
  const b = F.name - X;
  const k1 = pop(f, F.scientists, fps);
  const k2 = pop(f, F.scientists + 12, fps);
  return (
    <Stage a={a} b={b} from={[540, 1100, 1.02]} to={[540, 1060, 1.1]}>
      <rect x={0} y={0} width={1080} height={1920} fill="#dfe9f2" />
      <rect x={0} y={1460} width={1080} height={460} fill="#b8c6d3" />
      <path d="M 0 1460 L 1080 1460" stroke={INK} strokeWidth={8} />
      <Adult x={270} y={1700} s={1} skin="#f0c9a6" hair="#5a3a22" jacket="#ffffff" shirt="#cfe0ef" glasses mood="open" talk={talk(f, F.scientists, F.scientists + 30)} armR={-60} brow={-0.6} blink={blinkAt(f, 1)} />
      <Adult x={810} y={1700} s={1} skin="#7a4a2e" hair="#1b1410" jacket="#ffffff" shirt="#efe0cf" mood="open" talk={talk(f, F.scientists + 12, F.scientists + 44)} armL={60} brow={-0.6} blink={blinkAt(f, 2)} />
      <Bubble x={270} y={480} w={380} h={200} tx={270} ty={760} k={k1}>
        <span style={{ fontSize: 84, color: "#d8452b" }}>HOT!</span>
      </Bubble>
      <Bubble x={810} y={640} w={400} h={200} tx={800} ty={900} k={k2}>
        <span style={{ fontSize: 84, color: "#2f7fd0" }}>COLD!</span>
      </Bubble>
    </Stage>
  );
};

// The school kitchen: the boys boil milk for ice cream and leave it to cool.
const Kitchen: React.FC = () => {
  const { f, t } = useT();
  const a = F.name - X;
  const b = F.oneDay - X;
  return (
    <Stage a={a} b={b} from={[420, 1100, 1.3]} to={[560, 1080, 1.02]}>
      <Room {...SCHOOL}>
        <rect x={560} y={1180} width={480} height={240} fill="#8a5a33" stroke={INK} strokeWidth={7} />
        <Pot x={800} y={1090} s={0.9} t={t} />
        <Kid x={330} y={1640} s={1.15} mood="grin" armR={-70} armL={20} look={1} blink={blinkAt(f)} />
        <Kid x={110} y={1820} s={0.9} skin={MATES[0].skin} mood="smile" armR={-30} look={1} blink={blinkAt(f, 3)} />
        <Kid x={1000} y={1860} s={0.9} skin={MATES[1].skin} shirt={MATES[1].shirt} mood="smile" armL={30} look={-1} blink={blinkAt(f, 5)} />
      </Room>
    </Stage>
  );
};

// Racing for the last tray: another boy heads for it, Mpemba runs in with his hot milk and gets there.
const Race: React.FC = () => {
  const { f, t } = useT();
  const a = F.oneDay - X;
  const b = F.hour - X;
  const run = inOut(ramp(f, F.oneDay, F.stillHot));
  const stride = Math.sin(f * 0.55) * 22 * (run > 0 && run < 1 ? 1 : 0);
  const kx = -120 + (430 - -120) * run;
  return (
    <Stage a={a} b={b} from={[540, 1000, 1.0]} to={[640, 920, 1.15]}>
      <Room {...ROOM}>
        <Fridge x={760} y={1520} s={0.95} open={1}>
          <Tray x={-90} y={-860} s={0.6} />
          <Tray x={100} y={-860} s={0.6} t={t} steam={run > 0.9 ? 1 : 0} />
        </Fridge>
        <Kid x={180} y={1840} s={0.95} skin={MATES[1].skin} shirt={MATES[1].shirt} mood="o" armR={-80} look={1} blink={blinkAt(f, 4)} holdL={<Tray x={0} y={0} s={0.35} />} />
        <Kid x={kx} y={1620 + Math.abs(Math.sin(f * 0.55)) * -10 * (1 - run)} s={1.15} mood="grin" walk={stride} armR={run > 0.95 ? -115 : -60 - stride} armL={stride} look={1} blink={blinkAt(f, 1)} />
      </Room>
    </Stage>
  );
};

// An hour and a half later: his tray is frozen, the other boy's mix is still liquid.
const Later: React.FC = () => {
  const { f, fps, t } = useT();
  const a = F.hour - X;
  const b = F.teacher - X;
  const fr = inOut(ramp(f, F.frozen - 6, F.frozen + 14));
  const kc = 1 - inOut(ramp(f, F.frozen - 20, F.frozen - 4));
  const reveal = pop(f, F.frozen - 10, fps);
  return (
    <Stage a={a} b={b} from={[540, 960, 1.0]} to={[540, 900, 1.08]}>
      <rect x={0} y={0} width={1080} height={1920} fill="#bfe1f2" />
      <rect x={0} y={1250} width={1080} height={670} fill="#e7f5fb" />
      <path d="M 0 1250 L 1080 1250" stroke={INK} strokeWidth={8} />
      <g opacity={kc}>
        <Clock x={540} y={820} r={190} spin={ramp(f, a, F.frozen) * 1.5} />
      </g>
      <g opacity={reveal} transform={`translate(0 ${(1 - reveal) * 80})`}>
        <Tray x={290} y={1180} s={1.3} frozen={fr} />
        <Tray x={790} y={1180} s={1.3} t={t} frozen={0} milk="#f3ead2" />
        <Kid x={290} y={1880} s={0.7} mood="grin" armR={-100} look={1} blink={blinkAt(f)} />
        <Kid x={790} y={1880} s={0.7} skin={MATES[1].skin} shirt={MATES[1].shirt} mood="o" brow={1} look={-1} blink={blinkAt(f, 4)} />
      </g>
    </Stage>
  );
};

// His teacher: "You were confused. That cannot happen."
const Teacher: React.FC = () => {
  const { f, fps } = useT();
  const a = F.teacher - X;
  const b = F.years - X;
  const k = pop(f, F.confused - 10, fps);
  return (
    <Stage a={a} b={b} from={[540, 960, 1.0]} to={[600, 900, 1.1]}>
      <Room {...SCHOOL}>
        <Chalkboard x={540} y={330} w={860} h={420} lines={[]} />
        <path d="M 200 470 q 60 -50 120 0 t 120 0 M 560 450 l 220 0 M 560 530 l 160 0 M 220 600 l 300 0" stroke="#f2f2ea" strokeWidth={8} fill="none" opacity={0.7} strokeLinecap="round" />
        <Adult x={720} y={1680} s={1.05} skin="#4f2e1c" shirt="#f4efe2" tie="#3b4a6b" trousers="#4a4036" mood="flat" talk={talk(f, F.teacher, F.years - 6)} armL={40} armR={-20} brow={-0.8} blink={blinkAt(f, 2)} />
        <Desk x={260} y={1840} s={1.1} />
        <Kid x={260} y={1760} s={0.95} mood="sad" brow={1} look={1} blink={blinkAt(f)} />
        <Bubble x={540} y={780} w={860} h={250} tx={690} ty={960} k={k}>
          “You were confused. That cannot happen.”
        </Bubble>
      </Room>
    </Stage>
  );
};

// Years later, in high school, he asks the visiting physicist; the class laughs.
const Class: React.FC = () => {
  const { f, fps } = useT();
  const a = F.years - X;
  const b = F.but0 - X;
  const hand = inOut(ramp(f, F.years + 6, F.years + 20));
  const k = pop(f, F.laughed1 - 4, fps);
  return (
    <Stage a={a} b={b} from={[540, 1050, 1.05]} to={[560, 1000, 1.15]}>
      <Room {...SCHOOL}>
        <Chalkboard x={540} y={300} w={760} h={360} lines={[]} />
        <Adult x={540} y={1400} s={0.9} skin="#f0c9a6" hair="#7a5a3a" shirt="#e8eef5" jacket="#6b6f5c" tie="#7a2e2e" glasses mood={k > 0.2 ? "smile" : "flat"} look={1} armL={20} blink={blinkAt(f, 6)} />
        {MATES.map((m, i) => (
          <Kid key={i} x={m.x} y={1880} s={0.85} skin={m.skin} shirt={m.shirt} older mood={k > 0.2 ? "laugh" : "flat"} bob={k > 0.2 ? Math.abs(Math.sin(f * 0.5 + i)) * -14 : 0} armR={k > 0.2 && i === 1 ? -100 : -8} look={i === 1 ? -1 : 1} blink={blinkAt(f, i + 2)} />
        ))}
        <Kid x={690} y={1880} s={0.95} older mood={k > 0.2 ? "sad" : "open"} talk={talk(f, F.years + 4, F.physicist0 + 16)} brow={k > 0.2 ? 1 : 0} armR={-8 - 160 * hand} look={-1} blink={blinkAt(f)} />
      </Room>
    </Stage>
  );
};

// The physicist has it tested: the hot beaker freezes first.
const Lab: React.FC = () => {
  const { f, t } = useT();
  const a = F.but0 - X;
  const b = F.y1969 - X;
  const ice = inOut(ramp(f, F.tested0, F.froze + 10));
  const iceCold = 0.55 * inOut(ramp(f, F.tested0 + 10, F.froze + 30));
  const steam = 1 - inOut(ramp(f, F.tested0, F.froze - 10));
  return (
    <Stage a={a} b={b} from={[540, 1100, 1.15]} to={[540, 1050, 1.0]}>
      <rect x={0} y={0} width={1080} height={1920} fill="#dfe9f2" />
      <rect x={0} y={1300} width={1080} height={620} fill="#9fb0bf" />
      <path d="M 0 1300 L 1080 1300" stroke={INK} strokeWidth={8} />
      <Beaker x={300} y={1300} s={1.3} water="#f3b3a0" ice={ice} t={t} steam={steam} temp={0.85 - 0.75 * ice} />
      <Beaker x={780} y={1300} s={1.3} water="#a9d3f2" ice={iceCold} temp={0.35 - 0.25 * iceCold} />
    </Stage>
  );
};

// 1969: the paper. Typeset as a title card; the page itself is not reproduced.
const Paper: React.FC = () => {
  const { f, fps } = useT();
  const { width: W, height: H } = useVideoConfig();
  const k = spring({ frame: f - F.y1969, fps, config: { damping: 18 } });
  const drift = ramp(f, F.y1969, F.but1);
  return (
    <AbsoluteFill style={{ background: "#f1dfbf" }}>
      <div
        style={{
          position: "absolute",
          left: W * 0.12,
          width: W * 0.76,
          top: H * 0.26,
          background: "#fbf7ec",
          padding: "54px 52px",
          border: `7px solid ${INK}`,
          borderRadius: 18,
          boxShadow: `14px 14px 0 ${INK}`,
          rotate: `${-3 + 2 * drift}deg`,
          scale: `${0.9 + 0.1 * k + 0.04 * drift}`,
          opacity: Math.min(1, k * 1.4),
          fontFamily: "'Liberation Serif', serif",
          color: "#1d1d1d",
        }}
      >
        <div style={{ fontSize: 30, letterSpacing: "0.08em", textTransform: "uppercase", color: "#666" }}>Physics Education · 1969</div>
        <div style={{ fontSize: 120, fontWeight: 700, marginTop: 24 }}>Cool?</div>
        <div style={{ fontSize: 40, marginTop: 16 }}>E B Mpemba and D G Osborne</div>
        {[0.95, 0.9, 0.97, 0.7, 0.93, 0.88, 0.6].map((w, i) => (
          <div key={i} style={{ height: 14, width: `${w * 100}%`, background: "#d9d1bd", marginTop: 22 }} />
        ))}
      </div>
      <HighlightTag from={F.called} x={W / 2} y={H * 0.8} text="THE MPEMBA EFFECT" />
    </AbsoluteFill>
  );
};

// 2016: a careful study finds hot water does not cool to 0 °C any faster.
const Study: React.FC = () => {
  const { t } = useT();
  const { width: W, height: H } = useVideoConfig();
  const a = F.but1 - X;
  const b = F.so0 - X;
  return (
    <>
      <Stage a={a} b={b} from={[540, 1000, 1.0]} to={[540, 1040, 1.12]}>
        <rect x={0} y={0} width={1080} height={1920} fill="#e4e8ee" />
        <rect x={0} y={1320} width={1080} height={600} fill="#a6b2bf" />
        <path d="M 0 1320 L 1080 1320" stroke={INK} strokeWidth={8} />
        <Beaker x={300} y={1320} s={1.1} water="#f3b3a0" t={t} steam={0.6} temp={0.7} />
        <Beaker x={780} y={1320} s={1.1} water="#a9d3f2" temp={0.3} />
      </Stage>
      <HighlightTag from={F.y2016} x={W / 2} y={H * 0.2} text="2016, BRITAIN" />
      <HighlightTag from={F.freezingPt} x={W / 2} y={H * 0.27} text="NO FASTER COOLING TO 0 °C" />
    </>
  );
};

// Placeholder for the owner's freezer-test footage: two mugs, one just boiled, one from the tap.
const TestSlot: React.FC = () => {
  const { t } = useT();
  const { width: W, height: H } = useVideoConfig();
  const a = F.so0 - X;
  const b = F.so1 - X;
  return (
    <>
      <Stage a={a} b={b} from={[540, 1000, 1.0]} to={[540, 1060, 1.1]}>
        <rect x={0} y={0} width={1080} height={1920} fill="#bfe1f2" />
        <rect x={0} y={1300} width={1080} height={620} fill="#e7f5fb" />
        <path d="M 0 1300 L 1080 1300" stroke={INK} strokeWidth={8} />
        <Mug x={300} y={1380} s={1.1} label="HOT" color="#d8452b" t={t} steam={1} />
        <Mug x={760} y={1380} s={1.1} label="TAP" color="#2f7fd0" />
      </Stage>
      <div style={{ position: "absolute", left: W * 0.08, right: W * 0.08, top: H * 0.1, padding: "22px 26px", border: "6px dashed #d8452b", background: "rgba(255,255,255,0.85)", fontFamily: CAPTION, fontWeight: 900, fontSize: 44, color: "#d8452b", textAlign: "center" }}>
        PLACEHOLDER: YOUR FREEZER-TEST FOOTAGE GOES HERE
      </div>
      <HighlightTag from={F.mugs} x={W / 2} y={H * 0.82} text="SAME AMOUNT OF WATER" />
    </>
  );
};

// The question: hot or cold?
const Ask: React.FC = () => {
  const { f, fps, t } = useT();
  const a = F.so1 - X;
  const k = pop(f, F.ask - 4, fps);
  return (
    <Stage a={a} b={F.end} from={[540, 1080, 1.1]} to={[540, 1000, 1.0]}>
      <Room {...ROOM}>
        <Fridge x={540} y={1560} s={1.0} open={1}>
          <Mug x={-100} y={-740} s={0.55} label="HOT" color="#d8452b" t={t} steam={1} />
          <Mug x={110} y={-740} s={0.55} label="COLD" color="#2f7fd0" />
        </Fridge>
        <text x={540} y={300} textAnchor="middle" fontFamily="sans-serif" fontWeight={900} fontSize={100} fill={INK} opacity={k} transform={`translate(540 300) scale(${0.6 + 0.4 * k}) translate(-540 -300)`}>
          HOT or COLD?
        </text>
      </Room>
    </Stage>
  );
};

const Ui: React.FC = () => {
  const { width: W, height: H } = useVideoConfig();
  return (
    <AbsoluteFill style={{ background: COLOR.white }}>
      <Shot a={0} b={F.scientists - X}><Hook /></Shot>
      <Shot a={F.scientists - X} b={F.name - X}><Argue /></Shot>
      <Shot a={F.name - X} b={F.oneDay - X}>
        <Kitchen />
        <HighlightTag from={F.name + 8} x={W / 2} y={H * 0.16} text="ERASTO MPEMBA" />
        <HighlightTag from={F.y1963} x={W / 2} y={H * 0.23} text="MAGAMBA SCHOOL, 1963" />
      </Shot>
      <Shot a={F.oneDay - X} b={F.hour - X}><Race /></Shot>
      <Shot a={F.hour - X} b={F.teacher - X}>
        <Later />
        <HighlightTag from={F.hour} to={F.frozen - 12} x={W / 2} y={H * 0.18} text="1 HOUR 30 MIN LATER" />
        <HighlightTag from={F.frozen} x={W * 0.27} y={H * 0.45} text="HIS: FROZEN" />
        <HighlightTag from={F.another + 6} x={W * 0.73} y={H * 0.45} text="STILL LIQUID" />
      </Shot>
      <Shot a={F.teacher - X} b={F.years - X}><Teacher /></Shot>
      <Shot a={F.years - X} b={F.but0 - X}>
        <Class />
        <HighlightTag from={F.years} to={F.laughed1 - 12} x={W / 2} y={H * 0.36} text="A VISITING PHYSICIST" />
        <HighlightTag from={F.laughed1} x={W / 2} y={H * 0.36} text="THE CLASS LAUGHED" />
      </Shot>
      <Shot a={F.but0 - X} b={F.y1969 - X}>
        <Lab />
        <HighlightTag from={F.froze} x={W * 0.28} y={H * 0.36} text="HOT FROZE FIRST" />
      </Shot>
      <Shot a={F.y1969 - X} b={F.but1 - X}><Paper /></Shot>
      <Shot a={F.but1 - X} b={F.so0 - X}><Study /></Shot>
      <Shot a={F.so0 - X} b={F.so1 - X}><TestSlot /></Shot>
      <Shot a={F.so1 - X} b={F.end + 30}><Ask /></Shot>
      <FollowCard from={FOLLOW} />
    </AbsoluteFill>
  );
};

export const mpembaEffect: Short = {
  slug: "mpemba-effect",
  title: "The schoolboy's ice cream that physics still argues about",
  edit,
  looks: [{ id: "Case", Set: () => null, cast: () => [] }],
  ui: () => <Ui />,
  music: "science",
  sfx: [
    { at: 0, name: "whoosh", volume: 0.18 },
    { at: F.laughed0, name: "pop", volume: 0.18 },
    { at: F.scientists, name: "pop", volume: 0.16 },
    { at: F.racing, name: "whoosh", volume: 0.16 },
    { at: F.hour, name: "tap", volume: 0.2 },
    { at: F.frozen, name: "sparkle", volume: 0.2 },
    { at: F.confused, name: "thud", volume: 0.18 },
    { at: F.laughed1, name: "pop", volume: 0.18 },
    { at: F.froze, name: "sparkle", volume: 0.2 },
    { at: F.y1969, name: "flick", volume: 0.2 },
    { at: F.freezingPt, name: "thud", volume: 0.2 },
    { at: F.ask, name: "pop", volume: 0.2 },
  ],
};
