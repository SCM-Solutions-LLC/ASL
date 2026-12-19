import React, { useLayoutEffect, useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { random } from "remotion";
import * as THREE from "three";

// 3D illustration of Newgrange for the solstice short. One model, drawn from the published
// dimensions (script/newgrange-solstice.txt, SOURCES, "On-screen"):
//  - passage: 19 m from the entrance, its floor climbing +8% (P24), lined with upright stones and
//    roofed with slabs;
//  - roof-box: a slot 0.9 m wide and 0.3 m high over the door lintel (PB26);
//  - chamber: cruciform, three recesses, corbelled roof about 6 m high (P24), a basin stone in the end
//    recess and the three-spiral stone C10 on the right-hand side of the end recess (P24);
//  - mound: about 80 m across and 11 m high (PB26: base diameters of nearly 90 m, cairn heights over
//    10 m), with a white quartz facade wall either side of the entrance.
// Units are metres. x runs along the passage axis from the entrance (x = 0) into the tomb, y is up,
// z is across. Looking in from the entrance (+x), the right-hand side is +z.
// The sun rises in front of the entrance (-x). `cut` slices the model along the passage (keeps z > CUT)
// so the passage and chamber are seen side-on, with a section face drawn in earth colours.
// Everything is a pure function of props: renders are deterministic.

export type V3 = [number, number, number];
const sat = (x: number) => Math.max(0, Math.min(1, x));

export const PASSAGE = 19;
export const SLOPE = 0.08;
export const floorY = (x: number) => (x <= PASSAGE ? SLOPE * Math.max(0, x) : SLOPE * PASSAGE);
export const CH0 = PASSAGE; // chamber starts
export const CH_FLOOR = SLOPE * PASSAGE; // 1.52 m above the entrance sill
export const END_RECESS: [number, number] = [24.6, 26.6];
export const BASIN_X = 25.4; // basin stone in the end recess; its front edge is about 24.9
export const C10: V3 = [25.6, CH_FLOOR + 0.8, 1.05]; // right-hand side of the end recess
export const SLOT: V3 = [-0.6, 2.2, 0]; // roof-box opening, centre
export const BEAM_END_TODAY = 24.9; // O'Kelly: "as far as the front edge of the basin stone"
export const BEAM_END_3200BC = 26.4; // Ray / P24: could have reached the back stone of the end recess
const CUT = -0.15;
const MOUND_C = 36;
const MOUND_R = 38;
const MOUND_H = 11;

// ------------------------------------------------------------------ textures (seeded, made once)

const memo = <T,>(f: () => T) => {
  let v: T | null = null;
  return () => (v ??= f());
};

const canvasTex = (w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...repeat);
  }
  t.anisotropy = 8;
  return t;
};

const speckle = (g: CanvasRenderingContext2D, w: number, h: number, base: string, dots: [string, number, number][], seed: string) => {
  g.fillStyle = base;
  g.fillRect(0, 0, w, h);
  let k = 0;
  for (const [col, n, size] of dots) {
    g.fillStyle = col;
    for (let i = 0; i < n; i++) {
      const x = random(`${seed}-x-${k}`) * w;
      const y = random(`${seed}-y-${k}`) * h;
      const r = size * (0.4 + random(`${seed}-r-${k}`));
      g.globalAlpha = 0.25 + 0.6 * random(`${seed}-a-${k}`);
      g.beginPath();
      g.ellipse(x, y, r, r * (0.5 + random(`${seed}-e-${k}`) * 0.6), random(`${seed}-o-${k}`) * 3, 0, Math.PI * 2);
      g.fill();
      k++;
    }
  }
  g.globalAlpha = 1;
};

const stoneTex = memo(() => canvasTex(512, 512, (g) => speckle(g, 512, 512, "#7d776d", [["#5c574f", 900, 7], ["#9b958a", 700, 5], ["#4a463f", 300, 3], ["#a8a294", 200, 2]], "stone")));
const quartzTex = memo(() =>
  canvasTex(1024, 256, (g) => {
    speckle(g, 1024, 256, "#e9ebe8", [["#ffffff", 1400, 10], ["#c9cdc9", 900, 8], ["#8a8e90", 160, 7], ["#5f6366", 50, 5]], "quartz");
  }, [10, 1]),
);
const grassTex = memo(() => canvasTex(512, 512, (g) => speckle(g, 512, 512, "#4f6b33", [["#5f7d3d", 1600, 6], ["#3e5627", 1200, 5], ["#6e8c48", 600, 3]], "grass"), [24, 24]));
const earthTex = memo(() =>
  canvasTex(1024, 512, (g) => {
    // the cairn in section: layers of water-rolled stones in earth
    g.fillStyle = "#5a4634";
    g.fillRect(0, 0, 1024, 512);
    for (let i = 0; i < 2600; i++) {
      const x = random(`ea-x-${i}`) * 1024;
      const y = random(`ea-y-${i}`) * 512;
      const r = 4 + 10 * random(`ea-r-${i}`);
      const v = 70 + Math.floor(70 * random(`ea-v-${i}`));
      g.fillStyle = `rgb(${v + 20},${v + 10},${v})`;
      g.beginPath();
      g.ellipse(x, y, r, r * 0.7, random(`ea-o-${i}`) * 3, 0, Math.PI * 2);
      g.fill();
    }
  }, [6, 2]),
);

// A three-spiral motif, drawn as carved grooves on a stone face.
export const drawSpirals = (g: CanvasRenderingContext2D, w: number, h: number, stroke: string, lw: number) => {
  g.strokeStyle = stroke;
  g.lineWidth = lw;
  g.lineCap = "round";
  const spiral = (cx: number, cy: number, R: number, turns: number, dir: number) => {
    g.beginPath();
    for (let i = 0; i <= 200; i++) {
      const t = i / 200;
      const a = dir * t * turns * Math.PI * 2;
      const r = R * t;
      const x = cx + Math.cos(a) * r;
      const y = cy + Math.sin(a) * r;
      if (i === 0) g.moveTo(x, y);
      else g.lineTo(x, y);
    }
    g.stroke();
  };
  const R = Math.min(w, h) * 0.2;
  spiral(w * 0.32, h * 0.38, R, 3, 1);
  spiral(w * 0.68, h * 0.38, R, 3, -1);
  spiral(w * 0.5, h * 0.7, R, 3, 1);
};
const c10Tex = memo(() =>
  canvasTex(512, 512, (g) => {
    speckle(g, 512, 512, "#827b70", [["#5c574f", 600, 6], ["#9b958a", 500, 4]], "c10");
    drawSpirals(g, 512, 512, "rgba(40,34,28,0.85)", 16);
    g.translate(3, 3);
    drawSpirals(g, 512, 512, "rgba(200,190,170,0.35)", 6);
  }),
);
const k1Tex = memo(() =>
  canvasTex(1024, 384, (g) => {
    speckle(g, 1024, 384, "#7f786c", [["#5c574f", 900, 6], ["#9b958a", 700, 4]], "k1");
    g.save();
    g.scale(0.5, 1);
    drawSpirals(g, 1024, 384, "rgba(40,34,28,0.8)", 14);
    g.restore();
    g.save();
    g.translate(560, 0);
    g.scale(0.45, 1);
    drawSpirals(g, 1024, 384, "rgba(40,34,28,0.8)", 14);
    g.restore();
  }),
);
const glowTex = memo(() =>
  canvasTex(256, 256, (g) => {
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    r.addColorStop(0, "rgba(255,255,255,1)");
    r.addColorStop(0.2, "rgba(255,255,255,0.7)");
    r.addColorStop(0.5, "rgba(255,255,255,0.15)");
    r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r;
    g.fillRect(0, 0, 256, 256);
  }),
);

// ------------------------------------------------------------------ camera

const Rig: React.FC<{ pos: V3; look: V3; fov: number; exposure: number }> = ({ pos, look, fov, exposure }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const gl = useThree((s) => s.gl);
  useLayoutEffect(() => {
    // constructor options can't set these; they live on the renderer
    gl.localClippingEnabled = true;
    gl.toneMappingExposure = exposure;
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 0.03;
    camera.far = 3000;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.03, 3000);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

// ------------------------------------------------------------------ the stones

type Box = { p: V3; s: V3; r: number; tone: number };

const passageStones = (): Box[] => {
  const out: Box[] = [];
  let i = 0;
  for (let x = 0.4; x < PASSAGE - 0.3; x += 0.95) {
    // the real passage bends a little; a gentle wobble keeps it from looking machined
    const wob = 0.08 * Math.sin(x * 0.7);
    for (const side of [-1, 1]) {
      const h = 1.55 + 0.35 * random(`ps-h-${i}`);
      out.push({ p: [x, floorY(x) + h / 2 - 0.1, side * (0.62 + 0.05 * random(`ps-z-${i}`)) + wob], s: [0.85 + 0.15 * random(`ps-l-${i}`), h, 0.32], r: (random(`ps-r-${i}`) - 0.5) * 0.12, tone: random(`ps-t-${i}`) });
      i++;
    }
    out.push({ p: [x, floorY(x) + 1.95, wob], s: [1.0, 0.32, 1.9], r: 0, tone: random(`ps-lt-${i}`) });
    i++;
  }
  return out;
};

// The cruciform chamber: wall stones around a cross-shaped floor, and a corbelled roof of
// overlapping courses closing to a capstone about 6 m above the floor.
const chamberStones = (): Box[] => {
  const out: Box[] = [];
  const y0 = CH_FLOOR;
  let i = 0;
  const wall = (x0: number, z0: number, x1: number, z1: number) => {
    const len = Math.hypot(x1 - x0, z1 - z0);
    const n = Math.max(1, Math.round(len / 1.0));
    const ang = Math.atan2(z1 - z0, x1 - x0);
    for (let k = 0; k < n; k++) {
      const t = (k + 0.5) / n;
      const h = 1.8 + 0.5 * random(`cs-h-${i}`);
      out.push({ p: [x0 + (x1 - x0) * t, y0 + h / 2 - 0.1, z0 + (z1 - z0) * t], s: [len / n + 0.05, h, 0.4], r: -ang, tone: random(`cs-t-${i}`) });
      i++;
    }
  };
  // central space x 19..22, z -1.1..1.1; side recesses x 22..24.4 out to z ±3; end recess x 24.6..26.6
  wall(CH0, 1.1, 21.9, 1.6);
  wall(CH0, -1.1, 21.9, -1.6);
  wall(21.9, 1.6, 21.9, 3.0);
  wall(21.9, -1.6, 21.9, -3.0);
  wall(21.9, 3.0, 24.4, 3.0);
  wall(21.9, -3.0, 24.4, -3.0);
  wall(24.4, 3.0, 24.4, 1.3);
  wall(24.4, -3.0, 24.4, -1.3);
  wall(24.4, 1.3, 26.6, 1.3);
  wall(24.4, -1.3, 26.6, -1.3);
  wall(26.6, 1.3, 26.6, -1.3);
  // corbelled roof: octagonal courses of slabs, each stepping in
  const cx = 22.8;
  for (let c = 0; c < 9; c++) {
    const r = 3.4 - c * 0.34;
    const y = y0 + 2.2 + c * 0.42;
    const n = 8;
    for (let k = 0; k < n; k++) {
      const a = (k / n) * Math.PI * 2 + c * 0.2;
      out.push({ p: [cx + Math.cos(a) * r, y, Math.sin(a) * r], s: [0.9 * r * 0.9 + 0.4, 0.45, 0.9], r: -a + Math.PI / 2, tone: random(`cr-t-${c}-${k}`) });
    }
  }
  out.push({ p: [cx, y0 + 6.0, 0], s: [1.6, 0.4, 1.6], r: 0.3, tone: 0.5 }); // capstone
  return out;
};

const Stones: React.FC<{ boxes: Box[]; clip: THREE.Plane[] }> = ({ boxes, clip }) => {
  const mats = useMemo(
    () =>
      [0.78, 0.9, 1.0].map(
        (k) => new THREE.MeshStandardMaterial({ map: stoneTex(), color: new THREE.Color(k, k * 0.98, k * 0.94), roughness: 0.95, clippingPlanes: clip, clipShadows: true }),
      ),
    [clip],
  );
  return (
    <>
      {boxes.map((b, i) => (
        <mesh key={i} position={b.p} rotation={[0, b.r, 0]} material={mats[Math.floor(b.tone * 3) % 3]} castShadow receiveShadow>
          <boxGeometry args={b.s} />
        </mesh>
      ))}
    </>
  );
};

// The front: the door between two uprights, its lintel, the roof-box slot above, the quartz wall
// either side, and the entrance stone K1 lying in front.
const Front: React.FC<{ clip: THREE.Plane[]; slotGlow: number }> = ({ clip, slotGlow }) => {
  const stone = useMemo(() => new THREE.MeshStandardMaterial({ map: stoneTex(), color: "#b8b2a6", roughness: 0.95, clippingPlanes: clip }), [clip]);
  const quartz = useMemo(() => new THREE.MeshStandardMaterial({ map: quartzTex(), roughness: 0.75, side: THREE.DoubleSide, clippingPlanes: clip }), [clip]);
  const k1 = useMemo(() => new THREE.MeshStandardMaterial({ map: k1Tex(), roughness: 0.95 }), []);
  const segs = useMemo(() => {
    const gap = 1.15 / MOUND_R;
    const span = 0.62;
    const base = (3 * Math.PI) / 2; // direction -x from the mound centre
    return [
      [base - span, span - gap],
      [base + gap, span - gap],
    ] as [number, number][];
  }, []);
  return (
    <group>
      {segs.map(([a, l], i) => (
        <mesh key={i} position={[MOUND_C, 1.6, 0]} material={quartz} receiveShadow>
          <cylinderGeometry args={[MOUND_R + 0.3, MOUND_R + 0.3, 3.2, 96, 1, true, a, l]} />
        </mesh>
      ))}
      {/* door uprights and lintel */}
      <mesh position={[-1.4, 0.85, 0.72]} material={stone} castShadow><boxGeometry args={[0.6, 1.9, 0.45]} /></mesh>
      <mesh position={[-1.4, 0.85, -0.72]} material={stone} castShadow><boxGeometry args={[0.6, 1.9, 0.45]} /></mesh>
      <mesh position={[-1.2, 1.95, 0]} material={stone} castShadow><boxGeometry args={[1.0, 0.32, 2.0]} /></mesh>
      {/* roof-box: side blocks and the decorated top slab, leaving a 0.9 x 0.3 m opening */}
      <mesh position={[SLOT[0], SLOT[1], 0.75]} material={stone} castShadow><boxGeometry args={[1.0, 0.3, 0.6]} /></mesh>
      <mesh position={[SLOT[0], SLOT[1], -0.75]} material={stone} castShadow><boxGeometry args={[1.0, 0.3, 0.6]} /></mesh>
      <mesh position={[SLOT[0] - 0.1, SLOT[1] + 0.32, 0]} material={stone} castShadow><boxGeometry args={[1.3, 0.36, 2.2]} /></mesh>
      {/* the opening itself: dark, or lit when the beam comes through */}
      <mesh position={[SLOT[0] - 0.49, SLOT[1], 0]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[0.9, 0.3]} />
        <meshBasicMaterial color={new THREE.Color().setRGB(0.03 + 1.0 * slotGlow, 0.03 + 0.85 * slotGlow, 0.03 + 0.45 * slotGlow)} />
      </mesh>
      {/* the doorway: dark */}
      <mesh position={[-1.71, 0.85, 0]} rotation={[0, -Math.PI / 2, 0]}>
        <planeGeometry args={[1.0, 1.8]} />
        <meshBasicMaterial color="#050505" />
      </mesh>
      {/* entrance stone K1 */}
      <mesh position={[-3.4, 0.55, 0]} rotation={[0, Math.PI / 2, -0.04]} material={k1} castShadow receiveShadow>
        <boxGeometry args={[3.2, 1.15, 0.55]} />
      </mesh>
    </group>
  );
};

// The mound (half-ellipsoid of grass) and, when cut, its section face with the passage and
// chamber profile left open.
const sectionShape = () => {
  const s = new THREE.Shape();
  const N = 80;
  for (let i = 0; i <= N; i++) {
    const a = Math.PI - (i / N) * Math.PI;
    const x = MOUND_C + Math.cos(a) * MOUND_R;
    const y = Math.sin(a) * MOUND_H;
    if (i === 0) s.moveTo(x, y);
    else s.lineTo(x, y);
  }
  s.lineTo(MOUND_C - MOUND_R, -3);
  s.lineTo(MOUND_C + MOUND_R, -3);
  const hole = new THREE.Path();
  hole.moveTo(-1.5, 0.05);
  hole.lineTo(CH0, CH_FLOOR);
  hole.lineTo(26.8, CH_FLOOR);
  hole.lineTo(26.8, CH_FLOOR + 2.4);
  hole.lineTo(25.4, CH_FLOOR + 4.6);
  hole.lineTo(23.6, CH_FLOOR + 6.3);
  hole.lineTo(22.0, CH_FLOOR + 6.3);
  hole.lineTo(20.2, CH_FLOOR + 4.6);
  hole.lineTo(CH0, CH_FLOOR + 2.3);
  hole.lineTo(-1.5, 2.6);
  hole.lineTo(-1.5, 0.05);
  s.holes.push(hole);
  return new THREE.ShapeGeometry(s, 4);
};

const Mound: React.FC<{ cut: boolean; clip: THREE.Plane[] }> = ({ cut, clip }) => {
  const grass = useMemo(() => new THREE.MeshStandardMaterial({ map: grassTex(), roughness: 1, clippingPlanes: clip }), [clip]);
  const inner = useMemo(() => new THREE.MeshStandardMaterial({ color: "#3a2c20", roughness: 1, side: THREE.BackSide, clippingPlanes: clip }), [clip]);
  const earth = useMemo(() => new THREE.MeshStandardMaterial({ map: earthTex(), roughness: 1, side: THREE.DoubleSide }), []);
  const sect = useMemo(sectionShape, []);
  return (
    <group>
      <mesh position={[MOUND_C, 0, 0]} scale={[MOUND_R, MOUND_H, MOUND_R]} material={grass} receiveShadow>
        <sphereGeometry args={[1, 96, 48, 0, Math.PI * 2, 0, Math.PI / 2]} />
      </mesh>
      {cut ? (
        <>
          <mesh position={[MOUND_C, 0, 0]} scale={[MOUND_R - 0.05, MOUND_H - 0.05, MOUND_R - 0.05]} material={inner}>
            <sphereGeometry args={[1, 64, 32, 0, Math.PI * 2, 0, Math.PI / 2]} />
          </mesh>
          <mesh geometry={sect} position={[0, 0, CUT + 0.002]} material={earth} />
        </>
      ) : null}
    </group>
  );
};

// ------------------------------------------------------------------ sky, ground, sun

const skyTexture = (sunAlt: number) => {
  // sunAlt in degrees; -6 deep dawn, 0 sunrise, 4 risen
  const k = sat((sunAlt + 8) / 12);
  return canvasTex(8, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512);
    const top = new THREE.Color("#0b1530").lerp(new THREE.Color("#3d5f8f"), k);
    const mid = new THREE.Color("#22304f").lerp(new THREE.Color("#a7a6b8"), k);
    const low = new THREE.Color("#4a3a52").lerp(new THREE.Color("#ffb46b"), k);
    gr.addColorStop(0, `#${top.getHexString()}`);
    gr.addColorStop(0.42, `#${mid.getHexString()}`);
    gr.addColorStop(0.5, `#${low.getHexString()}`);
    gr.addColorStop(0.52, "#1b1a18");
    gr.addColorStop(1, "#1b1a18");
    g.fillStyle = gr;
    g.fillRect(0, 0, 8, 512);
  });
};

// Sun direction: rises in front of the entrance (-x), a little to the side as it climbs (the real
// sun moves sideways along the horizon as it rises).
export const sunPos = (alt: number, dist = 900): V3 => {
  const a = (alt * Math.PI) / 180;
  const side = alt * 0.012;
  return [-Math.cos(a) * dist, Math.sin(a) * dist + 6, side * dist];
};

const Hills: React.FC = () => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: "#2a3322", roughness: 1 }), []);
  const hills = useMemo(
    () => Array.from({ length: 9 }, (_, i) => ({ x: -700 - 200 * random(`h-x-${i}`), z: (i - 4) * 260 + 80 * random(`h-z-${i}`), r: 160 + 160 * random(`h-r-${i}`), h: 0.08 + 0.06 * random(`h-h-${i}`) })),
    [],
  );
  return (
    <>
      {hills.map((h, i) => (
        <mesh key={i} position={[h.x, -2, h.z]} scale={[h.r, h.r * h.h, h.r]} material={mat}>
          <sphereGeometry args={[1, 32, 16, 0, Math.PI * 2, 0, Math.PI / 2]} />
        </mesh>
      ))}
    </>
  );
};

// ------------------------------------------------------------------ light in the tomb

// A beam from the roof-box down the passage to the chamber floor. `len` 0..1 grows it from the slot,
// `width` 0..1 is the band (a pencil at 0, about a hand's breadth at 1), `end` is the x it reaches.
const Beam: React.FC<{ len: number; width: number; end: number; color?: string; o?: number }> = ({ len, width, end, color = "#ffd27a", o = 1 }) => {
  if (len <= 0 || o <= 0) return null;
  const a = new THREE.Vector3(SLOT[0], SLOT[1], 0);
  const b = new THREE.Vector3(end, CH_FLOOR + 0.02, 0);
  const p = a.clone().lerp(b, len);
  const mid = a.clone().add(p).multiplyScalar(0.5);
  const d = p.clone().sub(a);
  const L = d.length();
  const ang = Math.atan2(d.y, d.x);
  const w = 0.04 + 0.22 * width;
  const tex = glowTex();
  return (
    <group>
      <mesh position={mid.toArray()} rotation={[0, 0, ang]}>
        <boxGeometry args={[L, 0.05 + 0.18 * width, w]} />
        <meshBasicMaterial color={color} transparent opacity={0.28 * o} blending={THREE.AdditiveBlending} depthWrite={false} />
      </mesh>
      <mesh position={mid.toArray()} rotation={[0, 0, ang]}>
        <boxGeometry args={[L, 0.015 + 0.06 * width, w * 0.5]} />
        <meshBasicMaterial color="#fff3cf" transparent opacity={0.55 * o} blending={THREE.AdditiveBlending} depthWrite={false} />
      </mesh>
      {len > 0.97 ? (
        <>
          {/* the patch of sunlight on the chamber floor */}
          <mesh position={[end - 1.4, CH_FLOOR + 0.015, 0]} rotation={[-Math.PI / 2, 0, 0]}>
            <planeGeometry args={[2.8, w * 1.6]} />
            <meshBasicMaterial color="#ffe2a0" transparent opacity={0.9 * o} blending={THREE.AdditiveBlending} depthWrite={false} />
          </mesh>
          <sprite position={[end - 0.4, CH_FLOOR + 0.2, 0]} scale={[2.4 * (0.4 + width), 1.2 * (0.4 + width), 1]}>
            <spriteMaterial map={tex} color={color} transparent opacity={0.6 * o} blending={THREE.AdditiveBlending} depthWrite={false} />
          </sprite>
        </>
      ) : null}
    </group>
  );
};

// ------------------------------------------------------------------ the scene

export type TombProps = {
  W: number;
  H: number;
  pos: V3;
  look: V3;
  fov: number;
  sunAlt: number; // degrees
  cut?: boolean;
  beam?: number; // 0..1 growth of today's beam
  beamWidth?: number; // 0..1
  beamFade?: number; // 0..1 opacity
  ancient?: number; // 0..1 opacity of the 3200 BC beam (reaches further)
  ancientOnly?: boolean;
  chamberGlow?: number; // 0..1 warm light filling the chamber
  slotGlow?: number;
  torch?: number; // 0..1 a lamp in the chamber (the 1967 visit), for the dark interior shots
  c10Glow?: number;
  exposure?: number;
};

export const TombScene: React.FC<TombProps> = ({
  W,
  H,
  pos,
  look,
  fov,
  sunAlt,
  cut = false,
  beam = 0,
  beamWidth = 0,
  beamFade = 1,
  ancient = 0,
  ancientOnly = false,
  chamberGlow = 0,
  slotGlow = 0,
  torch = 0,
  c10Glow = 0,
  exposure = 1,
}) => {
  const clip = useMemo(() => (cut ? [new THREE.Plane(new THREE.Vector3(0, 0, 1), -CUT)] : []), [cut]);
  const passage = useMemo(passageStones, []);
  const chamber = useMemo(chamberStones, []);
  const sky = useMemo(() => skyTexture(sunAlt), [sunAlt]);
  const sp = sunPos(sunAlt);
  const day = sat((sunAlt + 6) / 10);
  const c10 = useMemo(() => new THREE.MeshStandardMaterial({ map: c10Tex(), roughness: 0.9, emissive: new THREE.Color("#ffcf70"), emissiveIntensity: 0 }), []);
  c10.emissiveIntensity = 0.35 * c10Glow;
  const floor = useMemo(() => new THREE.MeshStandardMaterial({ map: stoneTex(), color: "#8a8378", roughness: 1, clippingPlanes: clip }), [clip]);
  const basin = useMemo(() => new THREE.MeshStandardMaterial({ map: stoneTex(), color: "#a39c90", roughness: 0.9 }), []);
  const glowEnd = ancientOnly ? BEAM_END_3200BC : BEAM_END_TODAY;
  return (
    <ThreeCanvas
      width={W}
      height={H}
      dpr={1}
      shadows
            style={{ position: "absolute", inset: 0, background: "#000" }}
    >
      <Rig pos={pos} look={look} fov={fov} exposure={exposure} />
      <mesh scale={[1500, 1500, 1500]}>
        <sphereGeometry args={[1, 32, 32]} />
        <meshBasicMaterial map={sky} side={THREE.BackSide} depthWrite={false} />
      </mesh>
      {/* the sun: a disc and a glow, only once it is near or over the horizon */}
      {sunAlt > -1.2 ? (
        <>
          <sprite position={sp} scale={[260, 260, 1]}>
            <spriteMaterial map={glowTex()} color="#ffb35a" transparent opacity={0.85} blending={THREE.AdditiveBlending} depthWrite={false} />
          </sprite>
          <mesh position={sp}>
            <sphereGeometry args={[8, 32, 16]} />
            <meshBasicMaterial color="#fff1c8" />
          </mesh>
        </>
      ) : null}
      <hemisphereLight args={[new THREE.Color("#8aa2c8").lerp(new THREE.Color("#ffd9b0"), day), new THREE.Color("#4a4636"), 0.9 + 0.9 * day]} />
      <ambientLight intensity={cut ? 0.6 : 0.35} />
      <directionalLight position={[-60, 25, -40]} intensity={0.55 + 0.4 * day} color="#b9c8ea" />
      <directionalLight position={sp} intensity={2.6 * sat((sunAlt + 0.5) / 3)} color="#ffc78a" castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-camera-left={-40} shadow-camera-right={40} shadow-camera-top={40} shadow-camera-bottom={-40} />
      {cut ? <directionalLight position={[10, 30, -60]} intensity={0.9} color="#c8d6ff" /> : null}
      {/* ground */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]} receiveShadow>
        <planeGeometry args={[3000, 3000]} />
        <meshStandardMaterial map={grassTex()} color="#a4b48c" roughness={1} />
      </mesh>
      <Hills />
      <Mound cut={cut} clip={clip} />
      <Front clip={clip} slotGlow={slotGlow} />
      <Stones boxes={passage} clip={clip} />
      <Stones boxes={chamber} clip={clip} />
      {/* passage and chamber floor */}
      <mesh position={[PASSAGE / 2 - 1, SLOPE * (PASSAGE / 2 - 1) - 0.01, 0]} rotation={[-Math.PI / 2 + 0, Math.atan(SLOPE), 0]} material={floor} receiveShadow>
        <planeGeometry args={[PASSAGE + 2, 1.4]} />
      </mesh>
      <mesh position={[22.9, CH_FLOOR - 0.01, 0]} rotation={[-Math.PI / 2, 0, 0]} material={floor} receiveShadow>
        <planeGeometry args={[8, 6.4]} />
      </mesh>
      {/* basin stone in the end recess */}
      <mesh position={[BASIN_X + 0.4, CH_FLOOR + 0.18, 0]} material={basin} castShadow receiveShadow>
        <cylinderGeometry args={[0.55, 0.62, 0.36, 24]} />
      </mesh>
      {/* C10, the three-spiral stone, on the right-hand side of the end recess, its carved face
          turned into the recess (away from the passage axis), so no direct beam can reach it */}
      <mesh position={C10} rotation={[0, Math.PI, 0]} material={c10} castShadow receiveShadow>
        <planeGeometry args={[1.3, 1.3]} />
      </mesh>
      {/* light */}
      {!ancientOnly ? <Beam len={beam} width={beamWidth} end={BEAM_END_TODAY} o={beamFade} /> : null}
      <Beam len={ancient > 0 ? 1 : 0} width={0.25} end={BEAM_END_3200BC} color="#ff9b6a" o={ancient} />
      {chamberGlow > 0 ? <pointLight position={[glowEnd - 1.2, CH_FLOOR + 0.3, 0]} intensity={28 * chamberGlow} distance={9} decay={1.6} color="#ffcf86" /> : null}
      {torch > 0 ? <pointLight position={[21.0, CH_FLOOR + 1.0, -0.6]} intensity={9 * torch} distance={8} decay={1.4} color="#ffb067" /> : null}
      {c10Glow > 0 ? <pointLight position={[C10[0] - 0.2, C10[1], C10[2] - 0.9]} intensity={5 * c10Glow} distance={3} decay={1.4} color="#ffd9a0" /> : null}
    </ThreeCanvas>
  );
};
