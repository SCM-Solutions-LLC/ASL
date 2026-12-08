import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { continueRender, delayRender, random } from "remotion";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// A generic Maya city under rainforest, as a 3D diorama drawn for the short (an illustration: the
// layout is NOT Valeriana's, and sizes are not to scale; the disclosure lives in SOURCES and the
// description, never on screen). It carries the features the paper names for Valeriana's core
// (PAPER: plazas, temple pyramids, a ballcourt, a reservoir made by damming a seasonal stream, dense
// houses), a lidar aircraft with its pulses, and a sweep that strips the trees away to show the
// ground in a relief-map look. Everything is a function of props, so renders are deterministic.
//
// Axes: +x east, +z south, +y up. The site core is near the origin.

export type V3 = [number, number, number];

const sat = (p: number) => Math.max(0, Math.min(1, p));
const smooth = (p: number) => {
  const s = sat(p);
  return s * s * (3 - 2 * s);
};

// ---------------------------------------------------------------- terrain

export const RES = { x: -100, z: -6, r: 21 }; // the reservoir
const streamZ = (x: number) => RES.z - (x - RES.x) * 0.55 + 10 * Math.sin(x * 0.03);
const baseY = (x: number, z: number) => {
  const r = Math.hypot(x, z);
  const far = smooth((r - 120) / 160);
  return (
    1.2 * Math.sin(x * 0.03 + 0.4) * Math.cos(z * 0.027) +
    (0.4 + 0.6 * far) * (7 * Math.sin(x * 0.011 + 1.1) * Math.cos(z * 0.0093 - 0.3) + 3.5 * Math.sin(x * 0.026 + z * 0.021)) +
    far * 14 * Math.sin(x * 0.006 - 0.8) * Math.sin(z * 0.007 + 0.5)
  );
};
export const groundY = (x: number, z: number) => {
  const dr = Math.hypot(x - RES.x, z - RES.z);
  const ds = x < RES.x ? Math.abs(z - streamZ(x)) : 99;
  return baseY(x, z) - 5 * Math.exp(-(dr * dr) / (2 * 11 * 11)) - 2.6 * Math.exp(-(ds * ds) / (2 * 3 * 3));
};
export const WATER_Y = groundY(RES.x, RES.z) + 3.2;

// ---------------------------------------------------------------- buildings

type Box = { x: number; z: number; w: number; d: number; h: number; y0: number; kind: "pyr" | "plat" | "court" | "dam" | "temple" };
const BOXES: Box[] = [];
const pyramid = (x: number, z: number, base: number, tiers: number, th: number, top: number) => {
  const gy = groundY(x, z);
  for (let i = 0; i < tiers; i++) {
    const s = base - ((base - top) * i) / (tiers - 1);
    BOXES.push({ x, z, w: s, d: s, h: th, y0: gy + i * th, kind: "pyr" });
  }
  BOXES.push({ x, z: z - top * 0.12, w: top * 0.72, d: top * 0.55, h: th * 1.5, y0: gy + tiers * th, kind: "temple" });
  return gy + tiers * th;
};
// The plaza first, so the pyramids stand on it.
BOXES.push({ x: 8, z: 2, w: 96, d: 64, h: 1.6, y0: groundY(8, 2) - 0.4, kind: "plat" });
export const PYR = { x: 0, z: -48, top: pyramid(0, -48, 46, 6, 4.2, 15) + 6.3 };
export const PYR2 = { x: 62, z: -6, top: pyramid(62, -6, 28, 4, 3.6, 12) + 5.4 };
pyramid(-46, -40, 20, 3, 3.4, 10);
export const COURT = { x: -40, z: 46 };
for (const dz of [-8, 8]) BOXES.push({ x: COURT.x, z: COURT.z + dz, w: 36, d: 7, h: 5, y0: groundY(COURT.x, COURT.z + dz) - 0.5, kind: "court" });
export const DAM = { x: RES.x + RES.r + 2, z: RES.z };
BOXES.push({ x: DAM.x, z: DAM.z, w: 6, d: 44, h: 5.5, y0: groundY(DAM.x, DAM.z) - 1.5, kind: "dam" });

type House = { x: number; z: number; w: number; d: number; h: number; yaw: number; y0: number };
const inBox = (b: Box, x: number, z: number, pad = 0) => Math.abs(x - b.x) < b.w / 2 + pad && Math.abs(z - b.z) < b.d / 2 + pad;
export const HOUSES: House[] = (() => {
  const out: House[] = [];
  for (let i = 0; out.length < 520 && i < 6000; i++) {
    const r = 58 + 230 * Math.pow(random(`mv-hr-${i}`), 1.5);
    const a = random(`mv-ha-${i}`) * Math.PI * 2;
    const x = r * Math.cos(a) + 8;
    const z = r * Math.sin(a) * 0.85;
    if (BOXES.some((b) => inBox(b, x, z, 6))) continue;
    if (Math.hypot(x - RES.x, z - RES.z) < RES.r + 6) continue;
    if (out.some((h) => Math.hypot(h.x - x, h.z - z) < 7)) continue;
    out.push({
      x,
      z,
      w: 3.5 + 3 * random(`mv-hw-${i}`),
      d: 3 + 2.5 * random(`mv-hd-${i}`),
      h: 1.4 + 1.4 * random(`mv-hh-${i}`),
      yaw: random(`mv-hy-${i}`) * Math.PI,
      y0: groundY(x, z) - 0.3,
    });
  }
  return out;
})();

export const surfaceY = (x: number, z: number) => {
  let y = groundY(x, z);
  for (const b of BOXES) if (inBox(b, x, z)) y = Math.max(y, b.y0 + b.h);
  return y;
};

// ---------------------------------------------------------------- trees

// A footpath through the forest past the main pyramid, for the ground-level shot.
export const TRAIL: [V3, V3] = [
  [70, 0, 70],
  [30, 0, -20],
];
export const trailDist = (x: number, z: number) => {
  const [a, b] = TRAIL;
  const dx = b[0] - a[0];
  const dz = b[2] - a[2];
  const t = sat(((x - a[0]) * dx + (z - a[2]) * dz) / (dx * dx + dz * dz));
  return Math.hypot(x - a[0] - t * dx, z - a[2] - t * dz);
};

const R_FOREST = 340;
type Tree = { x: number; z: number; y: number; s: number; yaw: number; bloom: boolean; tilt: number };
const TREES: Tree[] = (() => {
  const out: Tree[] = [];
  for (let i = 0; out.length < 5200 && i < 12000; i++) {
    const x = (random(`mv-tx-${i}`) - 0.5) * 2 * R_FOREST;
    const z = (random(`mv-tz-${i}`) - 0.5) * 2 * R_FOREST;
    if (Math.hypot(x, z) > R_FOREST) continue;
    if (Math.hypot(x - RES.x, z - RES.z) < RES.r - 3) continue;
    if (trailDist(x, z) < 8) continue;
    out.push({
      x,
      z,
      y: surfaceY(x, z),
      s: 0.8 + 0.65 * random(`mv-ts-${i}`),
      yaw: random(`mv-ty-${i}`) * Math.PI * 2,
      bloom: random(`mv-tb-${i}`) < 0.05,
      tilt: (random(`mv-tt-${i}`) - 0.5) * 0.12,
    });
  }
  return out;
})();
// Understory: low leafy shrubs between the trunks, so the forest floor reads as jungle, not a park.
const SHRUBS = (() => {
  const out: { x: number; z: number; y: number; s: number; c: number }[] = [];
  for (let i = 0; out.length < 11000 && i < 24000; i++) {
    // Most of them along the footpath, where the camera can see the forest floor.
    const near = i % 2 === 0;
    const u = random(`mv-ut-${i}`);
    const x = near ? TRAIL[0][0] + (TRAIL[1][0] - TRAIL[0][0]) * u + (random(`mv-ux-${i}`) - 0.5) * 90 : (random(`mv-ux-${i}`) - 0.5) * 600;
    const z = near ? TRAIL[0][2] + (TRAIL[1][2] - TRAIL[0][2]) * u + (random(`mv-uz-${i}`) - 0.5) * 90 : (random(`mv-uz-${i}`) - 0.5) * 600;
    if (trailDist(x, z) < 4.5) continue;
    if (Math.hypot(x - RES.x, z - RES.z) < RES.r - 2) continue;
    out.push({ x, z, y: surfaceY(x, z), s: 0.6 + 1.1 * random(`mv-us-${i}`), c: random(`mv-uc-${i}`) });
  }
  return out;
})();
const Shrubs: React.FC<{ bare: Bare }> = ({ bare }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 0).scale(1.3, 0.8, 1.3).translate(0, 0.5, 0), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const c = new THREE.Color();
    SHRUBS.forEach((u, i) => {
      const s = u.s * (1 - bareAt(bare, u.x, u.z));
      m.makeScale(s, s, s).setPosition(u.x, u.y - 0.3, u.z);
      ref.current?.setMatrixAt(i, m);
      ref.current?.setColorAt(i, c.setHSL(0.26 + 0.08 * u.c, 0.5, 0.16 + 0.1 * u.c));
    });
    if (ref.current) {
      ref.current.instanceMatrix.needsUpdate = true;
      if (ref.current.instanceColor) ref.current.instanceColor.needsUpdate = true;
    }
  }, [bare]);
  return (
    <instancedMesh ref={ref} args={[geo, undefined, SHRUBS.length]} frustumCulled={false} receiveShadow>
      <meshStandardMaterial color="#ffffff" roughness={0.9} flatShading />
    </instancedMesh>
  );
};

export const CANOPY_Y = (x: number, z: number) => surfaceY(x, z) + 15;

/** How bare the forest is at a point: 0 = trees, 1 = stripped to the lidar ground. */
export type Bare = { sweep?: number; band?: { x: number; w: number; k: number } };
const bareAt = (b: Bare, x: number, z: number) => {
  let k = 0;
  if (b.sweep !== undefined) k = Math.max(k, smooth((b.sweep - x - z * 0.25) / 26));
  if (b.band && b.band.k > 0) k = Math.max(k, b.band.k * smooth((b.band.w - Math.abs(x - b.band.x)) / 10));
  return k;
};

const Forest: React.FC<{ bare: Bare }> = ({ bare }) => {
  const trunks = useRef<THREE.InstancedMesh>(null);
  const crowns = useRef<THREE.InstancedMesh>(null);
  const trunkGeo = useMemo(() => new THREE.CylinderGeometry(0.32, 0.55, 10, 5).translate(0, 5, 0), []);
  const crownGeo = useMemo(() => {
    // A broadleaf crown: a few lumpy blobs, jittered so no two read as perfect spheres.
    const parts = [
      [0, 11.5, 0, 4.4],
      [2.6, 10.6, 1.2, 3.2],
      [-2.4, 10.8, -0.9, 3.4],
      [0.6, 13.2, -1.8, 3.0],
      [-0.9, 12.6, 2.2, 2.8],
    ].map(([x, y, z, r], j) => {
      const g = new THREE.IcosahedronGeometry(r, 0).toNonIndexed();
      const p = g.attributes.position;
      for (let i = 0; i < p.count; i++) {
        const n = 1 + 0.18 * Math.sin(p.getX(i) * 3.1 + j) * Math.cos(p.getZ(i) * 2.7 - j);
        p.setXYZ(i, p.getX(i) * n, p.getY(i) * n * 0.72, p.getZ(i) * n);
      }
      return g.translate(x, y, z);
    });
    const g = mergeGeometries(parts);
    g.computeVertexNormals();
    return g;
  }, []);
  const tint = useMemo(() => {
    const c = new THREE.Color();
    return TREES.map((t, i) =>
      t.bloom
        ? c.setHSL(0.9 + 0.04 * random(`mv-bc-${i}`), 0.55, 0.62).clone()
        : c.setHSL(0.24 + 0.1 * random(`mv-c-${i}`), 0.45 + 0.2 * random(`mv-c1-${i}`), 0.17 + 0.12 * random(`mv-c2-${i}`)).clone(),
    );
  }, []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const e = new THREE.Euler();
    const pos = new THREE.Vector3();
    const sc = new THREE.Vector3();
    const trunkCol = new THREE.Color("#7a6a55");
    TREES.forEach((t, i) => {
      const k = bareAt(bare, t.x, t.z);
      const s = t.s * (1 - k);
      e.set(t.tilt, t.yaw, -t.tilt);
      q.setFromEuler(e);
      pos.set(t.x, t.y - 0.5 - 14 * k * k, t.z);
      sc.set(s, s, s);
      m.compose(pos, q, sc);
      trunks.current?.setMatrixAt(i, m);
      crowns.current?.setMatrixAt(i, m);
      crowns.current?.setColorAt(i, tint[i]);
      trunks.current?.setColorAt(i, trunkCol);
    });
    for (const r of [trunks, crowns]) {
      if (!r.current) continue;
      r.current.instanceMatrix.needsUpdate = true;
      if (r.current.instanceColor) r.current.instanceColor.needsUpdate = true;
    }
  }, [bare, tint]);
  return (
    <>
      <instancedMesh ref={trunks} args={[trunkGeo, undefined, TREES.length]} frustumCulled={false} castShadow>
        <meshStandardMaterial color="#ffffff" roughness={0.95} flatShading />
      </instancedMesh>
      <instancedMesh ref={crowns} args={[crownGeo, undefined, TREES.length]} frustumCulled={false} castShadow receiveShadow>
        <meshStandardMaterial color="#ffffff" roughness={0.85} flatShading />
      </instancedMesh>
    </>
  );
};

// ---------------------------------------------------------------- ground and buildings

const FLOOR = new THREE.Color("#3c4a2a");
const PATH = new THREE.Color("#7a6243");
const MOSS = new THREE.Color("#55613f");
const LIDAR_LO = new THREE.Color("#c98a5e"); // terracotta in the hollows
const LIDAR_HI = new THREE.Color("#f2e6cc"); // cream on the rises
const lidarCol = (y: number, out: THREE.Color) => out.copy(LIDAR_LO).lerp(LIDAR_HI, sat((y + 6) / 16));

const Ground: React.FC<{ bare: Bare }> = ({ bare }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(900, 900, 260, 260).rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) p.setY(i, groundY(p.getX(i), p.getZ(i)));
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(p.count * 3), 3));
    g.computeVertexNormals();
    return g;
  }, []);
  useLayoutEffect(() => {
    const p = geo.attributes.position;
    const col = geo.attributes.color as THREE.BufferAttribute;
    const a = new THREE.Color();
    const b = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const z = p.getZ(i);
      const y = p.getY(i);
      const n = 0.5 + 0.5 * Math.sin(x * 0.21 + 1.3) * Math.cos(z * 0.17);
      a.copy(FLOOR).multiplyScalar(0.85 + 0.3 * n);
      a.lerp(PATH, 0.8 * smooth((2.6 - trailDist(x, z)) / 1.2));
      lidarCol(y, b);
      a.lerp(b, bareAt(bare, x, z));
      col.setXYZ(i, a.r, a.g, a.b);
    }
    col.needsUpdate = true;
  }, [geo, bare]);
  return (
    <mesh geometry={geo} receiveShadow>
      <meshStandardMaterial vertexColors roughness={1} flatShading />
    </mesh>
  );
};

const STONE = new THREE.Color("#d98c5f");
const PLAZA = new THREE.Color("#dcb48a");
const Buildings: React.FC<{ bare: Bare; glow: number }> = ({ bare, glow }) => {
  const houses = useRef<THREE.InstancedMesh>(null);
  // A low platform mound: a square frustum, wider at the base.
  const hGeo = useMemo(() => new THREE.CylinderGeometry(0.5, 0.75, 1, 4, 1).rotateY(Math.PI / 4).translate(0, 0.5, 0), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const c = new THREE.Color();
    const hot = new THREE.Color("#f9d23c");
    HOUSES.forEach((h, i) => {
      q.setFromAxisAngle(new THREE.Vector3(0, 1, 0), h.yaw);
      m.compose(new THREE.Vector3(h.x, h.y0, h.z), q, new THREE.Vector3(h.w, h.h, h.d));
      houses.current?.setMatrixAt(i, m);
      const k = bareAt(bare, h.x, h.z);
      c.copy(MOSS).lerp(STONE, k).lerp(hot, k * glow * 0.85);
      houses.current?.setColorAt(i, c);
    });
    if (houses.current) {
      houses.current.instanceMatrix.needsUpdate = true;
      if (houses.current.instanceColor) houses.current.instanceColor.needsUpdate = true;
    }
  }, [bare, glow]);
  return (
    <>
      {BOXES.map((b, i) => {
        const k = bareAt(bare, b.x, b.z);
        const c = MOSS.clone().lerp(b.kind === "plat" ? PLAZA : STONE, k);
        return (
          <mesh key={i} position={[b.x, b.y0 + b.h / 2, b.z]} castShadow receiveShadow>
            <boxGeometry args={[b.w, b.h, b.d]} />
            <meshStandardMaterial color={c} roughness={0.95} flatShading />
          </mesh>
        );
      })}
      <instancedMesh ref={houses} args={[hGeo, undefined, HOUSES.length]} frustumCulled={false} castShadow receiveShadow>
        <meshStandardMaterial color="#ffffff" roughness={0.95} flatShading />
      </instancedMesh>
    </>
  );
};

const Water: React.FC<{ bare: Bare }> = ({ bare }) => {
  const k = bareAt(bare, RES.x, RES.z);
  return (
    <mesh position={[RES.x, WATER_Y, RES.z]} rotation={[-Math.PI / 2, 0, 0]}>
      <circleGeometry args={[RES.r - 2, 48]} />
      <meshStandardMaterial color={new THREE.Color("#2d5a5a").lerp(new THREE.Color("#7fb3c8"), k)} roughness={0.25} metalness={0.1} />
    </mesh>
  );
};

/** The main pyramid seen "through" the trees: a glowing yellow x-ray of its tiers. */
const Ghost: React.FC<{ k: number }> = ({ k }) => {
  if (k <= 0) return null;
  const tiers = BOXES.filter((b) => (b.kind === "pyr" || b.kind === "temple") && Math.hypot(b.x - PYR.x, b.z - PYR.z) < 10);
  return (
    <>
      {tiers.map((b, i) => (
        <mesh key={i} position={[b.x, b.y0 + b.h / 2, b.z]} renderOrder={10}>
          <boxGeometry args={[b.w, b.h, b.d]} />
          <meshBasicMaterial color="#f9d23c" transparent opacity={0.62 * k} depthTest={false} depthWrite={false} fog={false} />
        </mesh>
      ))}
      {tiers.map((b, i) => (
        <lineSegments key={`e${i}`} position={[b.x, b.y0 + b.h / 2, b.z]} renderOrder={11}>
          <edgesGeometry args={[new THREE.BoxGeometry(b.w, b.h, b.d)]} />
          <lineBasicMaterial color="#fff6c8" transparent opacity={0.9 * k} depthTest={false} fog={false} />
        </lineSegments>
      ))}
    </>
  );
};

// Morning mist lying in the canopy: soft, flattened puffs that drift slowly.
const MIST = Array.from({ length: 60 }, (_, i) => {
  const x = (random(`mv-mx-${i}`) - 0.5) * 520;
  const z = -random(`mv-mz-${i}`) * 300 + 10;
  return { x, z, y: CANOPY_Y(x, z) + 2 + 6 * random(`mv-my-${i}`), s: 18 + 22 * random(`mv-ms-${i}`), r: random(`mv-mr-${i}`) };
});
const Mist: React.FC<{ k: number; drift: number }> = ({ k, drift }) => (
  <>
    {MIST.map((m, i) => (
      <group key={i} position={[m.x + drift * (4 + 6 * m.r), m.y, m.z]} scale={[m.s * 1.6, m.s * 0.28, m.s]}>
        {[
          [0, 0, 0, 1],
          [0.8, 0.1, 0.3, 0.7],
          [-0.7, 0.05, -0.2, 0.75],
        ].map(([x, y, z, sc], j) => (
          <mesh key={j} position={[x, y, z]} scale={sc}>
            <icosahedronGeometry args={[1, 2]} />
            <meshStandardMaterial color="#ffffff" emissive="#e8eef0" emissiveIntensity={0.6} transparent opacity={0.22 * k} depthWrite={false} roughness={1} />
          </mesh>
        ))}
      </group>
    ))}
  </>
);

// ---------------------------------------------------------------- the survey aircraft and its pulses

export const PLANE_Y = 125;
const Plane: React.FC<{ x: number; z: number }> = ({ x, z }) => (
  <group position={[x, PLANE_Y, z]} scale={1.6}>
    <mesh rotation={[0, 0, Math.PI / 2]} castShadow>
      <cylinderGeometry args={[1.4, 1.1, 17, 10]} />
      <meshStandardMaterial color="#eef2f7" roughness={0.5} />
    </mesh>
    <mesh position={[9, 0, 0]} rotation={[0, 0, -Math.PI / 2]}>
      <coneGeometry args={[1.4, 3, 10]} />
      <meshStandardMaterial color="#eef2f7" roughness={0.5} />
    </mesh>
    <mesh position={[1, 0.3, 0]} castShadow>
      <boxGeometry args={[3.4, 0.35, 22]} />
      <meshStandardMaterial color="#d7dde6" roughness={0.6} />
    </mesh>
    <mesh position={[-7.5, 1.8, 0]}>
      <boxGeometry args={[2.2, 3.4, 0.35]} />
      <meshStandardMaterial color="#d7dde6" roughness={0.6} />
    </mesh>
    <mesh position={[-7.5, 0.5, 0]}>
      <boxGeometry args={[2, 0.3, 7]} />
      <meshStandardMaterial color="#d7dde6" roughness={0.6} />
    </mesh>
    <mesh position={[0, -1.4, 0]}>
      <sphereGeometry args={[0.7, 10, 8]} />
      <meshBasicMaterial color="#ef4b2f" fog={false} />
    </mesh>
  </group>
);

const UP = new THREE.Vector3(0, 1, 0);
const Beam: React.FC<{ a: V3; b: V3; color: string; o: number }> = ({ a, b, color, o }) => {
  const d = new THREE.Vector3(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  const len = d.length();
  const q = new THREE.Quaternion().setFromUnitVectors(UP, d.clone().normalize());
  return (
    <mesh position={[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2, (a[2] + b[2]) / 2]} quaternion={q}>
      <cylinderGeometry args={[0.22, 0.22, len, 4]} />
      <meshBasicMaterial color={color} transparent opacity={o} fog={false} depthWrite={false} blending={THREE.AdditiveBlending} />
    </mesh>
  );
};

// The point cloud the pulses leave behind: most bounce off the canopy (red), some reach the ground (yellow).
const HITS = Array.from({ length: 4200 }, (_, i) => {
  const x = (random(`mv-px-${i}`) - 0.5) * 680;
  const z = (random(`mv-pz-${i}`) - 0.5) * 170;
  const ground = random(`mv-pg-${i}`) < 0.3;
  return { x, z, ground, y: ground ? surfaceY(x, z) + 0.4 : CANOPY_Y(x, z) - 2 + 3 * random(`mv-py-${i}`) };
});

const Survey: React.FC<{ planeX: number; frame: number; beams: number; cloud: number }> = ({ planeX, frame, beams, cloud }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.BoxGeometry(1.1, 1.1, 1.1), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const red = new THREE.Color("#ff5a48");
    const yel = new THREE.Color("#f9d23c");
    HITS.forEach((h, i) => {
      const on = cloud > 0 && h.x < planeX - 4 ? 1 : 0;
      m.makeScale(on, on, on).setPosition(h.x, h.y, h.z);
      ref.current?.setMatrixAt(i, m);
      ref.current?.setColorAt(i, h.ground ? yel : red);
    });
    if (ref.current) {
      ref.current.instanceMatrix.needsUpdate = true;
      if (ref.current.instanceColor) ref.current.instanceColor.needsUpdate = true;
    }
  }, [planeX, cloud]);
  const fan = Array.from({ length: 16 }, (_, i) => {
    const r1 = random(`mv-b1-${frame}-${i}`);
    const r2 = random(`mv-b2-${frame}-${i}`);
    const x = planeX + (r1 - 0.5) * 22;
    const z = (r2 - 0.5) * 160;
    const ground = i % 4 === 0;
    return { b: [x, ground ? surfaceY(x, z) + 0.5 : CANOPY_Y(x, z), z] as V3, ground };
  });
  return (
    <>
      <Plane x={planeX} z={0} />
      {beams > 0
        ? fan.map((p, i) => <Beam key={i} a={[planeX, PLANE_Y - 2.5, 0]} b={p.b} color={p.ground ? "#f9d23c" : "#ff5a48"} o={0.75 * beams} />)
        : null}
      <instancedMesh ref={ref} args={[geo, undefined, HITS.length]} frustumCulled={false}>
        <meshBasicMaterial color="#ffffff" transparent opacity={0.9 * cloud} fog={false} />
      </instancedMesh>
    </>
  );
};

// ---------------------------------------------------------------- camera, lights, scene

const Rig: React.FC<{ pos: V3; look: V3; fov: number }> = ({ pos, look, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 0.5;
    camera.far = 3000;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.5, 3000);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

const mix = (a: string, b: string, k: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString();

export const Jungle: React.FC<{
  W: number;
  H: number;
  pos: V3;
  look: V3;
  fov?: number;
  bare?: Bare;
  /** 0-1 x-ray of the main pyramid through the trees */
  ghost?: number;
  /** 0-1 houses glow yellow once bare */
  glow?: number;
  survey?: { planeX: number; frame: number; beams: number; cloud: number };
  /** 0 = morning, 1 = dusk */
  dusk?: number;
  /** 0-1 low mist (fog closer, greener) for ground-level shots */
  mist?: number;
  /** 0-1 morning mist puffs over the canopy; drift moves them (seconds) */
  haze?: number;
  drift?: number;
}> = ({ W, H, pos, look, fov = 45, bare = {}, ghost = 0, glow = 0, survey, dusk = 0, mist = 0, haze = 0, drift = 0 }) => {
  const sky = `linear-gradient(to bottom, ${mix("#3d7fc9", "#2a2f5c", dusk)} 0%, ${mix("#8fbde6", "#c4607a", dusk)} 40%, ${mix("#d8e8ee", "#f2a65e", dusk)} 70%, ${mix("#eef2ea", "#f7cf8a", dusk)} 100%)`;
  const fogCol = mix(mix("#d2e2e6", "#e8b58a", dusk), "#9fb8a0", mist);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} shadows style={{ position: "absolute", inset: 0, background: sky }}>
      <Rig pos={pos} look={look} fov={fov} />
      <fog attach="fog" args={[fogCol, 220 - 160 * mist, 820 - 560 * mist]} />
      <hemisphereLight args={[mix("#dcecff", "#ffd2b0", dusk), "#4a5a35", 1.1 - 0.35 * dusk + 0.9 * mist]} />
      <directionalLight
        position={dusk > 0.5 ? [-260, 70, 120] : [200, 190, -120]}
        intensity={2.3 - 0.6 * dusk}
        color={mix("#fff1d6", "#ff9a52", dusk)}
        castShadow
        shadow-mapSize-width={1024}
        shadow-mapSize-height={1024}
        shadow-camera-left={-260}
        shadow-camera-right={260}
        shadow-camera-top={260}
        shadow-camera-bottom={-260}
        shadow-camera-near={10}
        shadow-camera-far={900}
        shadow-bias={-0.0006}
      />
      <Ground bare={bare} />
      <Water bare={bare} />
      <Buildings bare={bare} glow={glow} />
      <Forest bare={bare} />
      <Shrubs bare={bare} />
      <Ghost k={ghost} />
      {haze > 0 ? <Mist k={haze} drift={drift} /> : null}
      {survey ? <Survey {...survey} /> : null}
    </ThreeCanvas>
  );
};

// ---------------------------------------------------------------- the count: one block per structure

// PAPER Table 1: structures per survey area. Block 2 is Valeriana's block.
// Laid out 2 x 3 (vertical frame); Block 2 top right.
export const AREAS = [
  { id: "T1", n: 1937, x: -40, z: -74 },
  { id: "B2", n: 1732, x: 40, z: -74 },
  { id: "T2", n: 1038, x: -40, z: 0 },
  { id: "B1", n: 744, x: 40, z: 0 },
  { id: "B3", n: 667, x: -40, z: 62 },
  { id: "T3", n: 646, x: 40, z: 62 },
];
const GAP = 1.5;
const BLOCKS = AREAS.flatMap((a, g) => {
  const side = Math.ceil(Math.sqrt(a.n));
  return Array.from({ length: a.n }, (_, i) => {
    const cx = (i % side) - (side - 1) / 2;
    const cz = Math.floor(i / side) - (side - 1) / 2;
    // Pop in from the middle of each area outwards, with a little jitter.
    const order = Math.hypot(cx, cz) / (side * 0.72) + 0.08 * random(`mv-bo-${g}-${i}`);
    return { x: a.x + cx * GAP, z: a.z + cz * GAP, h: 0.6 + 1.6 * random(`mv-bh-${g}-${i}`), order: Math.min(1, order), b2: a.id === "B2" };
  });
});

const Blocks: React.FC<{ fill: number; split: number }> = ({ fill, split }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.BoxGeometry(1.05, 1, 1.05).translate(0, 0.5, 0), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const blue = new THREE.Color("#8ab4ff");
    const dim = new THREE.Color("#3b4660");
    const yel = new THREE.Color("#f9d23c");
    const c = new THREE.Color();
    BLOCKS.forEach((b, i) => {
      const k = smooth((fill - b.order * 0.9) / 0.1);
      m.makeScale(k > 0 ? 1 : 0, b.h * k + 0.001, k > 0 ? 1 : 0).setPosition(b.x, 0, b.z);
      ref.current?.setMatrixAt(i, m);
      c.copy(blue).lerp(b.b2 ? yel : dim, split);
      ref.current?.setColorAt(i, c);
    });
    if (ref.current) {
      ref.current.instanceMatrix.needsUpdate = true;
      if (ref.current.instanceColor) ref.current.instanceColor.needsUpdate = true;
    }
  }, [fill, split]);
  return (
    <instancedMesh ref={ref} args={[geo, undefined, BLOCKS.length]} frustumCulled={false} castShadow receiveShadow>
      <meshStandardMaterial color="#ffffff" roughness={0.7} emissive="#1a2030" />
    </instancedMesh>
  );
};

export const CountScene: React.FC<{ W: number; H: number; pos: V3; look: V3; fov?: number; fill: number; split: number }> = ({ W, H, pos, look, fov = 40, fill, split }) => (
  <ThreeCanvas
    width={W}
    height={H}
    dpr={1}
    shadows
    style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse 80% 60% at 50% 40%, #1c2540 0%, #0f1420 70%)" }}
  >
    <Rig pos={pos} look={look} fov={fov} />
    <hemisphereLight args={["#cfe0ff", "#1a1f30", 1.0]} />
    <directionalLight
      position={[90, 160, 60]}
      intensity={2.0}
      castShadow
      shadow-mapSize-width={1024}
      shadow-mapSize-height={1024}
      shadow-camera-left={-150}
      shadow-camera-right={150}
      shadow-camera-top={150}
      shadow-camera-bottom={-150}
      shadow-camera-near={10}
      shadow-camera-far={500}
      shadow-bias={-0.0005}
    />
    <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
      <planeGeometry args={[1200, 1200]} />
      <meshStandardMaterial color="#141a2a" roughness={1} />
    </mesh>
    {AREAS.map((a) => {
      const side = Math.ceil(Math.sqrt(a.n)) * GAP + 3;
      return (
        <mesh key={a.id} position={[a.x, 0.02, a.z]} rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
          <planeGeometry args={[side, side]} />
          <meshStandardMaterial color={a.id === "B2" ? mix("#1f2a44", "#4a3f1a", split) : "#1d2438"} roughness={1} />
        </mesh>
      );
    })}
    <Blocks fill={fill} split={split} />
  </ThreeCanvas>
);

// ---------------------------------------------------------------- a real figure laid flat, flown over

// One of the paper's lidar figures as the ground of a 3D scene: the image is unaltered and stays flat
// (nothing is raised into relief); only the camera moves, low and at an angle. Image point (nx, ny)
// sits at reliefPoint(nx, ny, ar). Rings lie on the ground around the features being named.
export const RELIEF_W = 200;
export const reliefPoint = (nx: number, ny: number, ar: number, y = 0): V3 => [(nx - 0.5) * RELIEF_W, y, (ny - 0.5) * (RELIEF_W / ar)];
export type ReliefRing = { nx: number; ny: number; r: number; o: number };

const useTexture = (src: string) => {
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  const [handle] = useState(() => delayRender(`texture ${src}`));
  useEffect(() => {
    new THREE.TextureLoader().load(src, (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 16;
      t.minFilter = THREE.LinearMipmapLinearFilter;
      setTex(t);
      continueRender(handle);
    });
  }, [src, handle]);
  return tex;
};

export const Relief: React.FC<{ W: number; H: number; src: string; ar: number; pos: V3; look: V3; fov?: number; dim?: number; rings?: ReliefRing[] }> = ({ W, H, src, ar, pos, look, fov = 50, dim = 0, rings = [] }) => {
  const tex = useTexture(src);
  const b = 1 - dim;
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "linear-gradient(#aebbb0, #c6cfc2 45%, #c6cfc2)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <fog attach="fog" args={["#c6cfc2", 120, 620]} />
      {/* plain dark-green ground around the figure, fading into haze at the horizon */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.2, 0]}>
        <planeGeometry args={[4000, 4000]} />
        <meshBasicMaterial color="#1d3324" />
      </mesh>
      {tex ? (
        <mesh rotation={[-Math.PI / 2, 0, 0]}>
          <planeGeometry args={[RELIEF_W, RELIEF_W / ar]} />
          <meshBasicMaterial map={tex} color={new THREE.Color(b, b, b)} />
        </mesh>
      ) : null}
      {rings.map((r, i) => (
        <mesh key={i} position={reliefPoint(r.nx, r.ny, ar, 0.15)} rotation={[-Math.PI / 2, 0, 0]}>
          <ringGeometry args={[r.r, r.r + 0.55, 64]} />
          <meshBasicMaterial color="#F9D23C" transparent opacity={r.o} fog={false} />
        </mesh>
      ))}
    </ThreeCanvas>
  );
};
