import React, { useLayoutEffect, useMemo, useRef } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { random } from "remotion";
import * as THREE from "three";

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

export const groundY = (x: number, z: number) =>
  1.6 * Math.sin(x * 0.021 + 1.3) * Math.cos(z * 0.017) + 0.9 * Math.sin(x * 0.05 + z * 0.043);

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
    if (Math.hypot(x - LAKE[0], z - LAKE[2]) < 7.5) continue;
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
      crowns.current?.setColorAt(i, tint[i]);
      // Crowns: stripped under the burst, thinned where the trees fell.
      const keep = stands ? 1 - 0.92 * p : falls ? 1 - 0.82 * p : 1;
      sc.set(tr.s * keep, tr.s * (stands ? 1 - 0.75 * p : 1), tr.s * keep);
      m.compose(pos, q, sc);
      crowns.current?.setMatrixAt(i, m);
    });
    if (trunks.current) trunks.current.instanceMatrix.needsUpdate = true;
    if (crowns.current) crowns.current.instanceMatrix.needsUpdate = true;
    if (trunks.current?.instanceColor) trunks.current.instanceColor.needsUpdate = true;
    if (crowns.current?.instanceColor) crowns.current.instanceColor.needsUpdate = true;
  }, [t]);
  return (
    <>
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
    const g = new THREE.PlaneGeometry(1400, 1400, 180, 180).rotateX(-Math.PI / 2);
    const p = g.attributes.position;
    const col = new Float32Array(p.count * 3);
    const c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i);
      const z = p.getZ(i);
      p.setY(i, groundY(x, z));
      const n = 0.5 + 0.25 * Math.sin(x * 0.06 + 1.7) * Math.cos(z * 0.07) + 0.25 * Math.sin(x * 0.19 - z * 0.23);
      c.setRGB(0.24 + 0.08 * n, 0.36 + 0.1 * n, 0.18 + 0.04 * n);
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
    </>
  );
};

// The fireball's path: in from the south-east, shallow, down to the burst point.
const START: V3 = [330, 150, 330];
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
          <mesh key={i} position={[a[0] + (b[0] - a[0]) * u, 5.2, a[2] + (b[2] - a[2]) * u]} rotation={[0, Math.atan2(b[0] - a[0], b[2] - a[2]), 0]}>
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
      return new THREE.Vector3(d * Math.cos(a), 6, d * Math.sin(a));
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

const LakeMesh: React.FC<{ splash: number }> = ({ splash }) => (
  <>
    <mesh position={[LAKE[0], 3.1, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0.5]} scale={[1.35, 0.85, 1]}>
      <circleGeometry args={[5.4, 28]} />
      <meshBasicMaterial color="#3d86cf" />
    </mesh>
    <mesh position={[LAKE[0], 3.05, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0.5]} scale={[1.35, 0.85, 1]}>
      <circleGeometry args={[6.1, 28]} />
      <meshBasicMaterial color="#cfe6fa" />
    </mesh>
    {splash > 0 && splash < 1 ? (
      <mesh position={[LAKE[0], 5.4, LAKE[2]]} rotation={[-Math.PI / 2, 0, 0]}>
        <ringGeometry args={[4 + 16 * splash, 5.2 + 16 * splash, 48]} />
        <meshBasicMaterial color="#ffd27a" transparent opacity={1 - splash} side={THREE.DoubleSide} depthWrite={false} />
      </mesh>
    ) : null}
  </>
);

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
          [0.2, 0.25, -0.5, 0.6],
        ].map(([x, y, z, s], j) => (
          <mesh key={j} position={[x, y, z]} scale={s}>
            <icosahedronGeometry args={[1, 1]} />
            <meshBasicMaterial color="#f6f9fc" />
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
  /** show Lake Cheko; fragment 0-1 flies a piece from the burst point to it; splash 0-1 */
  lake?: boolean;
  fragment?: number;
  splash?: number;
  /** 0-1: dashed line on the ground from the centre to the lake */
  toLake?: number;
  /** 0-1: a vertical measuring line from the ground up to the burst point */
  pole?: number;
}> = ({ W, H, t, lead = 2, pos, look, fov = 42, fireball = true, fog = true, outline = 0, lake = false, fragment = 0, splash = 0, toLake = 0, pole = 0 }) => {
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
      {lake ? <LakeMesh splash={splash} /> : null}
      {toLake > 0 ? <Dashes a={[0, 0, 0]} b={LAKE} k={toLake} /> : null}
      {fragment > 0 && fragment < 1 ? (
        <>
          <mesh position={[LAKE[0] * fragment, BURST_Y * (1 - fragment * fragment) + 4, LAKE[2] * fragment]}>
            <sphereGeometry args={[1.5, 14, 10]} />
            <meshBasicMaterial color="#fff1c4" />
          </mesh>
          <Glow p={[LAKE[0] * fragment, BURST_Y * (1 - fragment * fragment) + 4, LAKE[2] * fragment]} r={6} o={0.9} />
        </>
      ) : null}
      {pole > 0 ? (
        <mesh position={[0, 3 + ((BURST_Y - 3) * pole) / 2, 0]}>
          <cylinderGeometry args={[0.35, 0.35, (BURST_Y - 3) * pole, 6]} />
          <meshBasicMaterial color="#ffffff" />
        </mesh>
      ) : null}
    </ThreeCanvas>
  );
};
