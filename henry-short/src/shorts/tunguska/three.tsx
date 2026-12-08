import React, { useLayoutEffect, useMemo, useRef } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { random } from "remotion";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// The Tunguska forest as a 3D diorama (an illustration, not to scale): a taiga of instanced trees,
// a fireball arriving from the south-east (FOS: azimuth ~135°), an airburst above the forest, and a
// shock front that knocks the trees down pointing away from the centre while the trees right under
// the burst stay standing, stripped (NASA115; KHR). Everything is a function of `t` (seconds since
// the burst; negative before it), so renders are deterministic.
//
// Axes: +x east, +z south, +y up. The burst is over the origin.

export type V3 = [number, number, number];

export const R_FOREST = 190; // radius of the planted area
export const R_FLAT = 105; // mean reach of the fall zone (stands for ~26 km: 1 km is about 4 units)
// The fall zone is not a circle: a simplified butterfly outline (KHR, NASA115: "butterfly-shaped").
export const wing = (a: number) => 1 + 0.32 * Math.cos(2 * a - 0.5) + 0.12 * Math.cos(4 * a);
export const reach = (x: number, z: number) => R_FLAT * wing(Math.atan2(z, x));
// Lake Cheko: ~9 km from the centre at azimuth ~348° (FOS). North is -z, east is +x.
export const LAKE: V3 = [Math.sin((348 * Math.PI) / 180) * 36, 0, -Math.cos((348 * Math.PI) / 180) * 36];
export const R_STAND = 13; // inside this, trees stay up but lose their branches
export const BURST_Y = 40; // burst height (~10 km at 4 units per km; the trees are not to scale)
export const SHOCK_SPEED = 46; // units per second along the ground
const N_TREES = 3400;

// A river well outside the fall zone (illustrative only: no real river is drawn to place).
export const riverZ = (x: number) => 205 + 28 * Math.sin(x * 0.011 + 0.6) + 9 * Math.sin(x * 0.031);
const BASIN = 10; // Lake Cheko's hollow, exaggerated so it reads (the real lake is ~500 m across)
const baseY = (x: number, z: number) => {
  const r = Math.hypot(x, z);
  // Gentle ground inside the fall zone (so the shock front and labels sit on it), rolling hills beyond.
  const hills = 9 * Math.sin(x * 0.0105 + 1.3) * Math.cos(z * 0.0092) + 4.5 * Math.sin(x * 0.024 + z * 0.019 + 0.4);
  const k = Math.min(1, Math.max(0, (r - 150) / 140));
  return 1.6 * Math.sin(x * 0.021 + 1.3) * Math.cos(z * 0.017) + 0.9 * Math.sin(x * 0.05 + z * 0.043) + hills * k * k;
};
export const LAKE_LEVEL = baseY(LAKE[0], LAKE[2]) - 1.9;
export const groundY = (x: number, z: number) => {
  const dl = Math.hypot(x - LAKE[0], z - LAKE[2]);
  const dr = z - riverZ(x);
  return baseY(x, z) - 4.2 * Math.exp(-(dl * dl) / (2 * BASIN * BASIN * 0.45)) - 3.2 * Math.exp(-(dr * dr) / (2 * 4.5 * 4.5));
};

type Tree = { x: number; z: number; d: number; s: number; lean: number; yaw: number; delay: number; lim: number };

const TREES: Tree[] = (() => {
  const out: Tree[] = [];
  for (let i = 0; out.length < N_TREES && i < N_TREES * 3; i++) {
    const r = R_FOREST * Math.sqrt(random(`tg-r-${i}`));
    const a = random(`tg-a-${i}`) * Math.PI * 2;
    const x = r * Math.cos(a);
    const z = r * Math.sin(a);
    // A few clearings, so the forest reads as land and not as a carpet.
    const clearing = Math.sin(x * 0.045 + 2) * Math.cos(z * 0.052 - 1) > 0.72;
    if (clearing) continue;
    if (Math.hypot(x - LAKE[0], z - LAKE[2]) < 9.5) continue;
    if (Math.abs(z - riverZ(x)) < 8) continue;
    out.push({
      x,
      z,
      d: r,
      s: 0.75 + 0.6 * random(`tg-s-${i}`),
      lean: 0.9 + 0.12 * random(`tg-l-${i}`),
      yaw: (random(`tg-y-${i}`) - 0.5) * 0.35,
      delay: random(`tg-d-${i}`) * 0.25,
      lim: reach(x, z) * (0.94 + 0.12 * random(`tg-m-${i}`)),
    });
  }
  return out;
})();

const easeOut = (p: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, p)), 3);
const sat = (p: number) => Math.max(0, Math.min(1, p));

const Forest: React.FC<{ t: number }> = ({ t }) => {
  const trunks = useRef<THREE.InstancedMesh>(null);
  const crowns = useRef<THREE.InstancedMesh>(null);
  const trunkGeo = useMemo(() => new THREE.CylinderGeometry(0.26, 0.42, 7, 5).translate(0, 3.5, 0), []);
  const stubs = useRef<THREE.InstancedMesh>(null);
  const stubGeo = useMemo(
    () =>
      mergeGeometries(
        Array.from({ length: 9 }, (_, j) => {
          const h = 2.2 + j * 0.55;
          const a = j * 2.4;
          const len = 0.5 + 0.35 * ((j * 7) % 3);
          return new THREE.CylinderGeometry(0.05, 0.1, len, 4)
            .translate(0, len / 2, 0)
            .rotateZ(-1.1)
            .rotateY(a)
            .translate(0, h, 0);
        }),
      ),
    [],
  );
  const crownGeo = useMemo(() => {
    // Two stacked tiers read as a spruce rather than a single cone.
    const a = new THREE.ConeGeometry(1.45, 3.8, 7).translate(0, 4.0, 0).toNonIndexed();
    const b = new THREE.ConeGeometry(1.0, 3.4, 7).translate(0, 6.2, 0).toNonIndexed();
    const pa = a.attributes.position.array as Float32Array;
    const pb = b.attributes.position.array as Float32Array;
    const g = new THREE.BufferGeometry();
    const all = new Float32Array(pa.length + pb.length);
    all.set(pa, 0);
    all.set(pb, pa.length);
    g.setAttribute("position", new THREE.BufferAttribute(all, 3));
    g.computeVertexNormals();
    return g;
  }, []);
  const tint = useMemo(() => {
    const c = new THREE.Color();
    return TREES.map((_, i) => {
      const k = random(`tg-c-${i}`);
      return c.setHSL(0.33 + 0.05 * k, 0.42 + 0.15 * k, 0.2 + 0.1 * random(`tg-c2-${i}`)).clone();
    });
  }, []);
  const logTint = useMemo(() => {
    const c = new THREE.Color();
    return TREES.map((_, i) => c.setHSL(0.09, 0.22, 0.62 + 0.14 * random(`tg-lc-${i}`)).clone());
  }, []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const axis = new THREE.Vector3();
    const up = new THREE.Vector3(0, 1, 0);
    const qy = new THREE.Quaternion();
    const pos = new THREE.Vector3();
    const sc = new THREE.Vector3();
    TREES.forEach((tr, i) => {
      const hit = tr.d / SHOCK_SPEED + tr.delay;
      const p = easeOut((t - hit) / 0.55);
      const stands = tr.d < R_STAND;
      const falls = !stands && tr.d < tr.lim;
      // Fall away from the centre: rotate about the horizontal axis at right angles to the radius.
      const ang = falls ? p * tr.lean * (Math.PI / 2) : !stands ? p * 0.12 * (1 - sat((tr.d - tr.lim) / 30)) : 0;
      const rx = tr.x / (tr.d || 1);
      const rz = tr.z / (tr.d || 1);
      axis.set(rz, 0, -rx).applyAxisAngle(up, tr.yaw).normalize();
      q.setFromAxisAngle(axis, ang);
      qy.setFromAxisAngle(up, tr.yaw * 9);
      q.multiply(qy);
      pos.set(tr.x, groundY(tr.x, tr.z), tr.z);
      sc.setScalar(tr.s);
      m.compose(pos, q, sc);
      trunks.current?.setMatrixAt(i, m);
      trunks.current?.setColorAt(i, logTint[i]);
      // Snapped branch stubs show once the crown is stripped from a standing trunk.
      sc.setScalar(stands ? tr.s * sat((p - 0.4) / 0.4) : 0);
      m.compose(pos, q, sc);
      stubs.current?.setMatrixAt(i, m);
      crowns.current?.setColorAt(i, tint[i]);
      // Crowns: stripped under the burst, thinned where the trees fell.
      const keep = stands ? 1 - 0.92 * p : falls ? 1 - 0.82 * p : 1;
      sc.set(tr.s * keep, tr.s * (stands ? 1 - 0.75 * p : 1), tr.s * keep);
      m.compose(pos, q, sc);
      crowns.current?.setMatrixAt(i, m);
    });
    if (trunks.current) trunks.current.instanceMatrix.needsUpdate = true;
    if (crowns.current) crowns.current.instanceMatrix.needsUpdate = true;
    if (stubs.current) stubs.current.instanceMatrix.needsUpdate = true;
    if (trunks.current?.instanceColor) trunks.current.instanceColor.needsUpdate = true;
    if (crowns.current?.instanceColor) crowns.current.instanceColor.needsUpdate = true;
  }, [t, tint, logTint]);
  return (
    <>
      <instancedMesh ref={stubs} args={[stubGeo, undefined, TREES.length]} frustumCulled={false} castShadow>
        <meshStandardMaterial color="#cdbb98" roughness={0.9} flatShading />
      </instancedMesh>
      <instancedMesh ref={trunks} args={[trunkGeo, undefined, TREES.length]} frustumCulled={false} castShadow receiveShadow>
        <meshStandardMaterial color="#ffffff" roughness={0.9} flatShading />
      </instancedMesh>
      <instancedMesh ref={crowns} args={[crownGeo, undefined, TREES.length]} frustumCulled={false} castShadow>
        <meshStandardMaterial color="#ffffff" roughness={0.85} flatShading />
      </instancedMesh>
    </>
  );
};

const Ground: React.FC<{ t: number }> = ({ t }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(760, 760, 320, 320).rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    const col = new Float32Array(p.count * 3);
    const c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const z = p.getZ(i);
      p.setY(i, groundY(x, z));
      const n = 0.5 + 0.25 * Math.sin(x * 0.06 + 1.7) * Math.cos(z * 0.07) + 0.25 * Math.sin(x * 0.19 - z * 0.23);
      c.setRGB(0.24 + 0.08 * n, 0.36 + 0.1 * n, 0.18 + 0.04 * n);
      // Damp, sandy banks along the water.
      const wet = Math.max(Math.exp(-((Math.hypot(x - LAKE[0], z - LAKE[2]) - 8.5) ** 2) / 6), Math.exp(-((Math.abs(z - riverZ(x)) - 5) ** 2) / 5));
      c.lerp(new THREE.Color(0.55, 0.5, 0.36), 0.75 * wet);
      col.set([c.r, c.g, c.b], i * 3);
    }
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    g.userData.base = col.slice();
    g.computeVertexNormals();
    return g;
  }, []);
  // Scorched, dusty ground spreads behind the shock front: blended into the ground's own colours.
  const r = Math.max(0.001, t * SHOCK_SPEED);
  useLayoutEffect(() => {
    const p = geo.attributes.position;
    const col = geo.attributes.color as THREE.BufferAttribute;
    const base = geo.userData.base as Float32Array;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const z = p.getZ(i);
      const d = Math.hypot(x, z);
      const lim = Math.min(r, reach(x, z));
      const k = t > 0 ? sat((lim - d) / 14) : 0;
      const n = 0.5 + 0.5 * Math.sin(x * 0.31 + z * 0.17);
      const sr = 0.33 + 0.07 * n, sg = 0.3 + 0.06 * n, sb = 0.22 + 0.04 * n;
      col.setXYZ(i, base[i * 3] + (sr - base[i * 3]) * k, base[i * 3 + 1] + (sg - base[i * 3 + 1]) * k, base[i * 3 + 2] + (sb - base[i * 3 + 2]) * k);
    }
    col.needsUpdate = true;
  }, [geo, r, t]);
  return (
    <>
      <mesh geometry={geo} receiveShadow>
        <meshStandardMaterial vertexColors roughness={1} flatShading />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -4, 0]}>
        <planeGeometry args={[5000, 5000]} />
        <meshStandardMaterial color="#4f6b41" roughness={1} />
      </mesh>
      <River />
    </>
  );
};

const River: React.FC = () => {
  const geo = useMemo(() => {
    const N = 220;
    const pos: number[] = [];
    const idx: number[] = [];
    for (let i = 0; i <= N; i++) {
      const x = -380 + (760 * i) / N;
      const z = riverZ(x);
      const w = 4.2 + 1.2 * Math.sin(x * 0.05);
      const y = baseY(x, z) - 1.2;
      pos.push(x, y, z - w, x, y, z + w);
      if (i < N) idx.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 1, i * 2 + 3, i * 2 + 2);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    g.setIndex(idx);
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geo}>
      <meshStandardMaterial color="#3b7fb8" roughness={0.18} metalness={0.25} side={THREE.DoubleSide} />
    </mesh>
  );
};

const SUN_DIR = new THREE.Vector3(220, 130, -140).normalize();
const Sun: React.FC = () => {
  const p = SUN_DIR.clone().multiplyScalar(1400).toArray() as V3;
  return (
    <>
      <mesh position={p}>
        <sphereGeometry args={[30, 24, 16]} />
        <meshBasicMaterial color="#fff8e2" fog={false} />
      </mesh>
      {[90, 160, 260].map((r, i) => (
        <mesh key={i} position={p}>
          <sphereGeometry args={[r, 24, 16]} />
          <meshBasicMaterial color="#fff1c8" transparent opacity={0.16 - i * 0.04} depthWrite={false} fog={false} blending={THREE.AdditiveBlending} />
        </mesh>
      ))}
    </>
  );
};

// Water in Lake Cheko's hollow: the hollow's own slopes make the shoreline.
const LAKE_SHAPE = (() => {
  // An irregular, slightly elongated shoreline, so it reads as a lake and not a disc.
  const sh = new THREE.Shape();
  for (let k = 0; k <= 96; k++) {
    const a = (k / 96) * Math.PI * 2;
    const r = 7.4 + 0.9 * Math.sin(3 * a + 0.4) + 0.5 * Math.sin(5 * a + 1.7) + 0.3 * Math.sin(9 * a);
    const x = r * Math.cos(a) * 1.18;
    const y = r * Math.sin(a) * 0.82;
    if (k === 0) sh.moveTo(x, y);
    else sh.lineTo(x, y);
  }
  return new THREE.ShapeGeometry(sh, 4);
})();
const LakeWater: React.FC<{ st: number }> = ({ st }) => {
  // After the splash the surface ripples (rings), then settles.
  return (
    <>
      <mesh position={[LAKE[0], LAKE_LEVEL, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0.6]} geometry={LAKE_SHAPE}>
        <meshStandardMaterial color="#2a74b5" roughness={0.08} metalness={0.35} />
      </mesh>
      <mesh position={[LAKE[0], LAKE_LEVEL + 0.02, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0.6]} geometry={LAKE_SHAPE} scale={[0.82, 0.82, 1]}>
        <meshStandardMaterial color="#1f5f9c" roughness={0.08} metalness={0.35} />
      </mesh>
      {st > 0
        ? [0, 0.35, 0.7, 1.05].map((d, i) => {
            const k = st - d;
            if (k <= 0 || k > 3) return null;
            const r = 1 + 2.6 * k;
            return (
              <mesh key={i} position={[LAKE[0], LAKE_LEVEL + 0.05, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0]}>
                <ringGeometry args={[r, r + 0.35, 48]} />
                <meshBasicMaterial color="#e6f3ff" transparent opacity={0.85 * (1 - k / 3)} depthWrite={false} />
              </mesh>
            );
          })
        : null}
    </>
  );
};

const DROPS = Array.from({ length: 420 }, (_, i) => {
  const a = random(`tg-wa-${i}`) * Math.PI * 2;
  const up = random(`tg-wu-${i}`);
  return { a, vo: 1 + 6 * random(`tg-wo-${i}`) * (1 - 0.6 * up), vu: 10 + 20 * up, s: 0.06 + 0.12 * random(`tg-ws-${i}`), mud: random(`tg-wm-${i}`) < 0.12 };
});
const Splash: React.FC<{ st: number }> = ({ st }) => {
  const water = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.SphereGeometry(1, 8, 6), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    const c = new THREE.Color();
    DROPS.forEach((d, i) => {
      const y = d.vu * st - 15 * st * st;
      const r = d.vo * st;
      const live = st > 0 && y > -0.2;
      const sc = live ? d.s : 0;
      m.compose(new THREE.Vector3(LAKE[0] + Math.cos(d.a) * r, LAKE_LEVEL + Math.max(0, y), LAKE[2] + Math.sin(d.a) * r), q, new THREE.Vector3(sc, sc, sc));
      water.current?.setMatrixAt(i, m);
      water.current?.setColorAt(i, d.mud ? c.set("#6e5c44") : c.set("#e8f4ff"));
    });
    if (water.current) {
      water.current.instanceMatrix.needsUpdate = true;
      if (water.current.instanceColor) water.current.instanceColor.needsUpdate = true;
    }
  }, [st, geo]);
  if (st <= 0 || st > 3.2) return null;
  const col = Math.sin(Math.PI * Math.min(1, st / 1.3));
  const steam = Math.min(1, st / 0.6) * (1 - Math.min(1, Math.max(0, (st - 1.5) / 1.7)));
  return (
    <>
      <instancedMesh ref={water} args={[geo, undefined, DROPS.length]} frustumCulled={false}>
        <meshLambertMaterial color="#ffffff" transparent opacity={0.9} />
      </instancedMesh>
      {col > 0.02
        ? [1, 0.7, 0.45].map((w, i) => (
            <mesh key={i} position={[LAKE[0], LAKE_LEVEL + 6 * col * (1 + i * 0.25), LAKE[2]]} scale={[(1.2 + 0.7 * st) * w * 1.6, 12 * col * (1 + i * 0.5), (1.2 + 0.7 * st) * w * 1.6]}>
              <cylinderGeometry args={[0.25, 1, 1, 20, 1, true]} />
              <meshLambertMaterial color="#f2f8ff" transparent opacity={0.32} depthWrite={false} side={THREE.DoubleSide} />
            </mesh>
          ))
        : null}
      {[0, 1, 2, 3, 4].map((i) => (
        <mesh key={i} position={[LAKE[0] + Math.cos(i * 1.3) * 2.5, LAKE_LEVEL + 3 + st * (4 + i), LAKE[2] + Math.sin(i * 1.3) * 2.5]} scale={(2 + 1.4 * st) * (0.8 + 0.1 * i)}>
          <icosahedronGeometry args={[1, 3]} />
          <meshLambertMaterial color="#eef1f3" transparent opacity={0.28 * steam} depthWrite={false} />
        </mesh>
      ))}
    </>
  );
};

// The proposed fragment (FOS's preferred variant): a piece that separated high on the incoming
// path, before the airburst, and "fell aside the main body" on its own course to the lake. It never
// leaves the burst point (FOS excludes that). Starts on the fireball's path, south-east and high.
const START: V3 = [330, 150, 330]; // where the fireball's path enters the view
const FRAG_FROM: V3 = [START[0] * 0.42 + 26, BURST_Y + (START[1] - BURST_Y) * 0.42, START[2] * 0.42 - 26];
export const fragmentAt = (k: number): V3 => {
  const e = k * k;
  return [
    FRAG_FROM[0] + (LAKE[0] - FRAG_FROM[0]) * k,
    FRAG_FROM[1] + (LAKE_LEVEL - FRAG_FROM[1]) * e,
    FRAG_FROM[2] + (LAKE[2] - FRAG_FROM[2]) * k,
  ];
};
const Fragment: React.FC<{ k: number }> = ({ k }) => {
  if (k <= 0 || k >= 1) return null;
  const p = fragmentAt(k);
  const q = fragmentAt(Math.max(0, k - 0.04));
  const dir = new THREE.Vector3(q[0] - p[0], q[1] - p[1], q[2] - p[2]);
  const len = Math.max(0.001, dir.length());
  dir.normalize();
  const quat = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
  const L = 10 + 14 * k;
  const mid = (l: number): V3 => [p[0] + (dir.x * l) / 2, p[1] + (dir.y * l) / 2, p[2] + (dir.z * l) / 2];
  void len;
  return (
    <>
      <mesh position={p} rotation={[k * 9, k * 7, 0]}>
        <dodecahedronGeometry args={[1.8, 0]} />
        <meshStandardMaterial color="#3a2f28" emissive="#ff7a2a" emissiveIntensity={0.6} roughness={0.8} flatShading />
      </mesh>
      <mesh position={mid(L)} quaternion={quat}>
        <cylinderGeometry args={[0.05, 2.0, L, 10, 1, true]} />
        <meshBasicMaterial color="#ffb24d" transparent opacity={0.8} depthWrite={false} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={mid(L * 0.6)} quaternion={quat}>
        <cylinderGeometry args={[0.03, 1.0, L * 0.6, 10, 1, true]} />
        <meshBasicMaterial color="#fff3cf" transparent opacity={0.95} depthWrite={false} side={THREE.DoubleSide} />
      </mesh>
      {Array.from({ length: 10 }, (_, i) => {
        const kk = k - 0.03 - i * 0.035;
        if (kk <= 0) return null;
        const s = fragmentAt(kk);
        return (
          <mesh key={i} position={[s[0], s[1] + i * 0.25, s[2]]} scale={0.8 + 0.28 * i}>
            <icosahedronGeometry args={[1, 1]} />
            <meshLambertMaterial color="#8c8580" transparent opacity={0.5 * (1 - i / 10)} depthWrite={false} flatShading />
          </mesh>
        );
      })}
      <Glow p={p} r={8} o={0.95} />
    </>
  );
};

// The fireball's path: in from the south-east, shallow, down to the burst point.
export const fireballAt = (t: number, lead: number): V3 => {
  const k = sat(1 + t / lead); // 0 at t = -lead, 1 at the burst
  const e = k * k * (3 - 2 * k) * 0.35 + k * 0.65;
  return [START[0] * (1 - e), BURST_Y + (START[1] - BURST_Y) * (1 - e), START[2] * (1 - e)];
};

// A soft glow: nested additive shells, brightest at the core.
const Glow: React.FC<{ p: V3; r: number; o: number; color?: string }> = ({ p, r, o, color = "#ffc46a" }) => (
  <>
    {[1, 0.78, 0.6, 0.45, 0.32, 0.2].map((k, i) => (
      <mesh key={i} position={p} scale={r * k}>
        <sphereGeometry args={[1, 24, 16]} />
        <meshBasicMaterial color={i > 3 ? "#fff8e0" : color} transparent opacity={o * (0.14 + 0.07 * i)} depthWrite={false} blending={THREE.AdditiveBlending} />
      </mesh>
    ))}
  </>
);

const DIR = new THREE.Vector3(START[0], START[1] - BURST_Y, START[2]).normalize(); // from the burst back up the path
const TRAIL_Q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), DIR);

const Fireball: React.FC<{ t: number; lead: number }> = ({ t, lead }) => {
  const [x, y, z] = fireballAt(Math.min(t, 0), lead);
  const before = t < 0;
  const grow = easeOut(t / 0.45);
  const fade = 1 - sat((t - 0.15) / 1.4);
  const k = sat(1 + t / lead);
  const len = 60 + 150 * k;
  // The trail: a hot core and a wider band of smoke, both tapering away behind the head.
  const trail = (r: number, l: number, color: string, o: number, add: boolean) => (
    <mesh position={[x + (DIR.x * l) / 2, y + (DIR.y * l) / 2, z + (DIR.z * l) / 2]} quaternion={TRAIL_Q}>
      <cylinderGeometry args={[0.05, r, l, 12, 1, true]} />
      <meshBasicMaterial color={color} transparent opacity={o} depthWrite={false} side={THREE.DoubleSide} blending={add ? THREE.AdditiveBlending : THREE.NormalBlending} />
    </mesh>
  );
  return (
    <>
      {before ? (
        <>
          {trail(5.5, len, "#b9b2a6", 0.5, false)}
          {trail(3.2, len * 0.7, "#ff9a3c", 0.75, false)}
          {trail(1.6, len * 0.45, "#fff0c0", 0.95, false)}
          <mesh position={[x, y, z]}>
            <sphereGeometry args={[3.6, 20, 14]} />
            <meshBasicMaterial color="#fffbe6" />
          </mesh>
          <Glow p={[x, y, z]} r={15} o={0.9} />
        </>
      ) : fade > 0 ? (
        <>
          <mesh position={[0, BURST_Y, 0]} scale={3 + 6 * grow}>
            <sphereGeometry args={[1, 28, 20]} />
            <meshBasicMaterial color="#fffbe6" transparent opacity={fade} depthWrite={false} />
          </mesh>
          <Glow p={[0, BURST_Y, 0]} r={10 + 26 * grow} o={0.8 * fade} />
        </>
      ) : null}
      <pointLight
        position={before ? [x, y, z] : [0, BURST_Y, 0]}
        color="#ffd9a0"
        intensity={before ? 20000 : 70000 * fade * fade}
        distance={0}
        decay={2}
      />
    </>
  );
};

// The shock front on the ground: a bright leading ring and a wider band of dust behind it.
const Shock: React.FC<{ t: number }> = ({ t }) => {
  if (t <= 0) return null;
  const r = t * SHOCK_SPEED;
  const o = 1 - sat((r - R_FLAT * 0.9) / (R_FLAT * 0.7));
  if (o <= 0) return null;
  return (
    <>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 4.5, 0]}>
        <ringGeometry args={[Math.max(0, r - 3.5), r, 96]} />
        <meshBasicMaterial color="#fff4dc" transparent opacity={0.85 * o} depthWrite={false} side={THREE.DoubleSide} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 4.2, 0]}>
        <ringGeometry args={[Math.max(0, r - 26), r - 3.5, 96]} />
        <meshBasicMaterial color="#d8c9a6" transparent opacity={0.4 * o} depthWrite={false} side={THREE.DoubleSide} />
      </mesh>
    </>
  );
};

// A flat ribbon on the ground between two points (a dashed measuring line).
const Dashes: React.FC<{ a: V3; b: V3; k: number; color?: string }> = ({ a, b, k, color = "#ffffff" }) => {
  const n = 9;
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const u = (i + 0.5) / n;
        if (u > k) return null;
        const len = Math.hypot(b[0] - a[0], b[2] - a[2]) / n;
        return (
          <mesh key={i} position={[a[0] + (b[0] - a[0]) * u, groundY(a[0] + (b[0] - a[0]) * u, a[2] + (b[2] - a[2]) * u) + 3.6, a[2] + (b[2] - a[2]) * u]} rotation={[0, Math.atan2(b[0] - a[0], b[2] - a[2]), 0]}>
            <boxGeometry args={[0.7, 0.3, len * 0.55]} />
            <meshBasicMaterial color={color} />
          </mesh>
        );
      })}
    </>
  );
};

const Outline: React.FC<{ k: number }> = ({ k }) => {
  const geo = useMemo(() => {
    const pts = Array.from({ length: 241 }, (_, i) => {
      const a = (i / 240) * Math.PI * 2;
      const d = R_FLAT * wing(a);
      return new THREE.Vector3(d * Math.cos(a), groundY(d * Math.cos(a), d * Math.sin(a)) + 4.5, d * Math.sin(a));
    });
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts, true), 480, 1.5, 6, true);
  }, []);
  useLayoutEffect(() => {
    geo.setDrawRange(0, Math.floor(480 * 6 * 6 * sat(k)));
  }, [geo, k]);
  return k > 0 ? (
    <mesh geometry={geo}>
      <meshBasicMaterial color="#F9D23C" />
    </mesh>
  ) : null;
};

// World point to screen pixels, for labels drawn over the canvas.
export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 1, 3000);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

const DUST = Array.from({ length: 420 }, (_, i) => {
  const a = random(`tg-da-${i}`) * Math.PI * 2;
  const u = Math.sqrt(random(`tg-du-${i}`));
  return { a, u, s: 1.2 + 2.2 * random(`tg-ds-${i}`), h: random(`tg-dh-${i}`) };
});
const Dust: React.FC<{ t: number }> = ({ t }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 1), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    DUST.forEach((d, i) => {
      const lim = R_FLAT * wing(d.a);
      const dist = d.u * lim * 1.05;
      const age = t - dist / SHOCK_SPEED;
      const k = age > 0 ? sat(age / 1.2) : 0;
      const fade = age > 0 ? 1 - sat((age - 0.8) / 2.2) : 0;
      const sc = d.s * (0.3 + 1.2 * k) * fade;
      const out = dist + 6 * k;
      m.compose(new THREE.Vector3(Math.cos(d.a) * out, 3 + (2 + 5 * d.h) * k, Math.sin(d.a) * out), q, new THREE.Vector3(sc * 1.6, sc * 0.8, sc * 1.6));
      ref.current?.setMatrixAt(i, m);
    });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [t]);
  if (t <= 0 || t > 12) return null;
  return (
    <instancedMesh ref={ref} args={[geo, undefined, DUST.length]} frustumCulled={false}>
      <meshLambertMaterial color="#cbbd9f" transparent opacity={0.35} depthWrite={false} flatShading />
    </instancedMesh>
  );
};

// The smoke the fireball left in the sky (witnesses: "a fireball trailing smoke", NASA115): it lingers
// and drifts after the burst.
const SmokeTrail: React.FC<{ t: number; lead: number }> = ({ t, lead }) => {
  const n = 40;
  const fade = 1 - sat((t - 1) / 7);
  if (fade <= 0) return null;
  return (
    <>
      {Array.from({ length: n }, (_, i) => {
        const tt = -lead + (lead * i) / n;
        if (tt > Math.min(t, 0)) return null;
        const p = fireballAt(tt, lead);
        const age = Math.min(t, 0) - tt + Math.max(0, t);
        const sc = 2 + 1.6 * Math.min(age, 4) + random(`tg-sm-${i}`) * 1.5;
        return (
          <mesh key={i} position={[p[0], p[1] + 0.8 * age, p[2]]} scale={sc}>
            <icosahedronGeometry args={[1, 1]} />
            <meshLambertMaterial color="#d9d3c8" transparent opacity={0.5 * fade * Math.min(1, age * 2)} depthWrite={false} flatShading />
          </mesh>
        );
      })}
    </>
  );
};

const CLOUDS: { p: V3; s: number }[] = Array.from({ length: 16 }, (_, i) => ({
  p: [(random(`tg-cx-${i}`) - 0.5) * 1100, 150 + random(`tg-cy-${i}`) * 60, (random(`tg-cz-${i}`) - 0.5) * 1100],
  s: 14 + random(`tg-cs-${i}`) * 16,
}));

const Clouds: React.FC = () => (
  <>
    {CLOUDS.map((c, i) => (
      <group key={i} position={c.p} scale={[c.s * 1.7, c.s * 0.45, c.s]}>
        {[
          [0, 0, 0, 1],
          [0.9, 0.1, 0.2, 0.75],
          [-0.85, 0.05, -0.1, 0.7],
          [0.2, 0.32, -0.5, 0.62],
          [-0.35, 0.3, 0.45, 0.58],
          [1.45, -0.05, -0.2, 0.5],
          [-1.4, -0.08, 0.25, 0.48],
        ].map(([x, y, z, s], j) => (
          <mesh key={j} position={[x, y, z]} scale={s}>
            <icosahedronGeometry args={[1, 2]} />
            <meshStandardMaterial color="#ffffff" emissive="#c7d4e2" emissiveIntensity={0.55} roughness={1} />
          </mesh>
        ))}
      </group>
    ))}
  </>
);

const Rig: React.FC<{ pos: V3; look: V3; fov: number }> = ({ pos, look, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 1;
    camera.far = 3000;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const Diorama: React.FC<{
  W: number;
  H: number;
  /** seconds since the burst; negative before it */
  t: number;
  /** seconds the fireball takes to cross the sky before the burst */
  lead?: number;
  pos: V3;
  look: V3;
  fov?: number;
  fireball?: boolean;
  fog?: boolean;
  /** 0-1: draws the outline of the fall zone */
  outline?: number;
  /** fragment 0-1 flies a piece from the burst point to Lake Cheko; splash is seconds since it hit */
  lake?: boolean;
  fragment?: number;
  splash?: number;
  sun?: boolean;
  /** 0-1: dashed line on the ground from the centre to the lake */
  toLake?: number;
  /** 0-1: a vertical measuring line from the ground up to the burst point */
  pole?: number;
}> = ({ W, H, t, lead = 2, pos, look, fov = 42, fireball = true, fog = true, outline = 0, lake = false, fragment = 0, splash = 0, toLake = 0, pole = 0, sun = true }) => {
  const glow = t >= 0 ? Math.pow(1 - sat(t / 1.6), 2) : 0;
  return (
    <ThreeCanvas
      width={W}
      height={H}
      dpr={1}
      shadows
      style={{ position: "absolute", inset: 0, background: "linear-gradient(to bottom, #2f74c8 0%, #6fa8e0 34%, #bcd8ee 58%, #e4ecef 100%)" }}
    >
      <Rig pos={pos} look={look} fov={fov} />
      {fog ? <fog attach="fog" args={["#d5e4ee", 260, 900]} /> : null}
      <hemisphereLight args={["#dcecff", "#5a6b45", 1.15 + 1.2 * glow]} />
      <directionalLight
        position={[220, 130, -140]}
        intensity={2.2}
        color="#fff1d6"
        castShadow
        shadow-mapSize-width={2048}
        shadow-mapSize-height={2048}
        shadow-camera-left={-220}
        shadow-camera-right={220}
        shadow-camera-top={220}
        shadow-camera-bottom={-220}
        shadow-camera-near={10}
        shadow-camera-far={700}
        shadow-bias={-0.0006}
      />
      <Ground t={t} />
      <Forest t={t} />
      <Clouds />
      {fireball ? <Fireball t={t} lead={lead} /> : null}
      <Shock t={t} />
      <Dust t={t} />
      {fireball ? <SmokeTrail t={t} lead={lead} /> : null}
      <Outline k={outline} />
      <LakeWater st={lake ? splash : 0} />
      {lake ? <Splash st={splash} /> : null}
      {toLake > 0 ? <Dashes a={[0, 0, 0]} b={LAKE} k={toLake} /> : null}
      {lake ? <Fragment k={fragment} /> : null}
      {sun ? <Sun /> : null}
      {pole > 0 ? (
        <mesh position={[0, 3 + ((BURST_Y - 3) * pole) / 2, 0]}>
          <cylinderGeometry args={[0.35, 0.35, (BURST_Y - 3) * pole, 6]} />
          <meshBasicMaterial color="#ffffff" />
        </mesh>
      ) : null}
    </ThreeCanvas>
  );
};
