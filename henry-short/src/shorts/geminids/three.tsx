import React, { useEffect, useLayoutEffect, useMemo, useRef, useState } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { continueRender, delayRender, random, staticFile } from "remotion";
import * as THREE from "three";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// 3D illustrations for the Geminids short. Two worlds:
//  - Space: the Sun, the orbits of Mercury, Venus and Earth, Phaethon's long orbit and the Geminid
//    dust stream along it. Distances are to scale (1 AU = 100 units; Phaethon q = 0.14 AU,
//    Q ≈ 2.40 AU, a = 1.271 AU, e = 0.890 per JL10's orbit table); bodies are drawn far too big to
//    see, and Phaethon's 22° tilt is flattened into one plane (noted in SOURCES, not on screen).
//  - Rock: Phaethon close up, a lumpy grey asteroid that can glow with heat, crack, shed a tail of
//    dust (grey) or sodium (yellow-orange), break apart, and be passed by a small spacecraft.
// Everything is a pure function of its props, so renders are deterministic.

export type V3 = [number, number, number];
const sat = (x: number) => Math.max(0, Math.min(1, x));

// ------------------------------------------------------------------ shared

const glowTexture = (() => {
  let tex: THREE.Texture | null = null;
  return () => {
    if (tex) return tex;
    const c = document.createElement("canvas");
    c.width = c.height = 256;
    const g = c.getContext("2d")!;
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    r.addColorStop(0, "rgba(255,255,255,1)");
    r.addColorStop(0.18, "rgba(255,255,255,0.75)");
    r.addColorStop(0.45, "rgba(255,255,255,0.18)");
    r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r;
    g.fillRect(0, 0, 256, 256);
    tex = new THREE.CanvasTexture(c);
    return tex;
  };
})();

const Glow: React.FC<{ p: V3; s: number; color: string; o?: number }> = ({ p, s, color, o = 1 }) => (
  <sprite position={p} scale={[s, s, s]}>
    <spriteMaterial map={glowTexture()} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} />
  </sprite>
);

const Rig: React.FC<{ pos: V3; look: V3; fov: number; far?: number }> = ({ pos, look, fov, far = 6000 }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 0.1;
    camera.far = far;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.1, 6000);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

const STAR_N = 2600;
const StarField: React.FC<{ r?: number }> = ({ r = 2500 }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const p = new Float32Array(STAR_N * 3);
    const c = new Float32Array(STAR_N * 3);
    for (let i = 0; i < STAR_N; i++) {
      const u = random(`gm-su-${i}`) * 2 - 1;
      const a = random(`gm-sa-${i}`) * Math.PI * 2;
      const s = Math.sqrt(1 - u * u);
      p.set([Math.cos(a) * s * r, u * r, Math.sin(a) * s * r], i * 3);
      const b = 0.35 + 0.65 * Math.pow(random(`gm-sb-${i}`), 3);
      const warm = random(`gm-sw-${i}`);
      c.set([b * (0.85 + 0.15 * warm), b * 0.92, b * (1.05 - 0.2 * warm)], i * 3);
    }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    g.setAttribute("color", new THREE.BufferAttribute(c, 3));
    return g;
  }, [r]);
  return (
    <points geometry={geo}>
      <pointsMaterial size={2.2} sizeAttenuation={false} vertexColors transparent opacity={0.95} depthWrite={false} />
    </points>
  );
};

// ------------------------------------------------------------------ orbits (1 AU = 100 units)

export const AU = 100;
export const PH = { a: 1.271, e: 0.89, w: -0.6 }; // w: direction of perihelion in the drawing plane
const phB = PH.a * Math.sqrt(1 - PH.e * PH.e);
/** Phaethon's position for eccentric anomaly E (radians); E = 0 is perihelion. */
export const phaethonAt = (E: number, a = PH.a, e = PH.e, w = PH.w): V3 => {
  const b = a * Math.sqrt(1 - e * e);
  const x = a * (Math.cos(E) - e) * AU;
  const z = b * Math.sin(E) * AU;
  return [x * Math.cos(w) - z * Math.sin(w), 0, x * Math.sin(w) + z * Math.cos(w)];
};
/** Mean anomaly (0-1 of an orbit) to eccentric anomaly, so the asteroid speeds up near the Sun. */
export const eccentric = (M01: number, e = PH.e) => {
  const M = M01 * Math.PI * 2;
  let E = M;
  for (let i = 0; i < 30; i++) E = E - (E - e * Math.sin(E) - M) / (1 - e * Math.cos(E));
  return E;
};
/** Where Phaethon's drawn orbit crosses Earth's (r = 1 AU), outbound. */
export const CROSS_E = Math.acos((1 - 1 / PH.a) / PH.e);
export const EARTH_CROSS = phaethonAt(CROSS_E);
export const earthAngleOfCross = Math.atan2(EARTH_CROSS[2], EARTH_CROSS[0]);
void phB;

const Ring: React.FC<{ pts: V3[]; color: string; o?: number; k?: number }> = ({ pts, color, o = 0.8, k = 1 }) => {
  const obj = useMemo(() => {
    const n = Math.max(2, Math.floor(pts.length * sat(k)));
    const geo = new THREE.BufferGeometry().setFromPoints(pts.slice(0, n).map((p) => new THREE.Vector3(...p)));
    return new THREE.Line(geo, new THREE.LineBasicMaterial({ color, transparent: true, opacity: o, depthWrite: false }));
  }, [pts, k, color, o]);
  return <primitive object={obj} />;
};
const circle = (r: number, n = 256): V3[] => Array.from({ length: n + 1 }, (_, i) => [Math.cos((i / n) * Math.PI * 2) * r, 0, Math.sin((i / n) * Math.PI * 2) * r]);
const ellipse = (a: number, e: number, w: number, n = 400): V3[] => Array.from({ length: n + 1 }, (_, i) => phaethonAt((i / n) * Math.PI * 2, a, e, w));

const PLANETS = {
  mercury: { r: 0.387, color: "#b9b2a8", size: 1.6, period: 0.241 },
  venus: { r: 0.723, color: "#e8cf9a", size: 2.4, period: 0.615 },
  earth: { r: 1.0, color: "#4f8fe0", size: 2.6, period: 1 },
};

// Geminid dust: grains spread along Phaethon's orbit, a little inside and outside it (B25: the
// dense core sits just outside the orbit; CS23: models put it inside), denser near the asteroid.
const DUST_N = 2200;
const DUST = Array.from({ length: DUST_N }, (_, i) => ({
  E: random(`gm-de-${i}`) * Math.PI * 2,
  off: (random(`gm-do-${i}`) - 0.5) * 0.06,
  y: (random(`gm-dy-${i}`) - 0.5) * 2.4,
  b: 0.4 + 0.6 * random(`gm-db-${i}`),
}));
const Stream: React.FC<{ o: number; color?: string }> = ({ o, color = "#ffe6b0" }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const p = new Float32Array(DUST_N * 3);
    DUST.forEach((d, i) => {
      const q = phaethonAt(d.E, PH.a * (1 + d.off), PH.e);
      p.set([q[0], d.y, q[2]], i * 3);
    });
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    return g;
  }, []);
  if (o <= 0) return null;
  return (
    <points geometry={geo}>
      <pointsMaterial size={2.4} sizeAttenuation={false} color={color} transparent opacity={0.55 * o} depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  );
};

// A generic comet on its own long orbit, with a dust trail behind it, for the "most showers come
// from comets" beat (not a real comet's orbit).
const COMET = { a: 3.2, e: 0.75, w: 2.3 };
const COMET_DUST = Array.from({ length: 1500 }, (_, i) => ({ E: random(`gm-ce-${i}`) * Math.PI * 2, off: (random(`gm-co-${i}`) - 0.5) * 0.05, y: (random(`gm-cy-${i}`) - 0.5) * 3 }));
const CometTrail: React.FC<{ o: number }> = ({ o }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const p = new Float32Array(COMET_DUST.length * 3);
    COMET_DUST.forEach((d, i) => {
      const q = phaethonAt(d.E, COMET.a * (1 + d.off), COMET.e, COMET.w);
      p.set([q[0], d.y, q[2]], i * 3);
    });
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    return g;
  }, []);
  if (o <= 0) return null;
  return (
    <points geometry={geo}>
      <pointsMaterial size={2.2} sizeAttenuation={false} color="#bfe0ff" transparent opacity={0.6 * o} depthWrite={false} blending={THREE.AdditiveBlending} />
    </points>
  );
};
export const cometAt = (M01: number) => phaethonAt(eccentric(M01, COMET.e), COMET.a, COMET.e, COMET.w);
export const COMET_CROSS_E = Math.acos((1 - 1 / COMET.a) / COMET.e);
export const COMET_CROSS = phaethonAt(COMET_CROSS_E, COMET.a, COMET.e, COMET.w);

const Sun: React.FC<{ s?: number }> = ({ s = 1 }) => (
  <>
    <mesh scale={6 * s}>
      <sphereGeometry args={[1, 48, 32]} />
      <meshBasicMaterial color="#fff4d6" />
    </mesh>
    <Glow p={[0, 0, 0]} s={70 * s} color="#ffb347" o={0.9} />
    <Glow p={[0, 0, 0]} s={28 * s} color="#fff1c4" o={1} />
  </>
);

const Planet: React.FC<{ p: V3; size: number; color: string }> = ({ p, size, color }) => (
  <group position={p}>
    <mesh scale={size}>
      <sphereGeometry args={[1, 32, 24]} />
      <meshStandardMaterial color={color} roughness={0.8} emissive={color} emissiveIntensity={0.25} />
    </mesh>
    <Glow p={[0, 0, 0]} s={size * 5} color={color} o={0.35} />
  </group>
);

export const planetAt = (name: keyof typeof PLANETS, years: number, phase = 0): V3 => {
  const pl = PLANETS[name];
  const a = phase + (years / pl.period) * Math.PI * 2;
  return [Math.cos(a) * pl.r * AU, 0, Math.sin(a) * pl.r * AU];
};

export const SpaceScene: React.FC<{
  W: number;
  H: number;
  pos: V3;
  look: V3;
  fov?: number;
  /** 0-1 draw-on of each orbit line */
  inner?: number;
  earthOrbit?: number;
  phOrbit?: number;
  /** Phaethon's place: eccentric anomaly; null hides it */
  phE?: number | null;
  stream?: number;
  comet?: number;
  /** comet position on its orbit, 0-1 mean anomaly; null hides the nucleus */
  cometM?: number | null;
  earth?: V3 | null;
  mercury?: V3 | null;
  venus?: V3 | null;
  /** sparkle where Earth meets the dust, 0-1 */
  hit?: number;
  ghost?: number;
}> = ({ W, H, pos, look, fov = 40, inner = 1, earthOrbit = 1, phOrbit = 0, phE = null, stream = 0, comet = 0, cometM = null, earth = null, mercury = null, venus = null, hit = 0, ghost = 0 }) => {
  const rings = useMemo(
    () => ({ me: circle(PLANETS.mercury.r * AU), ve: circle(PLANETS.venus.r * AU), ea: circle(AU), ph: ellipse(PH.a, PH.e, PH.w), co: ellipse(COMET.a, COMET.e, COMET.w), ghost: ellipse(PH.a * 1.12, PH.e * 0.97, PH.w + 0.05) }),
    [],
  );
  const ph = phE === null ? null : phaethonAt(phE);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, #141b33 0%, #070a14 70%)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <ambientLight intensity={0.25} />
      <pointLight position={[0, 0, 0]} intensity={4} decay={0} />
      <StarField />
      <Sun />
      {inner > 0 ? <Ring pts={rings.me} color="#cfc7bb" o={0.55 * Math.min(1, inner * 3)} k={inner} /> : null}
      {inner > 0 ? <Ring pts={rings.ve} color="#e6d3a8" o={0.45 * Math.min(1, inner * 3)} k={inner} /> : null}
      {earthOrbit > 0 ? <Ring pts={rings.ea} color="#7fb2ff" o={0.75} k={earthOrbit} /> : null}
      {phOrbit > 0 ? <Ring pts={rings.ph} color="#F9D23C" o={0.95} k={phOrbit} /> : null}
      {ghost > 0 ? <Ring pts={rings.ghost} color="#ffffff" o={0.5 * ghost} /> : null}
      {comet > 0 ? <Ring pts={rings.co} color="#9fd0ff" o={0.5 * comet} /> : null}
      <CometTrail o={comet} />
      <Stream o={stream} />
      {mercury ? <Planet p={mercury} size={PLANETS.mercury.size} color={PLANETS.mercury.color} /> : null}
      {venus ? <Planet p={venus} size={PLANETS.venus.size} color={PLANETS.venus.color} /> : null}
      {earth ? <Planet p={earth} size={PLANETS.earth.size} color={PLANETS.earth.color} /> : null}
      {earth && hit > 0 ? <Glow p={earth} s={12 + 30 * hit} color="#fff2b0" o={hit} /> : null}
      {ph ? (
        <group position={ph}>
          <mesh scale={1.6}>
            <icosahedronGeometry args={[1, 3]} />
            <meshStandardMaterial color="#9a8f84" roughness={1} />
          </mesh>
          <Glow p={[0, 0, 0]} s={10} color="#F9D23C" o={0.8} />
        </group>
      ) : null}
      {cometM !== null && comet > 0 ? (
        <group position={cometAt(cometM)}>
          <Glow p={[0, 0, 0]} s={14} color="#d8f0ff" o={0.9 * comet} />
        </group>
      ) : null}
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ Phaethon close up

// A lumpy rock: an icosphere pushed in and out by a few low-frequency waves and some craters. NASA
// describes Phaethon's radar shape as roughly spheroidal; this is an illustration, not its shape.
const rockGeometry = (seed: string, detail = 5, lump = 0.12) => {
  // Icosahedron geometry is non-indexed: merge the shared corners first, or every face is shaded flat.
  const base = new THREE.IcosahedronGeometry(1, detail);
  base.deleteAttribute("normal");
  base.deleteAttribute("uv");
  const g = mergeVertices(base);
  const p = g.attributes.position as THREE.BufferAttribute;
  const waves = Array.from({ length: 7 }, (_, i) => ({
    d: new THREE.Vector3(random(`${seed}-wx${i}`) - 0.5, random(`${seed}-wy${i}`) - 0.5, random(`${seed}-wz${i}`) - 0.5).normalize(),
    f: 1.2 + 3.5 * random(`${seed}-wf${i}`),
    a: (lump * (0.4 + random(`${seed}-wa${i}`))) / (1 + i * 0.4),
    ph: random(`${seed}-wp${i}`) * 6.28,
  }));
  const craters = Array.from({ length: detail >= 6 ? 150 : 22 }, (_, i) => ({
    c: new THREE.Vector3(random(`${seed}-cx${i}`) - 0.5, random(`${seed}-cy${i}`) - 0.5, random(`${seed}-cz${i}`) - 0.5).normalize(),
    r: 0.05 + 0.26 * Math.pow(random(`${seed}-cr${i}`), 2.2),
  }));
  const fine = Array.from({ length: 16 }, (_, i) => ({
    d: new THREE.Vector3(random(`${seed}-fx${i}`) - 0.5, random(`${seed}-fy${i}`) - 0.5, random(`${seed}-fz${i}`) - 0.5).normalize(),
    f: 14 + 30 * random(`${seed}-ff${i}`),
    a: 0.004 + 0.007 * random(`${seed}-fa${i}`),
    ph: random(`${seed}-fp${i}`) * 6.28,
  }));
  const boulders = Array.from({ length: detail >= 6 ? 260 : 0 }, (_, i) => ({
    c: new THREE.Vector3(random(`${seed}-bx${i}`) - 0.5, random(`${seed}-by${i}`) - 0.5, random(`${seed}-bz${i}`) - 0.5).normalize(),
    r: 0.015 + 0.04 * Math.pow(random(`${seed}-br${i}`), 2),
  }));
  const v = new THREE.Vector3();
  const cols = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    let h = 1;
    let pit = 0;
    for (const w of waves) h += w.a * Math.sin(v.dot(w.d) * w.f * 3 + w.ph);
    for (const c of craters) {
      const d = v.distanceTo(c.c) / c.r;
      if (d < 1.3) { h += d < 1 ? -0.55 * c.r * (1 - d * d) + 0.16 * c.r * d ** 6 : 0.16 * c.r * (1 - (d - 1) / 0.3); if (d < 0.8) pit += 0.12; }
    }
    // Fine relief: many small ridges and pits so the surface catches the light like rock, not clay.
    for (const w of fine) h += w.a * Math.sin(v.dot(w.d) * w.f + w.ph);
    let rough = -pit;
    for (const b of boulders) {
      const d = v.distanceTo(b.c) / b.r;
      if (d < 1) { const bump = Math.sqrt(1 - d * d) * b.r * 0.9; h += bump; rough += bump * 6; }
    }
    h += (random(`${seed}-n${i}`) - 0.5) * 0.006;
    // A slight equatorial bulge, illustrative only (radar shows a roughly round body).
    h *= 1 + 0.07 * (1 - Math.abs(v.y)) ** 2;
    p.setXYZ(i, v.x * h, v.y * h * 0.9, v.z * h);
    // Mottled albedo: darker in hollows, a little lighter on rims, never two-tone.
    const m = 0.74 + 0.18 * Math.sin(v.x * 9 + v.y * 5) * Math.cos(v.z * 7 - v.y * 3) + 0.08 * Math.sin(v.x * 31 + v.z * 23) + (h - 1) * 1.6 + rough;
    cols[i * 3] = cols[i * 3 + 1] = cols[i * 3 + 2] = Math.max(0.45, Math.min(1.15, m));
  }
  g.setAttribute("color", new THREE.BufferAttribute(cols, 3));
  g.computeVertexNormals();
  return g;
};

// Glowing cracks: short random walks over the surface, drawn as thin tubes that light up with heat.
const crackCurves = (seed: string, n: number) =>
  Array.from({ length: n }, (_, i) => {
    const pts: THREE.Vector3[] = [];
    const v = new THREE.Vector3(random(`${seed}-k${i}x`) - 0.3, random(`${seed}-k${i}y`) - 0.5, random(`${seed}-k${i}z`) - 0.5).normalize();
    const dir = new THREE.Vector3(random(`${seed}-k${i}a`) - 0.5, random(`${seed}-k${i}b`) - 0.5, random(`${seed}-k${i}c`) - 0.5).normalize();
    for (let s = 0; s < 9; s++) {
      pts.push(v.clone().multiplyScalar(1.02));
      dir.add(new THREE.Vector3(random(`${seed}-k${i}-${s}a`) - 0.5, random(`${seed}-k${i}-${s}b`) - 0.5, random(`${seed}-k${i}-${s}c`) - 0.5).multiplyScalar(0.9)).normalize();
      v.add(dir.clone().multiplyScalar(0.09)).normalize();
    }
    return new THREE.CatmullRomCurve3(pts);
  });

const SPRAY = Array.from({ length: 700 }, (_, i) => ({
  a: random(`gm-pa-${i}`),
  b: random(`gm-pb-${i}`),
  c: random(`gm-pc-${i}`),
  sp: 0.4 + random(`gm-ps-${i}`),
  ph: random(`gm-pp-${i}`),
}));

/** Particles leaving the rock and blown away from the Sun (the Sun is towards +x). */
const Tail: React.FC<{ t: number; amount: number; color: string; length?: number }> = ({ t, amount, color, length = 14 }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1, 0), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    SPRAY.forEach((s, i) => {
      const life = ((t * 0.18 * s.sp + s.ph) % 1 + 1) % 1; // 0..1, looping
      const out = new THREE.Vector3(0.3 + s.a * 0.7, (s.b - 0.5) * 1.6, (s.c - 0.5) * 1.6).normalize();
      const start = out.clone().multiplyScalar(1.3);
      const pos = start.add(out.multiplyScalar(life * 1.2)).add(new THREE.Vector3(-life * life * length, 0, 0));
      const k = sat(amount * 1.4 - s.ph * 0.4) * (1 - life);
      const sc = 0.012 + 0.022 * life * s.sp;
      m.compose(pos, q, new THREE.Vector3(sc * k, sc * k, sc * k));
      ref.current?.setMatrixAt(i, m);
    });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [t, amount, length]);
  if (amount <= 0) return null;
  return (
    <instancedMesh ref={ref} args={[geo, undefined, SPRAY.length]} frustumCulled={false}>
      <meshBasicMaterial color={color} transparent opacity={0.6} depthWrite={false} blending={THREE.AdditiveBlending} />
    </instancedMesh>
  );
};

/** A faint haze along the dust tail, so it reads as a stream rather than separate grains. */
const DustHaze: React.FC<{ amount: number }> = ({ amount }) => {
  if (amount <= 0) return null;
  return (
    <>
      {Array.from({ length: 9 }, (_, i) => {
        const u = i / 8;
        return <Glow key={i} p={[-1.4 - u * 9, 0.1 * Math.sin(i), 0]} s={1.6 + u * 4} color="#cfc6b8" o={(1 - u) * 0.16 * amount} />;
      })}
    </>
  );
};

/** A broad soft tail of glowing gas (sodium): a row of additive sprites trailing away from the Sun. */
const GasTail: React.FC<{ k: number; t: number }> = ({ k, t }) => {
  if (k <= 0) return null;
  return (
    <>
      {Array.from({ length: 26 }, (_, i) => {
        const u = i / 25;
        const wob = Math.sin(t * 1.3 + i * 0.7) * 0.15 * u;
        return <Glow key={i} p={[-1.2 - u * 16 * k, wob, wob * 0.6]} s={1.8 + u * 6} color="#ffb030" o={(1 - u) * 0.55 * k} />;
      })}
    </>
  );
};

const PIECES = [
  { seed: "gm-p0", s: 1, dir: [0, 0, 0] as V3 },
  { seed: "gm-p1", s: 0.42, dir: [-0.9, 0.35, 0.5] as V3 },
  { seed: "gm-p2", s: 0.3, dir: [0.4, -0.5, 1] as V3 },
  { seed: "gm-p3", s: 0.2, dir: [-0.2, 0.8, -0.9] as V3 },
];
const DEBRIS = Array.from({ length: 900 }, (_, i) => ({
  d: new THREE.Vector3(random(`gm-bx-${i}`) - 0.5, random(`gm-by-${i}`) - 0.5, random(`gm-bz-${i}`) - 0.5).normalize(),
  sp: 0.3 + 1.7 * random(`gm-bs-${i}`),
  s: 0.006 + 0.028 * Math.pow(random(`gm-bk-${i}`), 2),
  rx: random(`gm-br-${i}`) * 6.28,
}));
const Debris: React.FC<{ k: number }> = ({ k }) => {
  const ref = useRef<THREE.InstancedMesh>(null);
  const geo = useMemo(() => rockGeometry("gm-deb", 2, 0.22), []);
  useLayoutEffect(() => {
    const m = new THREE.Matrix4();
    const q = new THREE.Quaternion();
    DEBRIS.forEach((d, i) => {
      q.setFromEuler(new THREE.Euler(d.rx, d.rx * 1.7 + k * 4, d.rx * 0.6));
      const r = 1 + d.sp * k * 3.2;
      const sc = d.s * (1 - 0.4 * k);
      m.compose(d.d.clone().multiplyScalar(r), q, new THREE.Vector3(sc, sc, sc));
      ref.current?.setMatrixAt(i, m);
    });
    if (ref.current) ref.current.instanceMatrix.needsUpdate = true;
  }, [k]);
  if (k <= 0) return null;
  return (
    <instancedMesh ref={ref} args={[geo, undefined, DEBRIS.length]} frustumCulled={false}>
      <meshStandardMaterial color="#8f877e" vertexColors roughness={1} />
    </instancedMesh>
  );
};

const Probe: React.FC<{ p: V3 }> = ({ p }) => (
  <group position={p} rotation={[0.2, 0.9, 0.1]} scale={0.35}>
    <mesh>
      <boxGeometry args={[1, 1, 1.2]} />
      <meshStandardMaterial color="#d9a441" metalness={0.6} roughness={0.35} />
    </mesh>
    {[-1, 1].map((s) => (
      <mesh key={s} position={[s * 2.1, 0, 0]}>
        <boxGeometry args={[3, 0.05, 1.1]} />
        <meshStandardMaterial color="#1d2f5c" metalness={0.4} roughness={0.3} emissive="#0d1a3a" />
      </mesh>
    ))}
    <mesh position={[0, 0.75, 0]} rotation={[Math.PI, 0, 0]}>
      <coneGeometry args={[0.5, 0.35, 24, 1, true]} />
      <meshStandardMaterial color="#e8e8e8" side={THREE.DoubleSide} />
    </mesh>
  </group>
);

export const RockScene: React.FC<{
  W: number;
  H: number;
  /** seconds, drives the spin and the particles */
  t: number;
  pos?: V3;
  look?: V3;
  fov?: number;
  /** 0-1 glow from the heat */
  heat?: number;
  /** 0-1 glowing cracks */
  cracks?: number;
  /** 0-1 grey dust leaving the rock */
  dust?: number;
  /** 0-1 broad yellow sodium glow */
  sodium?: number;
  /** 0-1 the parent body breaks into pieces */
  breakup?: number;
  /** probe position, or null */
  probe?: V3 | null;
  sun?: number;
  /** where the Sun sits; put it behind the rock for a rim-lit, glaring shot */
  sunAt?: V3;
}> = ({ W, H, t, pos = [0, 0.6, 5.2], look = [0, 0, 0], fov = 40, heat = 0, cracks = 0, dust = 0, sodium = 0, breakup = 0, probe = null, sun = 1, sunAt = [60, 8, 10] }) => {
  const geos = useMemo(() => PIECES.map((pc) => rockGeometry(pc.seed, 6, 0.06)), []);
  const curves = useMemo(() => crackCurves("gm-ck", 9), []);
  const tubes = useMemo(() => curves.map((c) => new THREE.TubeGeometry(c, 24, 0.012, 5, false)), [curves]);
  const spin = t * 0.25;
  const hot = new THREE.Color("#1a0804").lerp(new THREE.Color("#c2300c"), heat);
  const together = breakup <= 0;
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 80% 40%, #2a2030 0%, #0a0c16 55%, #05060c 100%)" }}>
      <Rig pos={pos} look={look} fov={fov} far={8000} />
      <StarField r={3000} />
      <ambientLight intensity={0.05} />
      <directionalLight position={sunAt} intensity={3.4 * sun * (1 - 0.5 * heat)} color="#fff3dc" />
      {/* Heat shows on the sunward face only: an orange-red wash from the Sun's side. */}
      {heat > 0 ? <directionalLight position={sunAt} intensity={4.5 * heat} color="#ff5a1c" /> : null}
      <directionalLight position={[-sunAt[0], 4, -sunAt[2]]} intensity={0.18} color="#8aa0d8" />
      <directionalLight position={[-6, -2, -4]} intensity={0.25} color="#5a78c8" />
      {sun > 0 ? (
        <>
          <Glow p={sunAt} s={120} color="#ff9a3c" o={0.22 * sun} />
          <Glow p={sunAt} s={70} color="#ffcf6b" o={0.9 * sun} />
          <Glow p={sunAt} s={24} color="#ffffff" o={sun} />
        </>
      ) : null}
      {PIECES.map((pc, i) => {
        if (together && i > 0) return null;
        const k = breakup;
        const off: V3 = i === 0 ? [0, 0, 0] : [pc.dir[0] * k * 3.2, pc.dir[1] * k * 3.2, pc.dir[2] * k * 3.2];
        const s = together ? 1.25 : i === 0 ? 1.25 - 0.45 * sat(k * 3) : pc.s * Math.min(1, k * 4);
        return (
          <group key={i} position={off} rotation={[0.3 + spin * (i + 1) * 0.6, spin * (1 + i * 0.3), 0.1 * i]} scale={s}>
            <mesh geometry={geos[i]}>
              <meshStandardMaterial color="#7d756d" vertexColors roughness={0.95} metalness={0} emissive={hot} emissiveIntensity={0.06 * heat} />
            </mesh>
            {i === 0 && cracks > 0
              ? tubes.map((tb, j) => (
                  <mesh key={j} geometry={tb}>
                    <meshBasicMaterial color="#ffb24a" transparent opacity={sat(cracks * 1.5 - j * 0.06)} />
                  </mesh>
                ))
              : null}
          </group>
        );
      })}
      {heat > 0 ? <Glow p={[0.4, 0, 0]} s={4.2} color="#ff7a2a" o={0.55 * heat} /> : null}
      <DustHaze amount={dust} />
      <Tail t={t} amount={dust} color="#d8d2c8" />
      <GasTail k={sodium} t={t} />
      <Debris k={breakup} />
      {breakup > 0 ? <Glow p={[0, 0, 0]} s={3 + 10 * breakup} color="#ffe2b0" o={0.6 * (1 - breakup)} /> : null}
      {probe ? <Probe p={probe} /> : null}
    </ThreeCanvas>
  );
};

// ---------------------------------------------------------------- Earth at night, meteors arriving

const useTex = (file: string) => {
  const [tex, setTex] = useState<THREE.Texture | null>(null);
  const [handle] = useState(() => delayRender(`texture ${file}`));
  useEffect(() => {
    new THREE.TextureLoader().load(staticFile(file), (t) => {
      t.colorSpace = THREE.SRGBColorSpace;
      t.anisotropy = 8;
      setTex(t);
      continueRender(handle);
    });
  }, [file, handle]);
  return tex;
};

const ATMO_VERT = `varying vec3 vN; varying vec3 vV;
void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`;
const ATMO_FRAG = `uniform vec3 c; uniform float k; varying vec3 vN; varying vec3 vV;
void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 3.2); gl_FragColor = vec4(c * f * k, f * k); }`;

/** Meteors seen from orbit: parallel streaks (they share one radiant) that light up as they hit the air. */
const EARTH_R = 100;
const METEORS = Array.from({ length: 140 }, (_, i) => ({
  lon: -112 + 50 * random(`gm-ml-${i}`),
  lat: 22 + 34 * random(`gm-mt-${i}`),
  t0: random(`gm-m0-${i}`) * 9,
  dur: 0.5 + 0.6 * random(`gm-md-${i}`),
  b: 0.5 + 0.5 * random(`gm-mb-${i}`),
}));
const surf = (lon: number, lat: number, r: number): THREE.Vector3 => {
  const la = (lat * Math.PI) / 180, lo = (lon * Math.PI) / 180;
  return new THREE.Vector3(r * Math.cos(la) * Math.sin(lo), r * Math.sin(la), r * Math.cos(la) * Math.cos(lo));
};

export const NightEarth: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; rate?: number; spin?: number }> = ({ W, H, t, pos, look, fov = 40, rate = 1, spin = 0 }) => {
  const tex = useTex("img/geminids/black-marble-2016.jpg");
  const atmo = useMemo(() => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#5aa0ff") }, k: { value: 1.25 } }, transparent: true, blending: THREE.AdditiveBlending, side: THREE.BackSide, depthWrite: false }), []);
  const rim = useMemo(() => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#3f7fe0") }, k: { value: 0.55 } }, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }), []);
  // All streaks travel along one direction, as a shower's meteors do.
  const dir = new THREE.Vector3(-0.55, -0.62, -0.56).normalize();
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#000" }}>
      <Rig pos={pos} look={look} fov={fov} far={20000} />
      <StarField r={6000} />
      {/* Texture longitude 0 sits at u = 0.5; rotate so lon 0 faces +z. */}
      <group rotation={[0, -Math.PI / 2 + spin, 0]}>
        <mesh>
          <sphereGeometry args={[EARTH_R, 160, 120]} />
          {tex ? <meshBasicMaterial map={tex} color="#d8dcff" /> : <meshBasicMaterial color="#000" />}
        </mesh>
      </group>
      <mesh material={rim}>
        <sphereGeometry args={[EARTH_R * 1.002, 96, 72]} />
      </mesh>
      <mesh material={atmo}>
        <sphereGeometry args={[EARTH_R * 1.035, 96, 72]} />
      </mesh>
      {METEORS.map((m, i) => {
        const tt = ((t * rate - m.t0) % 9 + 9) % 9;
        const u = tt / m.dur;
        if (u < 0 || u > 1) return null;
        const head = surf(m.lon, m.lat, EARTH_R * 1.012).add(dir.clone().multiplyScalar(-4 * (1 - u)));
        const len = 3 + 5 * Math.min(1, u * 2);
        const o = m.b * Math.sin(Math.PI * u);
        const tail = head.clone().add(dir.clone().multiplyScalar(-len));
        const mid = head.clone().add(tail).multiplyScalar(0.5);
        const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir);
        return (
          <group key={i}>
            <mesh position={[mid.x, mid.y, mid.z]} quaternion={q}>
              <cylinderGeometry args={[0.16, 0.02, len, 6, 1, true]} />
              <meshBasicMaterial color="#fff2c8" transparent opacity={o} blending={THREE.AdditiveBlending} depthWrite={false} />
            </mesh>
            <Glow p={[head.x, head.y, head.z]} s={2.6 * m.b} color="#fff6dc" o={o} />
            <Glow p={[head.x, head.y, head.z]} s={7 * m.b} color="#9fd4ff" o={0.35 * o} />
          </group>
        );
      })}
    </ThreeCanvas>
  );
};
export const earthSurf = surf;
