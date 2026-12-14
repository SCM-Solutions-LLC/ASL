import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { continueRender, delayRender, random, staticFile } from "remotion";
import * as THREE from "three";
import { mergeVertices } from "three/examples/jsm/utils/BufferGeometryUtils.js";

// 3D illustrations for "The dinosaurs died in spring". Four worlds:
//  - Earth: today's daylit Earth (NASA Blue Marble, today's coastlines: the 66-million-year-old
//    map was different, said on screen), lit for northern spring, with the asteroid coming in over
//    the Yucatán and the impact flash, and the Tanis-to-crater arc.
//  - River: the Tanis river minutes after the impact (D22): a surge of water running upstream while
//    glass beads fall from a glowing sky. Terrain, trees and lighting are invented.
//  - Bone: a slice of fish bone as a disc with annual growth bands, the thin winter lines between
//    them, and a last band that has only just begun (D22 Fig. 2-3, drawn, not traced).
//  - Ground: a spring nest of eggs in the north and a mammal curled in a burrow in the south,
//    illustrating D22's suggestions; both are drawn, not reconstructions of real finds.
// Everything is a pure function of its props, so renders are deterministic.

export type V3 = [number, number, number];
const sat = (x: number) => Math.max(0, Math.min(1, x));
const R = (s: string) => random(`ds-${s}`);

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

const Glow: React.FC<{ p: V3; s: number; color: string; o?: number; top?: boolean }> = ({ p, s, color, o = 1, top = false }) => (
  <sprite position={p} scale={[s, s, s]} renderOrder={top ? 10 : 0}>
    <spriteMaterial map={glowTexture()} color={color} transparent opacity={o} depthWrite={false} depthTest={!top} blending={THREE.AdditiveBlending} />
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
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.1, 20000);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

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

const STAR_N = 2400;
const StarField: React.FC<{ r?: number }> = ({ r = 2500 }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const p = new Float32Array(STAR_N * 3);
    const c = new Float32Array(STAR_N * 3);
    for (let i = 0; i < STAR_N; i++) {
      const u = R(`su-${i}`) * 2 - 1;
      const a = R(`sa-${i}`) * Math.PI * 2;
      const s = Math.sqrt(1 - u * u);
      p.set([Math.cos(a) * s * r, u * r, Math.sin(a) * s * r], i * 3);
      const b = 0.3 + 0.6 * Math.pow(R(`sb-${i}`), 3);
      c.set([b, b * 0.95, b * 1.05], i * 3);
    }
    g.setAttribute("position", new THREE.BufferAttribute(p, 3));
    g.setAttribute("color", new THREE.BufferAttribute(c, 3));
    return g;
  }, [r]);
  return (
    <points geometry={geo}>
      <pointsMaterial size={2} sizeAttenuation={false} vertexColors transparent opacity={0.9} depthWrite={false} />
    </points>
  );
};

/** A lumpy rock: icosahedron merged (so it shades smooth), then displaced by waves and pits. */
const rockGeometry = (seed: string, detail = 5, lump = 0.14) => {
  const base = new THREE.IcosahedronGeometry(1, detail);
  base.deleteAttribute("normal");
  base.deleteAttribute("uv");
  const g = mergeVertices(base);
  const p = g.attributes.position as THREE.BufferAttribute;
  const waves = Array.from({ length: 7 }, (_, i) => ({
    d: new THREE.Vector3(R(`${seed}-wx${i}`) - 0.5, R(`${seed}-wy${i}`) - 0.5, R(`${seed}-wz${i}`) - 0.5).normalize(),
    f: 1.2 + 3.5 * R(`${seed}-wf${i}`),
    a: (lump * (0.4 + R(`${seed}-wa${i}`))) / (1 + i * 0.4),
    ph: R(`${seed}-wp${i}`) * 6.28,
  }));
  const pits = Array.from({ length: 40 }, (_, i) => ({
    c: new THREE.Vector3(R(`${seed}-cx${i}`) - 0.5, R(`${seed}-cy${i}`) - 0.5, R(`${seed}-cz${i}`) - 0.5).normalize(),
    r: 0.05 + 0.22 * Math.pow(R(`${seed}-cr${i}`), 2.2),
  }));
  const v = new THREE.Vector3();
  const cols = new Float32Array(p.count * 3);
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    let h = 1;
    for (const w of waves) h += w.a * Math.sin(v.dot(w.d) * w.f * 3 + w.ph);
    for (const c of pits) {
      const d = v.distanceTo(c.c) / c.r;
      if (d < 1) h -= 0.45 * c.r * (1 - d * d);
    }
    h += 0.012 * Math.sin(v.x * 40 + v.y * 23) * Math.sin(v.z * 31);
    p.setXYZ(i, v.x * h, v.y * h, v.z * h);
    const b = 0.55 + 0.25 * R(`${seed}-col${i % 97}`) + (h - 1) * 0.8;
    cols.set([b * 0.95, b * 0.88, b * 0.8], i * 3);
  }
  g.setAttribute("color", new THREE.BufferAttribute(cols, 3));
  g.computeVertexNormals();
  return g;
};

// ------------------------------------------------------------------ Earth (today's map)

export const EARTH_R = 100;
/** A point on the globe (lon, lat in degrees) at radius r, in the globe's own frame. */
export const surf = (lon: number, lat: number, r: number = EARTH_R): THREE.Vector3 => {
  const la = (lat * Math.PI) / 180,
    lo = (lon * Math.PI) / 180;
  return new THREE.Vector3(r * Math.cos(la) * Math.sin(lo), r * Math.sin(la), r * Math.cos(la) * Math.cos(lo));
};
export const surfV = (lon: number, lat: number, r: number = EARTH_R): V3 => surf(lon, lat, r).toArray() as V3;

// Chicxulub crater centre (about 21.3 N, 89.5 W) and Tanis (south-western North Dakota; the exact
// site is unpublished, so a point near 46 N, 103.5 W stands in for it).
export const CRATER = { lon: -89.5, lat: 21.3 };
export const TANIS = { lon: -103.5, lat: 46.0 };

const ATMO_VERT = `varying vec3 vN; varying vec3 vV;
void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`;
const ATMO_FRAG = `uniform vec3 c; uniform float k; varying vec3 vN; varying vec3 vV;
void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 3.0); gl_FragColor = vec4(c * f * k, f * k); }`;

/** Great-circle arc between two points, lifted a little off the ground. */
const arcPoints = (a: { lon: number; lat: number }, b: { lon: number; lat: number }, n = 80, lift = 6): THREE.Vector3[] => {
  const A = surf(a.lon, a.lat, 1),
    B = surf(b.lon, b.lat, 1);
  const om = A.angleTo(B);
  return Array.from({ length: n + 1 }, (_, i) => {
    const t = i / n;
    const v = A.clone()
      .multiplyScalar(Math.sin((1 - t) * om))
      .add(B.clone().multiplyScalar(Math.sin(t * om)))
      .divideScalar(Math.sin(om));
    return v.normalize().multiplyScalar(EARTH_R + 0.6 + lift * Math.sin(Math.PI * t));
  });
};

const Arc: React.FC<{ k: number }> = ({ k }) => {
  const obj = useMemo(() => {
    const pts = arcPoints(TANIS, CRATER);
    const n = Math.max(2, Math.floor(pts.length * sat(k)));
    const geo = new THREE.BufferGeometry().setFromPoints(pts.slice(0, n));
    return new THREE.Line(geo, new THREE.LineBasicMaterial({ color: "#F9D23C", transparent: true, opacity: 0.95, depthWrite: false }));
  }, [k]);
  if (k <= 0) return null;
  return <primitive object={obj} />;
};

const Pin: React.FC<{ at: { lon: number; lat: number }; color: string; o: number; s?: number }> = ({ at, color, o, s = 1 }) => {
  if (o <= 0) return null;
  const p = surfV(at.lon, at.lat, EARTH_R + 0.8);
  return (
    <>
      <Glow p={p} s={7 * s} color={color} o={0.55 * o} />
      <Glow p={p} s={2.6 * s} color="#ffffff" o={o} />
    </>
  );
};

/**
 * Today's Earth in daylight. `sunLon`/`sunDecl` place the Sun overhead (decl > 0: northern spring
 * and summer). `asteroid` 0-1 brings the impactor in over the Yucatán; `flash` 0-1 the impact.
 */
export const DayEarth: React.FC<{
  W: number;
  H: number;
  t: number;
  pos: V3;
  look: V3;
  fov?: number;
  sunLon?: number;
  sunDecl?: number;
  asteroid?: number;
  flash?: number;
  arc?: number;
  pins?: number;
  /** a soft orange glow over the crater region after the impact */
  burn?: number;
  stars?: boolean;
}> = ({ W, H, t, pos, look, fov = 40, sunLon = -60, sunDecl = 12, asteroid = -1, flash = 0, arc = 0, pins = 0, burn = 0, stars = true }) => {
  const tex = useTex("img/dinosaurs-spring/earth-bluemarble-apr.jpg");
  const rock = useMemo(() => rockGeometry("imp", 4, 0.18), []);
  const atmo = useMemo(
    () => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#6fb2ff") }, k: { value: 1.3 } }, transparent: true, blending: THREE.AdditiveBlending, side: THREE.BackSide, depthWrite: false }),
    [],
  );
  const rim = useMemo(
    () => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#7ab8ff") }, k: { value: 0.7 } }, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }),
    [],
  );
  const sun = surf(sunLon, sunDecl, 1).multiplyScalar(4000);
  // The impactor arrives from the north-east at a slant (illustrative; D22 says nothing on its path).
  const ground = surf(CRATER.lon, CRATER.lat, EARTH_R);
  const up = ground.clone().normalize();
  const east = new THREE.Vector3(0, 1, 0).cross(up).normalize();
  const north = up.clone().cross(east).normalize();
  const from = up.clone().multiplyScalar(0.62).add(north.clone().multiplyScalar(0.55)).add(east.clone().multiplyScalar(-0.56)).normalize();
  const a = sat(asteroid);
  const ease = a * a * (3 - 2 * a);
  const headDist = 50 * (1 - ease);
  const head = ground.clone().add(from.clone().multiplyScalar(headDist + 1.2));
  const inAir = headDist < 14; // inside the drawn atmosphere: the plasma glow grows
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#000" }}>
      <Rig pos={pos} look={look} fov={fov} far={20000} />
      {stars ? <StarField r={9000} /> : null}
      <ambientLight intensity={0.04} />
      <directionalLight position={sun.toArray() as V3} intensity={3.0} color="#fff6e8" />
      {/* Texture longitude 0 sits at u = 0.5; rotate so lon 0 faces +z, as surf() assumes. */}
      <group rotation={[0, -Math.PI / 2, 0]}>
        <mesh>
          <sphereGeometry args={[EARTH_R, 192, 144]} />
          {tex ? <meshStandardMaterial map={tex} roughness={0.9} metalness={0} /> : <meshStandardMaterial color="#1d3b6a" />}
        </mesh>
      </group>
      <mesh material={rim}>
        <sphereGeometry args={[EARTH_R * 1.002, 96, 72]} />
      </mesh>
      <mesh material={atmo}>
        <sphereGeometry args={[EARTH_R * 1.04, 96, 72]} />
      </mesh>
      {asteroid >= 0 && a < 1 ? (
        <group>
          <mesh geometry={rock} position={head.toArray() as V3} rotation={[t * 0.9, t * 0.6, 0.3]} scale={0.7}>
            <meshStandardMaterial color="#4a4038" vertexColors roughness={0.95} emissive={new THREE.Color("#ff5a1a")} emissiveIntensity={inAir ? 0.8 : 0.05} />
          </mesh>
          {/* the plasma trail, brighter once it is in the air */}
          {Array.from({ length: 26 }, (_, i) => {
            const d = i * (inAir ? 1.4 : 0.9);
            const p = head.clone().add(from.clone().multiplyScalar(d));
            const k = 1 - i / 26;
            return <Glow key={i} p={p.toArray() as V3} s={(inAir ? 6 : 3) * (0.4 + k)} color={i < 4 ? "#fff3d0" : "#ff8a3a"} o={(inAir ? 0.85 : 0.55) * k} top={i < 3} />;
          })}
          <Glow p={head.toArray() as V3} s={inAir ? 14 : 5} color="#ffd9a0" o={inAir ? 0.95 : 0.5} />
        </group>
      ) : null}
      {flash > 0 ? (
        <>
          <Glow p={surfV(CRATER.lon, CRATER.lat, EARTH_R + 3)} s={14 + 70 * flash} color="#ffffff" o={Math.max(0, 1 - flash * 1.1)} top />
          <Glow p={surfV(CRATER.lon, CRATER.lat, EARTH_R + 3)} s={24 + 60 * flash} color="#ffb060" o={0.85 * (1 - flash * 0.6)} top />
          {/* hot debris thrown out along the ground and up: an uneven spray, not a ring */}
          {Array.from({ length: 140 }, (_, i) => {
            const ang = R(`fa${i}`) * Math.PI * 2;
            const sp = 0.35 + 0.65 * R(`fv${i}`);
            const rr = (3 + 34 * flash) * sp;
            const lift = 1.5 + 18 * flash * sp * (1 - flash * 0.6) * R(`fl${i}`);
            const p = ground
              .clone()
              .add(east.clone().multiplyScalar(Math.cos(ang) * rr))
              .add(north.clone().multiplyScalar(Math.sin(ang) * rr))
              .normalize()
              .multiplyScalar(EARTH_R + lift);
            return <Glow key={i} p={p.toArray() as V3} s={2.5 + 4 * R(`fs${i}`)} color={R(`fc${i}`) < 0.3 ? "#fff0c0" : "#ff7a2a"} o={0.85 * (1 - flash) * (0.5 + 0.5 * R(`fo${i}`))} top />;
          })}
        </>
      ) : null}
      {burn > 0 ? <Glow p={surfV(CRATER.lon, CRATER.lat, EARTH_R + 3)} s={60} color="#ff6a1a" o={0.45 * burn} /> : null}
      <Arc k={arc} />
      <Pin at={TANIS} color="#F9D23C" o={pins} />
      <Pin at={CRATER} color="#EF4B2F" o={pins} />
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ the Tanis river

// The valley runs along z. The river's centre wanders a little; banks rise either side.
const riverX = (z: number) => 10 * Math.sin(z * 0.012) + 4 * Math.sin(z * 0.031 + 1.3);
const noise2 = (x: number, z: number) => Math.sin(x * 0.07 + 1.1) * Math.sin(z * 0.05 + 0.4) + 0.5 * Math.sin(x * 0.19 + z * 0.13) + 0.25 * Math.sin(x * 0.41 - z * 0.37 + 2.0);
const groundY = (x: number, z: number) => {
  const d = Math.abs(x - riverX(z));
  const bank = d < 16 ? -3.2 + 3.2 * Math.pow(d / 16, 2) : Math.min(14, (d - 16) * 0.22) + 0;
  return bank + 1.6 * noise2(x, z) * sat(d / 20);
};
const WATER_Y = -1.2;

const TREES = Array.from({ length: 900 }, (_, i) => {
  const z = -40 + R(`tz${i}`) * 520;
  const side = R(`ts${i}`) < 0.5 ? -1 : 1;
  const x = riverX(z) + side * (21 + Math.pow(R(`tx${i}`), 0.7) * 120);
  return { x, z, y: groundY(x, z), h: 7 + 9 * R(`th${i}`), w: 0.8 + 0.5 * R(`tw${i}`), kind: R(`tk${i}`) < 0.55 ? 0 : 1, tint: R(`tt${i}`) };
});

const Terrain: React.FC = () => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(420, 620, 210, 310);
    g.rotateX(-Math.PI / 2);
    g.translate(0, 0, 220);
    const p = g.attributes.position as THREE.BufferAttribute;
    const cols = new Float32Array(p.count * 3);
    const wet = new THREE.Color("#4a3b2a"),
      grass = new THREE.Color("#3f5a2c"),
      dry = new THREE.Color("#6b6a3c"),
      c = new THREE.Color();
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        z = p.getZ(i);
      const y = groundY(x, z);
      p.setY(i, y);
      const d = Math.abs(x - riverX(z));
      c.copy(wet).lerp(grass, sat((d - 12) / 8)).lerp(dry, sat(noise2(x * 2, z * 2) * 0.5 + 0.2) * sat((d - 20) / 30));
      const j = 0.9 + 0.2 * R(`gc${i % 211}`);
      cols.set([c.r * j, c.g * j, c.b * j], i * 3);
    }
    g.setAttribute("color", new THREE.BufferAttribute(cols, 3));
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <mesh geometry={geo}>
      <meshStandardMaterial vertexColors roughness={1} metalness={0} />
    </mesh>
  );
};

const Forest: React.FC = () => {
  const conifers = useMemo(() => TREES.filter((t) => t.kind === 0), []);
  const broad = useMemo(() => TREES.filter((t) => t.kind === 1), []);
  const coneGeo = useMemo(() => new THREE.ConeGeometry(1, 1, 7, 3), []);
  const blobGeo = useMemo(() => rockGeometry("leaf", 3, 0.32), []);
  const trunkGeo = useMemo(() => new THREE.CylinderGeometry(0.12, 0.2, 1, 5), []);
  const m = new THREE.Matrix4(),
    q = new THREE.Quaternion(),
    s = new THREE.Vector3(),
    pp = new THREE.Vector3();
  const coneRef = useMemo(() => {
    const im = new THREE.InstancedMesh(coneGeo, new THREE.MeshStandardMaterial({ roughness: 1, color: "#ffffff" }), conifers.length * 2);
    conifers.forEach((t, i) => {
      // two stacked cones per tree, slightly offset, so the outline is ragged rather than a perfect cone
      for (let k = 0; k < 2; k++) {
        q.setFromEuler(new THREE.Euler((R(`cq${i}${k}`) - 0.5) * 0.12, R(`cr${i}${k}`) * 6, (R(`cs${i}${k}`) - 0.5) * 0.12));
        const hh = t.h * (k === 0 ? 0.75 : 0.5);
        s.set(t.w * (k === 0 ? 2.0 : 1.4), hh, t.w * (k === 0 ? 2.0 : 1.4));
        pp.set(t.x, t.y + t.h * 0.2 + (k === 0 ? hh / 2 : t.h * 0.42 + hh / 2), t.z);
        m.compose(pp, q, s);
        im.setMatrixAt(i * 2 + k, m);
        const c = new THREE.Color("#22381f").lerp(new THREE.Color("#3c5530"), t.tint);
        im.setColorAt(i * 2 + k, c);
      }
    });
    return im;
  }, [conifers, coneGeo]);
  const blobRef = useMemo(() => {
    const im = new THREE.InstancedMesh(blobGeo, new THREE.MeshStandardMaterial({ roughness: 1, color: "#ffffff", flatShading: false }), broad.length);
    broad.forEach((t, i) => {
      q.setFromEuler(new THREE.Euler(R(`bq${i}`) * 3, R(`br${i}`) * 6, 0));
      s.set(t.w * 3.4, t.h * 0.38, t.w * 3.2);
      pp.set(t.x, t.y + t.h * 0.62, t.z);
      m.compose(pp, q, s);
      im.setMatrixAt(i, m);
      im.setColorAt(i, new THREE.Color("#1f3519").lerp(new THREE.Color("#3e5a28"), t.tint));
    });
    return im;
  }, [broad, blobGeo]);
  const trunkRef = useMemo(() => {
    const im = new THREE.InstancedMesh(trunkGeo, new THREE.MeshStandardMaterial({ roughness: 1, color: "#3b2c20" }), TREES.length);
    TREES.forEach((t, i) => {
      s.set(t.w, t.h * 0.5, t.w);
      pp.set(t.x, t.y + t.h * 0.25, t.z);
      m.compose(pp, new THREE.Quaternion(), s);
      im.setMatrixAt(i, m);
    });
    return im;
  }, [trunkGeo]);
  return (
    <>
      <primitive object={coneRef} />
      <primitive object={blobRef} />
      <primitive object={trunkRef} />
    </>
  );
};

/** The river surface. `front` is the z of the surge's leading edge (it runs towards -z, upstream). */
const Water: React.FC<{ t: number; front: number; height: number }> = ({ t, front, height }) => {
  const geo = useMemo(() => {
    const g = new THREE.PlaneGeometry(60, 620, 60, 620);
    g.rotateX(-Math.PI / 2);
    g.translate(0, 0, 220);
    g.setAttribute("color", new THREE.BufferAttribute(new Float32Array(g.attributes.position.count * 3), 3));
    return g;
  }, []);
  const p = geo.attributes.position as THREE.BufferAttribute;
  const col = geo.attributes.color as THREE.BufferAttribute;
  const deep = new THREE.Color("#2b3a3a"),
    mud = new THREE.Color("#6a5638"),
    foam = new THREE.Color("#e8e2d0"),
    c = new THREE.Color();
  for (let i = 0; i < p.count; i++) {
    const u = (i % 61) / 60 - 0.5;
    const z = p.getZ(i);
    const x = riverX(z) + u * 60;
    p.setX(i, x);
    const behind = z - front; // > 0: already flooded
    const crest = Math.exp(-Math.pow((behind - 2) / 5, 2));
    const raised = behind > 0 ? height * (0.75 + 0.25 * Math.exp(-behind / 40)) : 0;
    const chop = 0.05 * Math.sin(z * 0.9 - t * 4 + u * 17) + 0.04 * Math.sin(z * 1.7 + t * 3 + u * 29) + (behind > 0 ? 0.08 * Math.sin(z * 1.1 - t * 6 + u * 23) : 0);
    p.setY(i, WATER_Y + raised + height * 0.45 * crest + chop);
    c.copy(deep).lerp(mud, behind > 0 ? 0.8 : 0.15).lerp(foam, sat(crest * 1.3 + (behind > 0 ? 0.25 * Math.max(0, Math.sin(z * 0.9 + t * 6 + u * 13)) * Math.exp(-behind / 30) : 0)));
    col.setXYZ(i, c.r, c.g, c.b);
  }
  p.needsUpdate = true;
  col.needsUpdate = true;
  geo.computeVertexNormals();
  return (
    <mesh geometry={geo}>
      <meshStandardMaterial vertexColors roughness={0.85} metalness={0} />
    </mesh>
  );
};

/** Glass beads falling: small glowing points with short hot trails, each on its own loop. */
const BEAD_N = 1500;
const BEADS = Array.from({ length: BEAD_N }, (_, i) => ({ x: (R(`bx${i}`) - 0.5) * 160, z: R(`bz${i}`) * 260, t0: R(`bt${i}`) * 4, s: 0.5 + 0.9 * R(`bs${i}`) }));
const Beads: React.FC<{ t: number; k: number; cx: number; cz: number }> = ({ t, k, cx, cz }) => {
  const pts = useMemo(() => new THREE.BufferGeometry(), []);
  const lines = useMemo(() => new THREE.BufferGeometry(), []);
  if (k <= 0) return null;
  const n = Math.floor(BEAD_N * sat(k));
  const p = new Float32Array(n * 3);
  const l = new Float32Array(n * 6);
  for (let i = 0; i < n; i++) {
    const b = BEADS[i];
    const u = ((((t - b.t0) / 4) % 1) + 1) % 1; // 4 s fall from 70 m
    const y = 70 - 74 * u;
    const x = cx + b.x + 14 * u;
    const z = cz + b.z;
    p.set([x, y, z], i * 3);
    l.set([x, y, z, x - 1.6 * b.s, y + 3.2 * b.s, z], i * 6);
  }
  pts.setAttribute("position", new THREE.BufferAttribute(p, 3));
  lines.setAttribute("position", new THREE.BufferAttribute(l, 3));
  return (
    <>
      <points geometry={pts}>
        <pointsMaterial map={glowTexture()} size={1.6} sizeAttenuation color="#ffd890" transparent opacity={0.95} blending={THREE.AdditiveBlending} depthWrite={false} />
      </points>
      <lineSegments geometry={lines}>
        <lineBasicMaterial color="#ff8a3a" transparent opacity={0.45} blending={THREE.AdditiveBlending} depthWrite={false} />
      </lineSegments>
    </>
  );
};

/** Debris coming back into the air high overhead: long glowing streaks across the sky. */
const STREAKS = Array.from({ length: 40 }, (_, i) => ({ x: (R(`kx${i}`) - 0.5) * 900, z: 300 + R(`kz${i}`) * 500, y: 160 + R(`ky${i}`) * 200, t0: R(`kt${i}`) * 3, len: 30 + 60 * R(`kl${i}`) }));
const SkyStreaks: React.FC<{ t: number; k: number }> = ({ t, k }) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  if (k <= 0) return null;
  const l = new Float32Array(STREAKS.length * 6);
  STREAKS.forEach((s, i) => {
    const u = ((((t - s.t0) / 3) % 1) + 1) % 1;
    const x = s.x + 120 * u,
      y = s.y - 90 * u;
    l.set([x, y, s.z, x - s.len * 0.8, y + s.len * 0.6, s.z], i * 6);
  });
  geo.setAttribute("position", new THREE.BufferAttribute(l, 3));
  return (
    <lineSegments geometry={geo}>
      <lineBasicMaterial color="#ffc070" transparent opacity={0.8 * k} blending={THREE.AdditiveBlending} depthWrite={false} />
    </lineSegments>
  );
};

/** Spray thrown up at the surge's leading edge. */
const SPRAY_N = 700;
const SPRAY = Array.from({ length: SPRAY_N }, (_, i) => ({ u: R(`pu${i}`) - 0.5, t0: R(`pt${i}`), h: R(`ph${i}`) }));
const Spray: React.FC<{ t: number; front: number; height: number }> = ({ t, front, height }) => {
  const geo = useMemo(() => new THREE.BufferGeometry(), []);
  const p = new Float32Array(SPRAY_N * 3);
  SPRAY.forEach((s, i) => {
    const ph = (((t * 1.6 + s.t0) % 1) + 1) % 1;
    const z = front + 1 + ph * 5;
    const x = riverX(z) + s.u * 34;
    const y = WATER_Y + height * (0.9 + 0.8 * s.h) * Math.sin(Math.PI * ph);
    p.set([x, y, z], i * 3);
  });
  geo.setAttribute("position", new THREE.BufferAttribute(p, 3));
  return (
    <points geometry={geo}>
      <pointsMaterial map={glowTexture()} size={1.3} sizeAttenuation color="#efe6d6" transparent opacity={0.75} depthWrite={false} />
    </points>
  );
};

export const RiverScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; front: number; height?: number; beads?: number; glow?: number }> = ({
  W,
  H,
  t,
  pos,
  look,
  fov = 50,
  front,
  height = 4,
  beads = 1,
  glow = 1,
}) => (
  <ThreeCanvas
    width={W}
    height={H}
    dpr={1}
    style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, #120c18 0%, #3a1c1e 30%, #9a3e1e 62%, #f0a050 82%, #f6c070 100%)` }}
    onCreated={({ scene }) => {
      scene.fog = new THREE.Fog(new THREE.Color("#a85a32"), 50, 420);
    }}
  >
    <Rig pos={pos} look={look} fov={fov} far={1200} />
    <hemisphereLight args={["#ffb27a", "#20160f", 0.55 + 0.3 * glow]} />
    <directionalLight position={[-60, 40, 400]} intensity={2.2 + 0.6 * glow} color="#ff9a52" />
    <directionalLight position={[80, 120, -60]} intensity={0.2} color="#8fa6d8" />
    <Terrain />
    <Forest />
    <Water t={t} front={front} height={height} />
    <Spray t={t} front={front} height={height} />
    <Beads t={t} k={beads} cx={pos[0]} cz={pos[2] - 10} />
    <SkyStreaks t={t} k={glow} />
  </ThreeCanvas>
);

// ------------------------------------------------------------------ the bone calendar

/** Growth bands from the centre outwards: a thick summer zone, a slow band, then a thin winter line. */
export const YEARS = 7;
const ringCanvas = (reveal: number, last: number) => {
  const S = 1024;
  const c = document.createElement("canvas");
  c.width = c.height = S;
  const g = c.getContext("2d")!;
  g.fillStyle = "#2a2018";
  g.fillRect(0, 0, S, S);
  const cx = S / 2,
    cy = S / 2;
  const r0 = 70,
    rMax = 500;
  const band = (rMax - r0) / (YEARS + 0.35);
  // a wobbly ring outline, like real growth lines
  const ring = (r: number, w: number, color: string, k: number) => {
    g.beginPath();
    for (let i = 0; i <= 200; i++) {
      const a = (i / 200) * Math.PI * 2;
      const rr = r + 6 * Math.sin(a * 3 + k) + 4 * Math.sin(a * 7 + k * 2);
      const x = cx + Math.cos(a) * rr,
        y = cy + Math.sin(a) * rr * 0.96;
      if (i === 0) g.moveTo(x, y);
      else g.lineTo(x, y);
    }
    g.lineWidth = w;
    g.strokeStyle = color;
    g.stroke();
  };
  // core
  g.fillStyle = "#d9c7a5";
  g.beginPath();
  g.arc(cx, cy, r0, 0, Math.PI * 2);
  g.fill();
  const shown = reveal * YEARS;
  for (let y = 0; y < YEARS; y++) {
    if (y >= shown) break;
    const rIn = r0 + y * band;
    // growth zone (thick, pale), drawn as many fine strokes
    for (let k = 0; k < 14; k++) ring(rIn + (k / 14) * band * 0.78, band * 0.075, `rgba(${226 - k * 2},${208 - k * 2},${170 - k * 3},1)`, y + k * 0.01);
    // slow band (annulus), darker
    ring(rIn + band * 0.86, band * 0.14, "#9c8461", y + 0.5);
    // the winter line
    ring(rIn + band * 0.95, 5, "#4a3424", y + 0.7);
  }
  // the last, unfinished band after the last winter line
  if (last > 0) {
    const rIn = r0 + YEARS * band;
    for (let k = 0; k < 4; k++) ring(rIn + 4 + (k / 4) * band * 0.3 * last, band * 0.08, "rgba(236,214,170,1)", 9 + k);
  }
  return c;
};

export const BoneDisc: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; reveal: number; last: number; light?: number }> = ({ W, H, t, pos, look, fov = 36, reveal, last, light = 1 }) => {
  const tex = useMemo(() => {
    const tx = new THREE.CanvasTexture(ringCanvas(reveal, last));
    tx.colorSpace = THREE.SRGBColorSpace;
    tx.anisotropy = 8;
    return tx;
  }, [reveal, last]);
  const side = useMemo(() => {
    const g = new THREE.CylinderGeometry(10, 10.3, 2.4, 160, 1, true);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const a = Math.atan2(p.getZ(i), p.getX(i));
      const k = 1 + 0.02 * Math.sin(a * 3) + 0.012 * Math.sin(a * 7) + 0.01 * Math.sin(a * 19 + p.getY(i));
      p.setX(i, p.getX(i) * k);
      p.setZ(i, p.getZ(i) * k);
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 40%, #2b2a33 0%, #121218 60%, #08080c 100%)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <ambientLight intensity={0.35} />
      <spotLight position={[14, 30, 12]} angle={0.6} penumbra={0.7} intensity={900 * light} color="#fff1dc" />
      <directionalLight position={[-20, 10, -10]} intensity={0.5} color="#9ab0ff" />
      <group rotation={[0, t * 0.08, 0]}>
        <mesh position={[0, 1.2, 0]} rotation={[-Math.PI / 2, 0, 0]}>
          <circleGeometry args={[10.1, 160]} />
          <meshStandardMaterial map={tex} roughness={0.7} />
        </mesh>
        <mesh geometry={side}>
          <meshStandardMaterial color="#c9b48d" roughness={0.85} />
        </mesh>
      </group>
      <mesh position={[0, -1.3, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <planeGeometry args={[200, 200]} />
        <meshStandardMaterial color="#141418" roughness={0.6} metalness={0.2} />
      </mesh>
    </ThreeCanvas>
  );
};
/** Where on the disc's top face (radius fraction 0-1, angle radians) a ring sits, for leaders. */
export const discPoint = (frac: number, ang: number, spin: number): V3 => {
  const a = ang + spin;
  return [Math.cos(a) * 10 * frac, 1.21, -Math.sin(a) * 10 * frac];
};
export const ringFrac = (year: number) => (70 + year * ((500 - 70) / (YEARS + 0.35))) / 512;

// ------------------------------------------------------------------ the ground: a nest and a burrow

const eggGeo = (() => {
  let g: THREE.BufferGeometry | null = null;
  return () => {
    if (g) return g;
    const pts: THREE.Vector2[] = [];
    for (let i = 0; i <= 24; i++) {
      const a = (i / 24) * Math.PI;
      const y = -Math.cos(a);
      const r = Math.sin(a) * (1 - 0.12 * y);
      pts.push(new THREE.Vector2(r * 0.62, y));
    }
    g = new THREE.LatheGeometry(pts, 32);
    return g;
  };
})();

/** A leaf shape with a midrib, on a transparent canvas (alpha-tested). */
const leafTexture = (() => {
  let tex: THREE.Texture | null = null;
  return () => {
    if (tex) return tex;
    const c = document.createElement("canvas");
    c.width = 128;
    c.height = 64;
    const g = c.getContext("2d")!;
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.moveTo(4, 32);
    g.quadraticCurveTo(50, -4, 124, 32);
    g.quadraticCurveTo(50, 68, 4, 32);
    g.fill();
    g.strokeStyle = "rgba(0,0,0,0.35)";
    g.lineWidth = 2;
    g.beginPath();
    g.moveTo(6, 32);
    g.lineTo(120, 32);
    g.stroke();
    for (let i = 1; i < 6; i++) {
      g.beginPath();
      g.moveTo(10 + i * 18, 32);
      g.lineTo(22 + i * 18, 16);
      g.moveTo(10 + i * 18, 32);
      g.lineTo(22 + i * 18, 48);
      g.stroke();
    }
    tex = new THREE.CanvasTexture(c);
    return tex;
  };
})();

/** Leaf litter in a box (x0..x1, z0..z1) at height y: spring green or autumn brown. */
const Litter: React.FC<{ autumn: number; box: [number, number, number, number]; y?: number; n?: number; size?: number }> = ({ autumn, box, y = 0.03, n = 1400, size = 1 }) => {
  const geo = useMemo(() => new THREE.PlaneGeometry(0.9 * size, 0.45 * size), [size]);
  const im = useMemo(() => {
    const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ map: leafTexture(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 1, color: "#ffffff" }), n);
    const mat = new THREE.Matrix4(),
      q = new THREE.Quaternion(),
      sc = new THREE.Vector3(),
      p = new THREE.Vector3();
    for (let i = 0; i < n; i++) {
      p.set(box[0] + R(`lx${i}`) * (box[1] - box[0]), y + R(`ly${i}`) * 0.06, box[2] + R(`lz${i}`) * (box[3] - box[2]));
      q.setFromEuler(new THREE.Euler(-Math.PI / 2 + (R(`lq${i}`) - 0.5) * 0.5, (R(`lw${i}`) - 0.5) * 0.4, R(`lr${i}`) * 6.28));
      const k = 0.6 + R(`ls${i}`) * 0.8;
      sc.set(k, k, k);
      mat.compose(p, q, sc);
      m.setMatrixAt(i, mat);
      const spring = new THREE.Color("#3a5e22").lerp(new THREE.Color("#7aa040"), R(`lc${i}`));
      const fall = new THREE.Color("#7a3a14").lerp(new THREE.Color("#d08a2a"), R(`lc${i}`));
      m.setColorAt(i, spring.lerp(fall, autumn));
    }
    return m;
  }, [geo, autumn, box, y, n]);
  return <primitive object={im} />;
};

const groundTexture = (() => {
  let tex: THREE.Texture | null = null;
  return () => {
    if (tex) return tex;
    const c = document.createElement("canvas");
    c.width = c.height = 1024;
    const g = c.getContext("2d")!;
    g.fillStyle = "#4a4a2a";
    g.fillRect(0, 0, 1024, 1024);
    for (let i = 0; i < 9000; i++) {
      const x = R(`gx${i}`) * 1024,
        y = R(`gy${i}`) * 1024;
      const k = R(`gk${i}`);
      g.fillStyle = k < 0.5 ? `rgba(${60 + k * 60},${80 + k * 70},${30},0.6)` : `rgba(${90 + k * 40},${70 + k * 30},${45},0.5)`;
      g.fillRect(x, y, 2 + R(`gw${i}`) * 5, 1 + R(`gh${i}`) * 3);
    }
    tex = new THREE.CanvasTexture(c);
    tex.wrapS = tex.wrapT = THREE.RepeatWrapping;
    tex.repeat.set(10, 10);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  };
})();

const SHRUBS = Array.from({ length: 34 }, (_, i) => {
  const a = (i / 34) * Math.PI * 2 + R(`fa${i}`) * 0.2;
  const r = 8 + R(`fr${i}`) * 16;
  return { x: Math.cos(a) * r, z: Math.sin(a) * r, s: 1.2 + R(`fs${i}`) * 1.4, tint: R(`fc${i}`) };
});

/** Ferns and leafy bushes around the clearing: thousands of leaf cards fanned out from each plant's base. */
const Foliage: React.FC = () => {
  const im = useMemo(() => {
    const PER = 220;
    const n = SHRUBS.length * PER;
    const geo = new THREE.PlaneGeometry(0.9, 0.42);
    geo.translate(0.45, 0, 0); // pivot at the leaf stalk
    const m = new THREE.InstancedMesh(geo, new THREE.MeshStandardMaterial({ map: leafTexture(), alphaTest: 0.5, side: THREE.DoubleSide, roughness: 0.85, color: "#ffffff" }), n);
    const mat = new THREE.Matrix4(),
      q = new THREE.Quaternion(),
      sc = new THREE.Vector3(),
      p = new THREE.Vector3();
    let i = 0;
    SHRUBS.forEach((sh, b) => {
      for (let k = 0; k < PER; k++, i++) {
        const key = `${b}_${k}`;
        // fronds: leaves along arching stems radiating from the base
        const stem = Math.floor(R(`st${key}`) * 9);
        const az = (stem / 9) * Math.PI * 2 + R(`sa${b}${stem}`) * 0.5;
        const u = R(`su${key}`); // position along the frond
        const reach = sh.s * 2.6;
        const rise = sh.s * 2.2 * Math.sin(u * Math.PI * 0.85);
        p.set(sh.x + Math.cos(az) * reach * u, 0.1 + rise, sh.z + Math.sin(az) * reach * u);
        q.setFromEuler(new THREE.Euler((R(`qx${key}`) - 0.5) * 1.2, -az + (R(`qy${key}`) - 0.5) * 1.6, -0.4 + u * 1.1 + (R(`qz${key}`) - 0.5) * 0.6));
        const k2 = (0.9 + R(`sk${key}`) * 0.8) * sh.s * 0.8;
        sc.set(k2, k2, k2);
        mat.compose(p, q, sc);
        m.setMatrixAt(i, mat);
        m.setColorAt(i, new THREE.Color("#1f4418").lerp(new THREE.Color("#6f9a34"), (sh.tint * 0.6 + R(`sc${key}`) * 0.4) * (0.5 + 0.5 * u)));
      }
    });
    return m;
  }, []);
  return <primitive object={im} />;
};

/** A mound nest with a clutch of eggs on a spring forest floor (drawn; no particular species). */
export const NestScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; dusk?: number }> = ({ W, H, t, pos, look, fov = 40, dusk = 0 }) => {
  const eggs = useMemo(
    () =>
      Array.from({ length: 14 }, (_, i) => {
        const ring = i < 9 ? 0 : 1;
        const n = ring === 0 ? 9 : 5;
        const j = ring === 0 ? i : i - 9;
        const a = (j / n) * Math.PI * 2 + ring * 0.4;
        const r = ring === 0 ? 1.55 : 0.75;
        return { p: [Math.cos(a) * r, 0.75 + ring * 0.55, Math.sin(a) * r] as V3, tilt: [0.5 * Math.sin(a), a, 0.5 * Math.cos(a)] as V3, tint: R(`eg${i}`) };
      }),
    [],
  );
  const mound = useMemo(() => {
    const g = new THREE.SphereGeometry(3.2, 64, 24, 0, Math.PI * 2, 0, Math.PI / 2);
    const p = g.attributes.position as THREE.BufferAttribute;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i),
        y = p.getY(i),
        z = p.getZ(i);
      const r = Math.hypot(x, z);
      // a shallow bowl on top of a low mound
      const bowl = r < 2.2 ? -0.5 * (1 - (r / 2.2) ** 2) : 0;
      p.setY(i, y * 0.35 + bowl + 0.08 * Math.sin(x * 5 + z * 3));
    }
    g.computeVertexNormals();
    return g;
  }, []);
  return (
    <ThreeCanvas
      width={W}
      height={H}
      dpr={1}
      style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, ${dusk > 0.5 ? "#3a2030" : "#9cc4e8"} 0%, ${dusk > 0.5 ? "#c0562c" : "#e8efe0"} 70%)` }}
      onCreated={({ scene }) => {
        scene.fog = new THREE.Fog(new THREE.Color("#c8d6c0"), 20, 70);
      }}
    >
      <Rig pos={pos} look={look} fov={fov} far={400} />
      <hemisphereLight args={["#e6f0ff", "#4a3a24", 0.8]} />
      <directionalLight position={[10, 14, 6]} intensity={2.4 - dusk} color={dusk > 0.5 ? "#ff9a5a" : "#fff4dc"} />
      <mesh rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[80, 64]} />
        <meshStandardMaterial map={groundTexture()} roughness={1} />
      </mesh>
      <Litter autumn={0} box={[-14, 14, -14, 14]} n={1600} size={0.8} />
      <mesh geometry={mound}>
        <meshStandardMaterial color="#6a5236" roughness={1} />
      </mesh>
      {eggs.map((e, i) => (
        <mesh key={i} geometry={eggGeo()} position={e.p} rotation={e.tilt} scale={0.42}>
          <meshStandardMaterial color={new THREE.Color("#d8ccb4").lerp(new THREE.Color("#b9a88a"), e.tint)} roughness={0.55} />
        </mesh>
      ))}
      <Foliage />
      {void t}
    </ThreeCanvas>
  );
};

/** A cutaway of the ground: autumn leaf litter on top, a tunnel down to a chamber, a small mammal curled up asleep (drawn). */
export const BurrowScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; fire?: number }> = ({ W, H, t, pos, look, fov = 36, fire = 0 }) => {
  const soil = useMemo(() => {
    const c = document.createElement("canvas");
    c.width = 512;
    c.height = 512;
    const g = c.getContext("2d")!;
    const grd = g.createLinearGradient(0, 0, 0, 512);
    grd.addColorStop(0, "#5a3e26");
    grd.addColorStop(0.15, "#6b4a2c");
    grd.addColorStop(0.6, "#7d5a36");
    grd.addColorStop(1, "#6a4b30");
    g.fillStyle = grd;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 1600; i++) {
      g.fillStyle = `rgba(${40 + R(`sx${i}`) * 80},${30 + R(`sy${i}`) * 50},${20 + R(`sz${i}`) * 30},0.5)`;
      g.beginPath();
      g.arc(R(`px${i}`) * 512, R(`py${i}`) * 512, 1 + R(`pr${i}`) * 4, 0, 6.3);
      g.fill();
    }
    const tx = new THREE.CanvasTexture(c);
    tx.colorSpace = THREE.SRGBColorSpace;
    return tx;
  }, []);
  // The cut face: the tunnel and chamber drawn as dark hollows on the front of the soil block.
  const hollow = useMemo(() => {
    const curve = new THREE.CatmullRomCurve3([new THREE.Vector3(-8, 0.3, 0), new THREE.Vector3(-6, -1.4, 0), new THREE.Vector3(-3.2, -3.4, 0), new THREE.Vector3(-0.8, -4.6, 0)]);
    const pts = curve.getPoints(60);
    const left: THREE.Vector2[] = [],
      right: THREE.Vector2[] = [];
    pts.forEach((p, i) => {
      const nx = i < pts.length - 1 ? pts[i + 1].clone().sub(p) : p.clone().sub(pts[i - 1]);
      const n = new THREE.Vector2(-nx.y, nx.x).normalize().multiplyScalar(0.7);
      left.push(new THREE.Vector2(p.x + n.x, p.y + n.y));
      right.push(new THREE.Vector2(p.x - n.x, p.y - n.y));
    });
    const shape = new THREE.Shape([...left, ...right.reverse()]);
    const chamber = new THREE.Shape();
    chamber.absellipse(1.3, -4.9, 2.9, 1.7, 0, Math.PI * 2, false, 0);
    return [new THREE.ShapeGeometry(shape), new THREE.ShapeGeometry(chamber, 48)];
  }, []);
  const breath = 1 + 0.03 * Math.sin(t * 2.2);
  return (
    <ThreeCanvas
      width={W}
      height={H}
      dpr={1}
      style={{ position: "absolute", inset: 0, background: `linear-gradient(180deg, #2a1a24 0%, ${fire > 0 ? "#a04a24" : "#6a5a6a"} 55%, #1a120c 56%)` }}
    >
      <Rig pos={pos} look={look} fov={fov} far={300} />
      <hemisphereLight args={["#ffd0a0", "#2a1a10", 0.6]} />
      <directionalLight position={[-8, 12, 10]} intensity={1.6} color="#ffbf80" />
      <pointLight position={[1.5, -3.6, 3]} intensity={18} distance={10} color="#ffcf9a" />
      {/* the block of soil, its front face cut open */}
      <mesh position={[0, -7, -2.2]}>
        <boxGeometry args={[22, 14, 4.4]} />
        <meshStandardMaterial map={soil} roughness={1} />
      </mesh>
      {hollow.map((g, i) => (
        <mesh key={i} geometry={g} position={[0, 0, 0.02]}>
          <meshStandardMaterial color="#24160c" roughness={1} />
        </mesh>
      ))}
      {/* bedding */}
      <mesh position={[1.2, -5.6, 0]} scale={[2.1, 0.35, 1.5]}>
        <sphereGeometry args={[1, 24, 12]} />
        <meshStandardMaterial color="#8a6a3a" roughness={1} />
      </mesh>
      {/* the sleeper: a small furry body curled nose to tail */}
      <group position={[1.2, -5.0, 0.3]} scale={breath}>
        <mesh scale={[1.15, 0.72, 0.85]}>
          <sphereGeometry args={[1, 48, 32]} />
          <meshPhysicalMaterial color="#6a4a32" roughness={0.9} sheen={1} sheenColor={new THREE.Color("#d9b48a")} sheenRoughness={0.6} />
        </mesh>
        <mesh position={[0.85, 0.05, 0.45]} scale={[0.55, 0.45, 0.48]}>
          <sphereGeometry args={[1, 24, 16]} />
          <meshStandardMaterial color="#73513a" roughness={0.95} />
        </mesh>
        <mesh position={[0.78, 0.42, 0.32]} scale={[0.16, 0.2, 0.08]}>
          <sphereGeometry args={[1, 12, 8]} />
          <meshStandardMaterial color="#5a3a28" roughness={0.9} />
        </mesh>
        <mesh position={[0.95, 0.4, 0.62]} scale={[0.16, 0.2, 0.08]}>
          <sphereGeometry args={[1, 12, 8]} />
          <meshStandardMaterial color="#5a3a28" roughness={0.9} />
        </mesh>
        <mesh position={[-0.2, -0.35, 0.85]} rotation={[0.3, 0, 1.3]}>
          <torusGeometry args={[0.7, 0.09, 8, 24, Math.PI * 1.1]} />
          <meshStandardMaterial color="#5f4230" roughness={0.95} />
        </mesh>
      </group>
      {/* autumn litter on the surface */}
      <Litter autumn={1} box={[-11, 11, -4.4, 0]} y={0.02} n={900} size={0.9} />
      {fire > 0
        ? Array.from({ length: 14 }, (_, i) => <Glow key={i} p={[-30 + i * 5, 1.5 + 2 * R(`fg${i}`), -40]} s={10 + 8 * R(`fs${i}`)} color="#ff6a1a" o={0.5 * fire * (0.6 + 0.4 * Math.sin(t * 4 + i))} />)
        : null}
    </ThreeCanvas>
  );
};
