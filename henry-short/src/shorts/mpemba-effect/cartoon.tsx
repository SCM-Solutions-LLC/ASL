import React from "react";

// Flat cartoon pieces for the Mpemba story (v2, Dec 16): one SVG world of 1080 x 1920 per shot,
// bold outlines, flat fills. Characters are drawn from a feet-centre origin so a shot can place
// them with x, y and a scale. Nothing here claims to show what the real people looked like (A6).

export const INK = "#1d1a17";
const SW = 7; // outline width at scale 1

export type Mood = "smile" | "grin" | "open" | "sad" | "flat" | "laugh" | "o";

const Mouth: React.FC<{ mood: Mood; y: number; talk?: number }> = ({ mood, y, talk = 0 }) => {
  const open = mood === "open" || mood === "laugh" || mood === "o" ? 1 : talk;
  if (mood === "o") return <ellipse cx={0} cy={y + 6} rx={11} ry={15} fill="#5a1f1a" stroke={INK} strokeWidth={5} />;
  if (open > 0.05) {
    const h = mood === "laugh" ? 30 : 10 + 18 * open;
    return (
      <g>
        <path d={`M -26 ${y} Q 0 ${y + h * 1.6} 26 ${y} Z`} fill="#5a1f1a" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        {mood === "laugh" ? <path d={`M -18 ${y + 2} L 18 ${y + 2}`} stroke="#fff" strokeWidth={6} /> : null}
      </g>
    );
  }
  const d =
    mood === "sad" ? `M -20 ${y + 12} Q 0 ${y - 4} 20 ${y + 12}` : mood === "flat" ? `M -16 ${y + 4} L 16 ${y + 4}` : mood === "grin" ? `M -26 ${y} Q 0 ${y + 26} 26 ${y}` : `M -20 ${y} Q 0 ${y + 18} 20 ${y}`;
  return <path d={d} fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />;
};

const Eyes: React.FC<{ y: number; blink: number; look?: number; mood: Mood; brow?: number }> = ({ y, blink, look = 0, mood, brow = 0 }) => {
  const closed = mood === "laugh";
  const ry = closed ? 2 : 14 * (1 - blink) + 1.5;
  return (
    <g>
      {[-1, 1].map((s) => (
        <g key={s} transform={`translate(${s * 30} ${y})`}>
          {closed ? (
            <path d="M -12 4 Q 0 -10 12 4" fill="none" stroke={INK} strokeWidth={6} strokeLinecap="round" />
          ) : (
            <>
              <ellipse rx={12} ry={ry} fill="#fff" stroke={INK} strokeWidth={4} />
              {blink < 0.6 ? <circle cx={look * 5} cy={2} r={6.5} fill={INK} /> : null}
            </>
          )}
          {/* brow: positive raises the inner end (worried), negative lowers it (cross) */}
          <path d={`M ${s * 15} ${-27 + Math.max(0, -brow) * 2} L ${-s * 13} ${-29 - brow * 9}`} stroke={INK} strokeWidth={6} strokeLinecap="round" />
        </g>
      ))}
    </g>
  );
};

const Arm: React.FC<{ x: number; y: number; a: number; len: number; sleeve: string; skin: string; hold?: React.ReactNode }> = ({ x, y, a, len, sleeve, skin, hold }) => (
  <g transform={`translate(${x} ${y}) rotate(${a})`}>
    <rect x={-15} y={-6} width={30} height={len} rx={15} fill={skin} stroke={INK} strokeWidth={SW} />
    <rect x={-19} y={-12} width={38} height={len * 0.42} rx={16} fill={sleeve} stroke={INK} strokeWidth={SW} />
    <circle cx={0} cy={len} r={17} fill={skin} stroke={INK} strokeWidth={SW} />
    {hold ? <g transform={`translate(0 ${len}) rotate(${-a})`}>{hold}</g> : null}
  </g>
);

export type Pose = {
  armL?: number; // degrees from hanging straight down; positive swings forward/out to the viewer's left
  armR?: number;
  mood?: Mood;
  blink?: number;
  look?: number;
  brow?: number;
  talk?: number;
  tilt?: number;
  bob?: number;
  holdL?: React.ReactNode;
  holdR?: React.ReactNode;
  walk?: number; // leg swing in degrees (signed); animate as a sine for a stride
};

// A schoolboy: white school shirt, khaki shorts. Origin at the feet, about 520 tall at scale 1.
export const Kid: React.FC<{ x: number; y: number; s?: number; skin?: string; shirt?: string; shorts?: string; hair?: string; older?: boolean } & Pose> = ({
  x,
  y,
  s = 1,
  skin = "#6e4128",
  shirt = "#f7f5ee",
  shorts = "#b49663",
  hair = "#1b1410",
  older = false,
  armL = 8,
  armR = -8,
  mood = "smile",
  blink = 0,
  look = 0,
  brow = 0,
  talk = 0,
  tilt = 0,
  bob = 0,
  holdL,
  holdR,
  walk = 0,
}) => {
  const tall = older ? 1.12 : 1;
  return (
    <g transform={`translate(${x} ${y + bob}) scale(${s})`}>
      <g transform={`scale(1 ${tall}) translate(0 0)`}>
        {/* legs */}
        {[-1, 1].map((k) => (
          <g key={k} transform={`rotate(${k * walk} ${k * 26} -150)`}>
            <rect x={k * 26 - 16} y={-150} width={32} height={140} rx={14} fill={skin} stroke={INK} strokeWidth={SW} />
            <path d={`M ${k * 26 - 26} -8 Q ${k * 26} -26 ${k * 26 + 30} -8 L ${k * 26 + 30} 4 L ${k * 26 - 26} 4 Z`} fill="#2b2420" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
          </g>
        ))}
        {/* shorts (long trousers when older) */}
        {older ? (
          [-1, 1].map((k) => <rect key={k} x={k * 26 - 22} y={-200} width={44} height={190} rx={12} fill="#3b4a5c" stroke={INK} strokeWidth={SW} />)
        ) : (
          <path d="M -62 -230 L 62 -230 L 68 -120 L 6 -120 L 0 -150 L -6 -120 L -68 -120 Z" fill={shorts} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
        )}
      </g>
      <g transform={`translate(0 ${-230 * tall}) rotate(${tilt})`}>
        {/* arms behind the torso */}
        <Arm x={-64} y={-150} a={armL} len={140} sleeve={shirt} skin={skin} hold={holdL} />
        <Arm x={64} y={-150} a={armR} len={140} sleeve={shirt} skin={skin} hold={holdR} />
        {/* torso */}
        <path d="M -70 -170 Q -78 -60 -66 10 L 66 10 Q 78 -60 70 -170 Q 0 -190 -70 -170 Z" fill={shirt} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
        <path d="M -28 -178 L 0 -140 L 28 -178" fill="none" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        {[-110, -70, -30].map((by) => (
          <circle key={by} cx={0} cy={by} r={4.5} fill={INK} />
        ))}
        {/* neck + head */}
        <rect x={-20} y={-205} width={40} height={40} fill={skin} stroke={INK} strokeWidth={SW} />
        <g transform="translate(0 -290)">
          <ellipse cx={-92} cy={10} rx={18} ry={24} fill={skin} stroke={INK} strokeWidth={SW} />
          <ellipse cx={92} cy={10} rx={18} ry={24} fill={skin} stroke={INK} strokeWidth={SW} />
          <ellipse cx={0} cy={0} rx={92} ry={102} fill={skin} stroke={INK} strokeWidth={SW} />
          <path d="M -90 -18 Q -96 -96 -20 -104 Q 60 -112 90 -40 Q 94 -20 88 -14 Q 60 -66 0 -70 Q -60 -66 -90 -18 Z" fill={hair} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <Eyes y={4} blink={blink} look={look} mood={mood} brow={brow} />
          <path d="M -6 26 Q 0 38 8 30" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
          <Mouth mood={mood} y={52} talk={talk} />
        </g>
      </g>
    </g>
  );
};

// An adult: shirt and trousers, optional tie, glasses and jacket. About 640 tall at scale 1.
export const Adult: React.FC<
  { x: number; y: number; s?: number; skin?: string; shirt?: string; trousers?: string; tie?: string; jacket?: string; hair?: string; bald?: boolean; glasses?: boolean; moustache?: boolean } & Pose
> = ({
  x,
  y,
  s = 1,
  skin = "#5b3521",
  shirt = "#dfe8f2",
  trousers = "#34302c",
  tie,
  jacket,
  hair = "#191310",
  bald = false,
  glasses = false,
  moustache = false,
  armL = 8,
  armR = -8,
  mood = "flat",
  blink = 0,
  look = 0,
  brow = 0,
  talk = 0,
  tilt = 0,
  bob = 0,
  holdL,
  holdR,
}) => (
  <g transform={`translate(${x} ${y + bob}) scale(${s})`}>
    {[-1, 1].map((k) => (
      <g key={k}>
        <rect x={k * 30 - 24} y={-300} width={48} height={292} rx={14} fill={trousers} stroke={INK} strokeWidth={SW} />
        <path d={`M ${k * 30 - 32} -8 Q ${k * 30} -28 ${k * 30 + 38} -8 L ${k * 30 + 38} 4 L ${k * 30 - 32} 4 Z`} fill="#1e1a17" stroke={INK} strokeWidth={SW} />
      </g>
    ))}
    <g transform={`translate(0 -300) rotate(${tilt})`}>
      <Arm x={-74} y={-200} a={armL} len={180} sleeve={jacket ?? shirt} skin={skin} hold={holdL} />
      <Arm x={74} y={-200} a={armR} len={180} sleeve={jacket ?? shirt} skin={skin} hold={holdR} />
      <path d="M -80 -220 Q -88 -80 -76 10 L 76 10 Q 88 -80 80 -220 Q 0 -240 -80 -220 Z" fill={jacket ?? shirt} stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
      {jacket ? <path d="M -40 -226 L 0 -120 L 40 -226 Z" fill={shirt} stroke={INK} strokeWidth={5} strokeLinejoin="round" /> : null}
      {tie ? <path d="M -10 -214 L 10 -214 L 16 -120 L 0 -100 L -16 -120 Z" fill={tie} stroke={INK} strokeWidth={5} strokeLinejoin="round" /> : null}
      <rect x={-22} y={-258} width={44} height={44} fill={skin} stroke={INK} strokeWidth={SW} />
      <g transform="translate(0 -350)">
        <ellipse cx={-90} cy={10} rx={17} ry={23} fill={skin} stroke={INK} strokeWidth={SW} />
        <ellipse cx={90} cy={10} rx={17} ry={23} fill={skin} stroke={INK} strokeWidth={SW} />
        <ellipse cx={0} cy={0} rx={88} ry={104} fill={skin} stroke={INK} strokeWidth={SW} />
        {bald ? (
          <path d="M -88 6 Q -96 -40 -70 -50 L -70 -10 Z M 88 6 Q 96 -40 70 -50 L 70 -10 Z" fill={hair} stroke={INK} strokeWidth={4} />
        ) : (
          <path d="M -88 -14 Q -94 -100 -10 -106 Q 70 -110 90 -30 Q 92 -16 86 -10 Q 70 -60 10 -66 Q -40 -50 -88 -14 Z" fill={hair} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
        )}
        <Eyes y={4} blink={blink} look={look} mood={mood} brow={brow} />
        {glasses ? (
          <g fill="none" stroke={INK} strokeWidth={5}>
            <circle cx={-30} cy={6} r={22} />
            <circle cx={30} cy={6} r={22} />
            <path d="M -8 4 L 8 4" />
          </g>
        ) : null}
        <path d="M -6 28 Q 0 40 8 32" fill="none" stroke={INK} strokeWidth={5} strokeLinecap="round" />
        {moustache ? <path d="M -30 46 Q 0 34 30 46 Q 0 54 -30 46 Z" fill={hair} stroke={INK} strokeWidth={4} /> : null}
        <Mouth mood={mood} y={56} talk={talk} />
      </g>
    </g>
  </g>
);

// ------------------------------------------------------------------ props

export const Steam: React.FC<{ x: number; y: number; t: number; o?: number; w?: number }> = ({ x, y, t, o = 1, w = 1 }) => (
  <g opacity={o} transform={`translate(${x} ${y}) scale(${w})`}>
    {[0, 1, 2].map((i) => {
      const p = (t * 0.6 + i / 3) % 1;
      return (
        <path
          key={i}
          d={`M ${-40 + i * 40} 0 q -22 -40 0 -80 q 22 -40 0 -80`}
          transform={`translate(${Math.sin(t * 2 + i) * 8} ${-p * 90})`}
          fill="none"
          stroke="#ffffff"
          strokeWidth={16}
          style={{ filter: "drop-shadow(0 0 3px rgba(80,90,100,0.45))" }}
          strokeLinecap="round"
          opacity={Math.sin(p * Math.PI) * 0.9}
        />
      );
    })}
  </g>
);

// A metal ice-cream tray seen from the front and a little above. state: 0 liquid, 1 frozen.
export const Tray: React.FC<{ x: number; y: number; s?: number; frozen?: number; milk?: string; t?: number; steam?: number }> = ({ x, y, s = 1, frozen = 0, milk = "#fbf6ea", t = 0, steam = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M -150 -40 L 150 -40 L 130 40 L -130 40 Z" fill="#c9ced3" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
    <ellipse cx={0} cy={-40} rx={150} ry={26} fill="#dfe3e7" stroke={INK} strokeWidth={SW} />
    <ellipse cx={0} cy={-36} rx={128} ry={18} fill={milk} stroke={INK} strokeWidth={4} />
    {frozen < 0.5 ? (
      <path d={`M -90 ${-36 + Math.sin(t * 6) * 2} q 30 -6 60 0 t 60 0 t 60 0`} fill="none" stroke="#e8dcc2" strokeWidth={4} opacity={1 - frozen * 2} />
    ) : null}
    {frozen > 0 ? (
      <g opacity={frozen}>
        <ellipse cx={0} cy={-36} rx={128} ry={18} fill="#ffffff" />
        {[-90, -40, 20, 70, 100].map((fx, i) => (
          <path key={i} d={`M ${fx} -46 l 8 10 l -8 10 l -8 -10 Z`} fill="#bfe3ff" stroke="#7fb3dc" strokeWidth={2} />
        ))}
        <path d="M -150 -40 L 150 -40" stroke="#bfe3ff" strokeWidth={8} opacity={0.7} />
      </g>
    ) : null}
    {steam > 0 ? <Steam x={0} y={-60} t={t} o={steam} w={0.8} /> : null}
  </g>
);

// An old upright fridge with the freezer compartment at the top, door open to the left.
export const Fridge: React.FC<{ x: number; y: number; s?: number; open?: number; children?: React.ReactNode }> = ({ x, y, s = 1, open = 1, children }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-260} y={-1100} width={520} height={1100} rx={60} fill="#f2efe6" stroke={INK} strokeWidth={SW} />
    {/* freezer compartment */}
    <rect x={-210} y={-1040} width={420} height={330} rx={20} fill="#bfe1f2" stroke={INK} strokeWidth={SW} />
    <rect x={-210} y={-1040} width={420} height={60} rx={20} fill="#e7f5fb" stroke={INK} strokeWidth={5} />
    <path d="M -210 -800 L 210 -800" stroke={INK} strokeWidth={5} />
    {/* lower shelves */}
    <rect x={-210} y={-670} width={420} height={600} rx={20} fill="#e9f1f4" stroke={INK} strokeWidth={SW} />
    {[-520, -370, -220].map((sy) => (
      <path key={sy} d={`M -210 ${sy} L 210 ${sy}`} stroke="#9fb4bf" strokeWidth={6} />
    ))}
    <g>{children}</g>
    {/* the door, swung open toward the viewer's left */}
    <g transform={`translate(-260 -1100) scale(${1 - 0.82 * open} 1)`}>
      <rect x={0} y={0} width={520} height={1100} rx={60} fill="#f7f4eb" stroke={INK} strokeWidth={SW / Math.max(0.2, 1 - 0.82 * open)} />
      <rect x={430} y={420} width={26} height={220} rx={12} fill="#b7b2a6" stroke={INK} strokeWidth={4} />
    </g>
  </g>
);

export const Mug: React.FC<{ x: number; y: number; s?: number; label: string; color: string; t?: number; steam?: number; ice?: number }> = ({ x, y, s = 1, label, color, t = 0, steam = 0, ice = 0 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <path d="M 110 -170 q 80 0 80 70 q 0 70 -80 70" fill="none" stroke={INK} strokeWidth={30} />
    <path d="M 110 -170 q 80 0 80 70 q 0 70 -80 70" fill="none" stroke="#f4f1ea" strokeWidth={16} />
    <path d="M -120 -220 L 120 -220 L 108 0 Q 0 16 -108 0 Z" fill="#f4f1ea" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
    <ellipse cx={0} cy={-220} rx={120} ry={26} fill={ice > 0.5 ? "#e9f6ff" : "#8cc5ea"} stroke={INK} strokeWidth={SW} />
    <rect x={-80} y={-140} width={160} height={66} rx={10} fill={color} stroke={INK} strokeWidth={5} />
    <text x={0} y={-94} textAnchor="middle" fontFamily="sans-serif" fontWeight={900} fontSize={44} fill="#fff">
      {label}
    </text>
    {steam > 0 ? <Steam x={0} y={-250} t={t} o={steam} /> : null}
  </g>
);

export const Pot: React.FC<{ x: number; y: number; s?: number; t: number }> = ({ x, y, s = 1, t }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    {[-70, 0, 70].map((fx, i) => (
      <path key={i} d={`M ${fx - 30} 60 q 30 ${-70 - Math.sin(t * 9 + i) * 18} 60 0 Z`} fill="#ff9f1c" stroke="#e85d04" strokeWidth={5} />
    ))}
    <rect x={-200} y={56} width={400} height={30} rx={10} fill="#3a3a3a" stroke={INK} strokeWidth={SW} />
    <path d="M -170 -150 L 170 -150 L 150 50 L -150 50 Z" fill="#9aa3ab" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
    <ellipse cx={0} cy={-150} rx={170} ry={34} fill="#fbf6ea" stroke={INK} strokeWidth={SW} />
    {[0, 1, 2, 3].map((i) => {
      const p = (t * 1.3 + i * 0.27) % 1;
      return <circle key={i} cx={-90 + i * 60} cy={-150} r={6 + 14 * Math.sin(p * Math.PI)} fill="#fff" stroke="#d9cfb8" strokeWidth={3} />;
    })}
    <rect x={-250} y={-140} width={80} height={24} rx={10} fill="#4a4a4a" stroke={INK} strokeWidth={5} />
    <Steam x={0} y={-190} t={t} />
  </g>
);

export const Clock: React.FC<{ x: number; y: number; r?: number; spin: number }> = ({ x, y, r = 130, spin }) => (
  <g transform={`translate(${x} ${y})`}>
    <circle r={r} fill="#fff" stroke={INK} strokeWidth={SW + 2} />
    {Array.from({ length: 12 }, (_, i) => (
      <path key={i} d={`M 0 ${-r + 14} L 0 ${-r + 30}`} transform={`rotate(${i * 30})`} stroke={INK} strokeWidth={6} strokeLinecap="round" />
    ))}
    <path d={`M 0 0 L 0 ${-r * 0.5}`} transform={`rotate(${spin * 30})`} stroke={INK} strokeWidth={12} strokeLinecap="round" />
    <path d={`M 0 0 L 0 ${-r * 0.78}`} transform={`rotate(${spin * 360})`} stroke="#d8452b" strokeWidth={8} strokeLinecap="round" />
    <circle r={12} fill={INK} />
  </g>
);

// Rooms: a flat wall with a darker lower band and a floor.
export const Room: React.FC<{ wall: string; band: string; floor: string; horizon?: number; children?: React.ReactNode }> = ({ wall, band, floor, horizon = 1420, children }) => (
  <>
    <rect x={0} y={0} width={1080} height={1920} fill={wall} />
    <rect x={0} y={horizon - 380} width={1080} height={380} fill={band} />
    <path d={`M 0 ${horizon - 380} L 1080 ${horizon - 380}`} stroke={INK} strokeWidth={6} opacity={0.5} />
    <rect x={0} y={horizon} width={1080} height={1920 - horizon} fill={floor} />
    <path d={`M 0 ${horizon} L 1080 ${horizon}`} stroke={INK} strokeWidth={8} />
    {children}
  </>
);

export const Chalkboard: React.FC<{ x: number; y: number; w: number; h: number; lines: string[]; size?: number }> = ({ x, y, w, h, lines, size = 64 }) => (
  <g transform={`translate(${x} ${y})`}>
    <rect x={-w / 2 - 18} y={-18} width={w + 36} height={h + 36} rx={10} fill="#8a5a33" stroke={INK} strokeWidth={SW} />
    <rect x={-w / 2} y={0} width={w} height={h} fill="#2f4a3a" stroke={INK} strokeWidth={4} />
    {lines.map((l, i) => (
      <text key={i} x={0} y={h / 2 - ((lines.length - 1) * size * 0.65) + i * size * 1.3 + size * 0.35} textAnchor="middle" fontFamily="'Permanent Marker', 'Comic Sans MS', sans-serif" fontSize={size} fill="#f2f2ea" opacity={0.92}>
        {l}
      </text>
    ))}
  </g>
);

export const Desk: React.FC<{ x: number; y: number; s?: number }> = ({ x, y, s = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-170} y={-150} width={340} height={40} rx={8} fill="#b9814a" stroke={INK} strokeWidth={SW} />
    <rect x={-150} y={-112} width={28} height={112} fill="#8a5a33" stroke={INK} strokeWidth={SW} />
    <rect x={122} y={-112} width={28} height={112} fill="#8a5a33" stroke={INK} strokeWidth={SW} />
  </g>
);

// A rounded speech bubble with its tail pointing at (tx, ty).
export const Bubble: React.FC<{ x: number; y: number; w: number; h: number; tx: number; ty: number; children: React.ReactNode; k?: number }> = ({ x, y, w, h, tx, ty, children, k = 1 }) => (
  <g transform={`translate(${x} ${y}) scale(${k})`} opacity={Math.min(1, k * 1.5)}>
    <path d={`M ${-w * 0.12} ${h / 2 - 6} L ${tx - x} ${ty - y} L ${w * 0.08} ${h / 2 - 6} Z`} fill="#fff" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
    <rect x={-w / 2} y={-h / 2} width={w} height={h} rx={44} fill="#fff" stroke={INK} strokeWidth={SW} />
    <path d={`M ${-w * 0.12 + 6} ${h / 2 - 4} L ${w * 0.08 - 6} ${h / 2 - 4}`} stroke="#fff" strokeWidth={12} />
    <foreignObject x={-w / 2 + 30} y={-h / 2 + 16} width={w - 60} height={h - 32}>
      <div style={{ width: "100%", height: "100%", display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center", fontFamily: "Inter, sans-serif", fontWeight: 800, color: INK, fontSize: 46, lineHeight: 1.15 }}>
        {children}
      </div>
    </foreignObject>
  </g>
);

export const blinkAt = (f: number, seed = 0) => {
  const p = (f + seed * 37) % 97;
  return p < 3 ? 1 - Math.abs(p - 1.5) / 1.5 : 0;
};

// A lab beaker with a thermometer; ice 0..1 turns the water white from the top down.
export const Beaker: React.FC<{ x: number; y: number; s?: number; water: string; ice?: number; t?: number; steam?: number; temp?: number }> = ({ x, y, s = 1, water, ice = 0, t = 0, steam = 0, temp = 0.5 }) => (
  <g transform={`translate(${x} ${y}) scale(${s})`}>
    <rect x={-120} y={-250} width={240} height={250} rx={18} fill={water} opacity={0.85} />
    <rect x={-120} y={-250} width={240} height={250 * ice} rx={18} fill="#eef8ff" />
    {ice > 0.05
      ? [-70, -10, 50].map((cx, i) => <path key={i} d={`M ${cx} ${-230 + 200 * ice * (0.3 + 0.2 * i)} l 14 14 l -14 14 l -14 -14 Z`} fill="#bfe3ff" stroke="#7fb3dc" strokeWidth={3} opacity={ice} />)
      : null}
    <path d="M -140 -330 L -120 -320 L -120 0 Q -120 20 -100 20 L 100 20 Q 120 20 120 0 L 120 -330" fill="none" stroke={INK} strokeWidth={SW} strokeLinejoin="round" />
    {[-200, -140, -80].map((my) => (
      <path key={my} d={`M 120 ${my} L 90 ${my}`} stroke={INK} strokeWidth={5} />
    ))}
    <rect x={30} y={-420} width={22} height={380} rx={11} fill="#fff" stroke={INK} strokeWidth={5} />
    <rect x={35} y={-40 - 320 * temp} width={12} height={320 * temp} fill="#d8452b" />
    <circle cx={41} cy={-40} r={20} fill="#d8452b" stroke={INK} strokeWidth={5} />
    {steam > 0 ? <Steam x={-30} y={-280} t={t} o={steam} w={0.8} /> : null}
  </g>
);
