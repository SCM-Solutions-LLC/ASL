import React, { useLayoutEffect, useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { random } from "remotion";
import * as THREE from "three";
import { RoomEnvironment } from "three/examples/jsm/environments/RoomEnvironment.js";

// 3D reconstructions for the Mpemba short. No photographs exist of the 1963 freezer, the classroom
// or the Dar es Salaam lab, so these are drawn: a refrigerator's freezing chamber with two aluminium
// ice trays (hot boiled milk against a cooler, unboiled mix), a school classroom with a chalkboard,
// glass beakers of water with thermometers in a freezer, a single glass bead held in water by a
// laser (KB20), and a row of trapped ions (T25). Not to scale where noted in SOURCES; no on-screen
// "3D illustration" labels (A6). Everything is a pure function of its props, so renders repeat.

export type V3 = [number, number, number];
const sat = (x: number) => Math.max(0, Math.min(1, x));
const sm = (x: number) => {
  const t = sat(x);
  return t * t * (3 - 2 * t);
};

// ------------------------------------------------------------------ shared pieces

const Rig: React.FC<{ pos: V3; look: V3; fov: number }> = ({ pos, look, fov }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 0.05;
    camera.far = 400;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.05, 400);
  cam.position.set(...pos);
  cam.lookAt(...look);
  cam.updateMatrixWorld();
  const v = new THREE.Vector3(...p).project(cam);
  return [(v.x * 0.5 + 0.5) * W, (-v.y * 0.5 + 0.5) * H];
};

// Soft reflections for metal and glass: three's built-in studio room, prefiltered once per mount.
const Env: React.FC<{ strength?: number }> = ({ strength = 1 }) => {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  useLayoutEffect(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = pm.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environment = env;
    (scene as unknown as { environmentIntensity: number }).environmentIntensity = strength;
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.05;
    return () => {
      env.dispose();
      pm.dispose();
    };
  }, [gl, scene, strength]);
  return null;
};

const canvasTex = (key: string, w: number, h: number, draw: (g: CanvasRenderingContext2D) => void, repeat?: [number, number]) => {
  const cache = canvasTex as unknown as { c?: Map<string, THREE.CanvasTexture> };
  cache.c ??= new Map();
  const hit = cache.c.get(key);
  if (hit) return hit;
  const c = document.createElement("canvas");
  c.width = w;
  c.height = h;
  draw(c.getContext("2d")!);
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  if (repeat) {
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    t.repeat.set(...repeat);
  }
  cache.c.set(key, t);
  return t;
};

const speckle = (g: CanvasRenderingContext2D, w: number, h: number, n: number, seed: string, col: (r: number) => string, size: [number, number]) => {
  for (let i = 0; i < n; i++) {
    const r = random(`${seed}-r-${i}`);
    g.fillStyle = col(r);
    const s = size[0] + (size[1] - size[0]) * random(`${seed}-s-${i}`);
    g.beginPath();
    g.arc(random(`${seed}-x-${i}`) * w, random(`${seed}-y-${i}`) * h, s, 0, Math.PI * 2);
    g.fill();
  }
};

const glowTex = () =>
  canvasTex("glow", 256, 256, (g) => {
    const r = g.createRadialGradient(128, 128, 0, 128, 128, 128);
    r.addColorStop(0, "rgba(255,255,255,1)");
    r.addColorStop(0.2, "rgba(255,255,255,0.7)");
    r.addColorStop(0.5, "rgba(255,255,255,0.16)");
    r.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = r;
    g.fillRect(0, 0, 256, 256);
  });

// A soft, lumpy puff for steam: several offset blobs so no two look like perfect circles.
const puffTex = () =>
  canvasTex("puff", 256, 256, (g) => {
    for (let i = 0; i < 14; i++) {
      const x = 128 + (random(`pf-x-${i}`) - 0.5) * 90;
      const y = 128 + (random(`pf-y-${i}`) - 0.5) * 90;
      const rr = 40 + 50 * random(`pf-r-${i}`);
      const r = g.createRadialGradient(x, y, 0, x, y, rr);
      r.addColorStop(0, "rgba(255,255,255,0.32)");
      r.addColorStop(1, "rgba(255,255,255,0)");
      g.fillStyle = r;
      g.fillRect(0, 0, 256, 256);
    }
  });

export const Glow: React.FC<{ p: V3; s: number; color: string; o?: number }> = ({ p, s, color, o = 1 }) => (
  <sprite position={p} scale={[s, s, s]}>
    <spriteMaterial map={glowTex()} color={color} transparent opacity={o} depthWrite={false} blending={THREE.AdditiveBlending} />
  </sprite>
);

// Frost: blue-white ground with crystals and streaks, used as colour and bump on freezer walls.
const frostTex = () =>
  canvasTex(
    "frost",
    1024,
    1024,
    (g) => {
      g.fillStyle = "#cfdbe6";
      g.fillRect(0, 0, 1024, 1024);
      speckle(g, 1024, 1024, 9000, "fr", (r) => `rgba(${235 + r * 20},${242 + r * 13},255,${0.25 + 0.5 * r})`, [0.6, 3.2]);
      g.strokeStyle = "rgba(255,255,255,0.35)";
      for (let i = 0; i < 900; i++) {
        const x = random(`fs-x-${i}`) * 1024;
        const y = random(`fs-y-${i}`) * 1024;
        const a = random(`fs-a-${i}`) * Math.PI * 2;
        const l = 4 + 22 * random(`fs-l-${i}`);
        g.lineWidth = 0.6 + random(`fs-w-${i}`) * 1.4;
        g.beginPath();
        g.moveTo(x, y);
        g.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l);
        g.stroke();
      }
    },
    [2, 2],
  );

const woodTex = (key: string, base: [number, number, number]) =>
  canvasTex(
    key,
    1024,
    1024,
    (g) => {
      g.fillStyle = `rgb(${base.join(",")})`;
      g.fillRect(0, 0, 1024, 1024);
      // planks
      for (let p = 0; p < 8; p++) {
        const y0 = p * 128;
        const k = 0.86 + 0.22 * random(`${key}-pk-${p}`);
        g.fillStyle = `rgba(${Math.round(base[0] * k)},${Math.round(base[1] * k)},${Math.round(base[2] * k)},1)`;
        g.fillRect(0, y0, 1024, 128);
        for (let i = 0; i < 46; i++) {
          const yy = y0 + random(`${key}-gy-${p}-${i}`) * 128;
          g.strokeStyle = `rgba(40,22,10,${0.05 + 0.12 * random(`${key}-ga-${p}-${i}`)})`;
          g.lineWidth = 0.8 + 2.4 * random(`${key}-gw-${p}-${i}`);
          g.beginPath();
          g.moveTo(0, yy);
          for (let x = 0; x <= 1024; x += 64) g.lineTo(x, yy + Math.sin(x / 90 + i) * 3 * random(`${key}-gs-${p}-${i}`));
          g.stroke();
        }
        g.fillStyle = "rgba(20,10,4,0.55)";
        g.fillRect(0, y0, 1024, 3);
      }
    },
    [1, 1],
  );

const metal = (color = "#c8ccd2", rough = 0.32) => new THREE.MeshStandardMaterial({ color, metalness: 0.92, roughness: rough });

// ------------------------------------------------------------------ steam

const STEAM_N = 46;
const Steam: React.FC<{ at: V3; w: number; d: number; t: number; o: number; rise?: number; scale?: number }> = ({ at, w, d, t, o, rise = 1.4, scale = 0.7 }) => {
  if (o <= 0.01) return null;
  return (
    <group position={at}>
      {Array.from({ length: STEAM_N }, (_, i) => {
        const life = 2.6 + 1.6 * random(`st-l-${i}`);
        const ph = ((t + random(`st-p-${i}`) * life) % life) / life; // 0..1 through its life
        const x = (random(`st-x-${i}`) - 0.5) * w + Math.sin(t * 0.9 + i) * 0.12 * ph;
        const z = (random(`st-z-${i}`) - 0.5) * d;
        const y = ph * rise;
        const s = scale * (0.35 + 1.25 * ph) * (0.7 + 0.6 * random(`st-s-${i}`));
        const a = o * Math.sin(Math.PI * ph) * 0.6;
        return (
          <sprite key={i} position={[x, y, z]} scale={[s, s, s]}>
            <spriteMaterial map={puffTex()} color="#ffffff" transparent opacity={a} depthWrite={false} rotation={random(`st-r-${i}`) * 6.28 + t * 0.2} />
          </sprite>
        );
      })}
    </group>
  );
};

// ------------------------------------------------------------------ the freezer and the ice trays

// One aluminium ice tray (no divider grid: a 1960s tray for ice cream, drawn plain), holding milk
// that is liquid (frozen = 0) or set into ice cream (frozen = 1). Liquid milk shines and ripples;
// frozen milk goes matt, lumpy and crusted with frost.
const TW = 1.5;
const TD = 2.3;
const TH = 0.34;
const TT = 0.035;
const milkGeo = (() => {
  let g: THREE.PlaneGeometry | null = null;
  return () => (g ??= new THREE.PlaneGeometry(TW - 2 * TT - 0.04, TD - 2 * TT - 0.04, 90, 140));
})();
const Milk: React.FC<{ t: number; frozen: number; warm: number; seed: string }> = ({ t, frozen, warm, seed }) => {
  const geo = useMemo(() => milkGeo().clone(), []);
  const pos = geo.attributes.position as THREE.BufferAttribute;
  const base = milkGeo().attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) {
    const x = base.getX(i);
    const y = base.getY(i);
    const ripple = (1 - frozen) * 0.006 * (Math.sin(x * 9 + t * 2.1) + Math.sin(y * 7 - t * 1.7 + 1.3));
    const lump =
      frozen *
      (0.022 * Math.sin(x * 13 + y * 5 + random(`${seed}-a`) * 6) * Math.sin(y * 11 - x * 3) +
        0.012 * Math.sin(x * 37 + y * 29) +
        0.008 * Math.sin(x * 61 - y * 47 + 2));
    pos.setZ(i, ripple + lump);
  }
  pos.needsUpdate = true;
  geo.computeVertexNormals();
  const col = new THREE.Color("#f3ecdc").lerp(new THREE.Color("#efe0c2"), warm).lerp(new THREE.Color("#fbfaf6"), frozen);
  return (
    <mesh geometry={geo} rotation={[-Math.PI / 2, 0, 0]} position={[0, TH * 0.72, 0]}>
      <meshPhysicalMaterial color={col} roughness={0.1 + 0.75 * frozen} clearcoat={1 - frozen} clearcoatRoughness={0.08} sheen={frozen * 0.6} sheenColor="#ffffff" />
    </mesh>
  );
};

const FROST_N = 260;
const TrayFrost: React.FC<{ k: number; seed: string }> = ({ k, seed }) => {
  if (k <= 0.01) return null;
  const n = Math.floor(FROST_N * k);
  return (
    <group position={[0, TH * 0.72 + 0.02, 0]}>
      {Array.from({ length: n }, (_, i) => {
        const x = (random(`${seed}-fx-${i}`) - 0.5) * (TW - 0.12);
        const z = (random(`${seed}-fz-${i}`) - 0.5) * (TD - 0.12);
        const s = 0.012 + 0.03 * random(`${seed}-fs-${i}`);
        return (
          <mesh key={i} position={[x, 0, z]} rotation={[random(`${seed}-r1-${i}`) * 3, random(`${seed}-r2-${i}`) * 3, 0]} scale={[s, s * 0.4, s]}>
            <octahedronGeometry args={[1, 0]} />
            <meshStandardMaterial color="#ffffff" emissive="#dfeeff" emissiveIntensity={0.25} roughness={0.2} metalness={0.1} />
          </mesh>
        );
      })}
    </group>
  );
};

const rrect = (w: number, d: number, r: number) => {
  const sh = new THREE.Shape();
  const x = -w / 2;
  const y = -d / 2;
  sh.moveTo(x + r, y);
  sh.lineTo(x + w - r, y);
  sh.quadraticCurveTo(x + w, y, x + w, y + r);
  sh.lineTo(x + w, y + d - r);
  sh.quadraticCurveTo(x + w, y + d, x + w - r, y + d);
  sh.lineTo(x + r, y + d);
  sh.quadraticCurveTo(x, y + d, x, y + d - r);
  sh.lineTo(x, y + r);
  sh.quadraticCurveTo(x, y, x + r, y);
  return sh;
};
const trayGeo = (() => {
  let g: { wall: THREE.ExtrudeGeometry; base: THREE.ExtrudeGeometry } | null = null;
  return () => {
    if (g) return g;
    const outer = rrect(TW, TD, 0.14);
    const hole = rrect(TW - 2 * TT, TD - 2 * TT, 0.11);
    outer.holes.push(hole);
    const wall = new THREE.ExtrudeGeometry(outer, { depth: TH, bevelEnabled: true, bevelThickness: 0.012, bevelSize: 0.012, bevelSegments: 4, curveSegments: 16 });
    wall.rotateX(-Math.PI / 2);
    const base = new THREE.ExtrudeGeometry(rrect(TW, TD, 0.14), { depth: TT, bevelEnabled: true, bevelThickness: 0.01, bevelSize: 0.01, bevelSegments: 3, curveSegments: 16 });
    base.rotateX(-Math.PI / 2);
    g = { wall, base };
    return g;
  };
})();

export const Tray: React.FC<{ p: V3; t: number; frozen: number; warm?: number; steam?: number; rimFrost?: number; seed: string; ry?: number }> = ({
  p,
  t,
  frozen,
  warm = 0,
  steam = 0,
  rimFrost = 0,
  seed,
  ry = 0,
}) => {
  const mat = useMemo(() => new THREE.MeshStandardMaterial({ color: "#d6dae0", metalness: 1, roughness: 0.24, envMapIntensity: 2.2 }), []);
  mat.color.set(new THREE.Color("#d6dae0").lerp(new THREE.Color("#f2f7fc"), rimFrost * 0.6));
  mat.roughness = 0.24 + 0.45 * rimFrost;
  mat.metalness = 1 - 0.5 * rimFrost;
  const g = trayGeo();
  return (
    <group position={p} rotation={[0, ry, 0]}>
      <mesh geometry={g.base} material={mat} />
      <mesh geometry={g.wall} material={mat} />
      <Milk t={t} frozen={frozen} warm={warm} seed={seed} />
      <TrayFrost k={frozen} seed={seed} />
      <Steam at={[0, TH * 0.75, 0]} w={TW * 0.7} d={TD * 0.7} t={t} o={steam} scale={0.5} />
    </group>
  );
};

// The freezing chamber: a frosted metal box open towards the camera, lit cold from inside, with a
// warm kitchen spill from outside.
const Chamber: React.FC<{ w?: number; h?: number; d?: number }> = ({ w = 4.6, h = 2.1, d = 3.4 }) => {
  const frost = frostTex();
  const wall = useMemo(() => new THREE.MeshStandardMaterial({ map: frost, bumpMap: frost, bumpScale: 2.5, roughness: 0.8, metalness: 0.05, color: "#a9bccd" }), [frost]);
  const lip = useMemo(() => new THREE.MeshStandardMaterial({ color: "#d8d3c6", roughness: 0.4, metalness: 0.05 }), []);
  return (
    <group>
      <mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]} material={wall}>
        <planeGeometry args={[w, d]} />
      </mesh>
      <mesh position={[0, h, 0]} rotation={[Math.PI / 2, 0, 0]} material={wall}>
        <planeGeometry args={[w, d]} />
      </mesh>
      <mesh position={[0, h / 2, -d / 2]} material={wall}>
        <planeGeometry args={[w, h]} />
      </mesh>
      <mesh position={[-w / 2, h / 2, 0]} rotation={[0, Math.PI / 2, 0]} material={wall}>
        <planeGeometry args={[d, h]} />
      </mesh>
      <mesh position={[w / 2, h / 2, 0]} rotation={[0, -Math.PI / 2, 0]} material={wall}>
        <planeGeometry args={[d, h]} />
      </mesh>
      {/* the enamel frame round the opening */}
      <mesh position={[0, -0.1, d / 2 + 0.06]} material={lip}>
        <boxGeometry args={[w + 0.5, 0.2, 0.12]} />
      </mesh>
      <mesh position={[0, h + 0.1, d / 2 + 0.06]} material={lip}>
        <boxGeometry args={[w + 0.5, 0.2, 0.12]} />
      </mesh>
      <mesh position={[-w / 2 - 0.15, h / 2, d / 2 + 0.06]} material={lip}>
        <boxGeometry args={[0.2, h + 0.4, 0.12]} />
      </mesh>
      <mesh position={[w / 2 + 0.15, h / 2, d / 2 + 0.06]} material={lip}>
        <boxGeometry args={[0.2, h + 0.4, 0.12]} />
      </mesh>
      {/* cold air drifting in the chamber */}
      <Mist w={w} h={h} d={d} />
    </group>
  );
};

const MIST_N = 60;
const Mist: React.FC<{ w: number; h: number; d: number }> = ({ w, h, d }) => (
  <group>
    {Array.from({ length: MIST_N }, (_, i) => (
      <sprite key={i} position={[(random(`ms-x-${i}`) - 0.5) * w, 0.1 + random(`ms-y-${i}`) * h * 0.5, (random(`ms-z-${i}`) - 0.5) * d]} scale={[1.4, 0.6, 1]}>
        <spriteMaterial map={puffTex()} color="#d8e8ff" transparent opacity={0.12} depthWrite={false} />
      </sprite>
    ))}
  </group>
);

// Floating ice dust in front of the camera, for depth.
const Motes: React.FC<{ t: number; n?: number; box: [number, number, number]; c: V3; color?: string; size?: number; o?: number }> = ({ t, n = 90, box, c, color = "#ffffff", size = 0.025, o = 0.8 }) => (
  <group position={c}>
    {Array.from({ length: n }, (_, i) => {
      const x = (random(`mo-x-${i}`) - 0.5) * box[0] + Math.sin(t * 0.3 + i) * 0.08;
      const y = (((random(`mo-y-${i}`) + t * 0.015 * (0.5 + random(`mo-v-${i}`))) % 1) - 0.5) * box[1];
      const z = (random(`mo-z-${i}`) - 0.5) * box[2];
      const s = size * (0.5 + random(`mo-s-${i}`));
      return <Glow key={i} p={[x, y, z]} s={s * 6} color={color} o={o * (0.3 + 0.7 * random(`mo-o-${i}`))} />;
    })}
  </group>
);

export const FreezerScene: React.FC<{
  W: number;
  H: number;
  t: number;
  pos: V3;
  look: V3;
  fov: number;
  hot: { frozen: number; steam: number; x?: number; z?: number; rimFrost?: number };
  cold?: { frozen: number; rimFrost?: number; x?: number } | null;
}> = ({ W, H, t, pos, look, fov, hot, cold }) => (
  <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#05080d" }}>
    <Rig pos={pos} look={look} fov={fov} />
    <Env strength={0.35} />
    <ambientLight intensity={0.08} color="#9ab8ff" />
    {/* a cold lamp in the chamber roof, and the warm kitchen behind the camera */}
    <spotLight position={[0, 2.05, -0.2]} angle={1.1} penumbra={0.8} intensity={14} distance={6} decay={1.6} color="#cfe2ff" />
    <spotLight position={[1.5, 2.6, 7]} target-position={[0.6, 0.2, 0]} angle={0.4} penumbra={1} intensity={30} distance={14} decay={1.4} color="#ffcf98" />
    <pointLight position={[-1.8, 0.6, 1.2]} intensity={1.6} distance={4} color="#7fa8ff" />
    <Chamber />
    <Tray p={[hot.x ?? 0.95, 0, hot.z ?? 0.1]} t={t} frozen={hot.frozen} warm={1} steam={hot.steam} rimFrost={hot.rimFrost ?? hot.frozen} seed="hot" />
    {cold ? <Tray p={[cold.x ?? -0.95, 0, 0.1]} t={t + 3} frozen={cold.frozen} rimFrost={cold.rimFrost ?? 0.45} seed="cold" /> : null}
    <Motes t={t} box={[4.4, 2, 3]} c={[0, 1, 0.5]} color="#e8f2ff" size={0.004} o={0.35} n={60} />
  </ThreeCanvas>
);

// ------------------------------------------------------------------ the pot of boiling milk

const BUB_N = 70;
export const PotScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov: number; steam?: number }> = ({ W, H, t, pos, look, fov, steam = 1 }) => {
  const pot = useMemo(() => metal("#b9bcc2", 0.28), []);
  const r = 1.1;
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 30%, #3a2a1c 0%, #120c08 75%)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <Env strength={0.6} />
      <ambientLight intensity={0.25} color="#ffd9b0" />
      <pointLight position={[1.5, 3, 2.5]} intensity={26} distance={12} color="#ffcf98" />
      <pointLight position={[0, -0.2, 0]} intensity={8} distance={2.4} color="#ff7a2a" />
      {/* pot: an open cylinder with a rolled lip */}
      <mesh position={[0, 0, 0]} material={pot}>
        <cylinderGeometry args={[r, r * 0.96, 1.1, 96, 1, true]} />
      </mesh>
      <mesh position={[0, 0.55, 0]} rotation={[Math.PI / 2, 0, 0]} material={pot}>
        <torusGeometry args={[r, 0.04, 16, 96]} />
      </mesh>
      <mesh position={[0, -0.55, 0]} rotation={[-Math.PI / 2, 0, 0]} material={pot}>
        <circleGeometry args={[r * 0.96, 64]} />
      </mesh>
      {/* milk surface with a skin of bubbles */}
      <mesh position={[0, 0.32, 0]} rotation={[-Math.PI / 2, 0, 0]}>
        <circleGeometry args={[r - 0.02, 96]} />
        <meshPhysicalMaterial color="#f2e6cf" roughness={0.25} clearcoat={0.8} />
      </mesh>
      {Array.from({ length: BUB_N }, (_, i) => {
        const life = 0.8 + 1.2 * random(`pb-l-${i}`);
        const ph = ((t + random(`pb-p-${i}`) * life) % life) / life;
        const a = random(`pb-a-${i}`) * Math.PI * 2;
        const rr = Math.sqrt(random(`pb-r-${i}`)) * (r - 0.12);
        const s = (0.03 + 0.07 * random(`pb-s-${i}`)) * Math.sin(Math.PI * ph);
        return (
          <mesh key={i} position={[Math.cos(a) * rr, 0.32, Math.sin(a) * rr]} scale={[s, s * 0.7, s]}>
            <sphereGeometry args={[1, 18, 12]} />
            <meshPhysicalMaterial color="#fbf4e6" roughness={0.1} clearcoat={1} transparent opacity={0.92} />
          </mesh>
        );
      })}
      {/* the glow of a fire underneath */}
      <Glow p={[0, -0.9, 0]} s={4.5} color="#ff7b2e" o={0.55 + 0.1 * Math.sin(t * 7)} />
      <Steam at={[0, 0.35, 0]} w={r * 1.4} d={r * 1.4} t={t} o={steam} rise={2.6} scale={1.1} />
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ the classroom

// Chalk writing: lines appear left to right as `k` runs 0..lines.length.
const chalkTex = (key: string, lines: { text: string; size: number; x: number; y: number }[]) =>
  canvasTex(key, 2048, 1024, (g) => {
    // slate with faint old smudges
    g.fillStyle = "#24362c";
    g.fillRect(0, 0, 2048, 1024);
    for (let i = 0; i < 40; i++) {
      const x = random(`${key}-sx-${i}`) * 2048;
      const y = random(`${key}-sy-${i}`) * 1024;
      const r = g.createRadialGradient(x, y, 0, x, y, 120 + 200 * random(`${key}-sr-${i}`));
      r.addColorStop(0, "rgba(220,230,220,0.06)");
      r.addColorStop(1, "rgba(220,230,220,0)");
      g.fillStyle = r;
      g.fillRect(0, 0, 2048, 1024);
    }
    g.fillStyle = "rgba(245,245,236,0.92)";
    g.textBaseline = "alphabetic";
    g.textAlign = "center";
    for (const l of lines) {
      g.font = `${l.size}px 'Permanent Marker', 'Liberation Sans', sans-serif`;
      g.fillText(l.text, 1024, l.y, 1500);
    }
    // chalk grain: knock holes out of the writing
    g.globalCompositeOperation = "destination-out";
    speckle(g, 2048, 1024, 26000, `${key}-cg`, (r) => `rgba(0,0,0,${0.25 + 0.6 * r})`, [0.5, 1.8]);
    g.globalCompositeOperation = "destination-over";
    g.fillStyle = "#24362c";
    g.fillRect(0, 0, 2048, 1024);
  });

export type Board = { key: string; lines: { text: string; size: number; x: number; y: number }[] };

const DESKS: V3[] = [];
for (let r = 0; r < 2; r++) for (let c = 0; c < 3; c++) DESKS.push([(c - 1) * 2.5, 0, 1.5 + r * 1.9]);

export const ClassroomScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov: number; board: Board; reveal?: number }> = ({ W, H, t, pos, look, fov, board, reveal = 1 }) => {
  const floor = woodTex("floor", [128, 86, 52]);
  const desk = woodTex("desk", [150, 98, 58]);
  const floorM = useMemo(() => new THREE.MeshStandardMaterial({ map: floor, roughness: 0.75 }), [floor]);
  const deskM = useMemo(() => new THREE.MeshStandardMaterial({ map: desk, roughness: 0.55 }), [desk]);
  const leg = useMemo(() => metal("#3a3d42", 0.5), []);
  const wallM = useMemo(() => new THREE.MeshStandardMaterial({ color: "#d9cdb0", roughness: 0.95 }), []);
  const lower = useMemo(() => new THREE.MeshStandardMaterial({ color: "#5f7a6a", roughness: 0.9 }), []);
  const tex = chalkTex(board.key, board.lines);
  // reveal wipes the board in from the left, like a line being written
  const slate = useMemo(() => new THREE.MeshStandardMaterial({ map: tex, roughness: 0.92 }), [tex]);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#1a140e" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <Env strength={0.35} />
      <ambientLight intensity={0.55} color="#ffe6c4" />
      <directionalLight position={[9, 7, 4]} intensity={2.6} color="#ffe2b0" />
      <pointLight position={[0, 3.6, 3]} intensity={10} distance={12} color="#fff0d8" />
      {/* floor, back wall with board, side wall with windows */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 4]} material={floorM}>
        <planeGeometry args={[12, 14]} />
      </mesh>
      <mesh position={[0, 2.5, -1.2]} material={wallM}>
        <planeGeometry args={[12, 5]} />
      </mesh>
      <mesh position={[0, 0.5, -1.19]} material={lower}>
        <planeGeometry args={[12, 1]} />
      </mesh>
      <mesh position={[-6, 2.5, 4]} rotation={[0, Math.PI / 2, 0]} material={wallM}>
        <planeGeometry args={[14, 5]} />
      </mesh>
      <mesh position={[6, 2.5, 4]} rotation={[0, -Math.PI / 2, 0]} material={wallM}>
        <planeGeometry args={[14, 5]} />
      </mesh>
      {/* windows on the right wall: bright panes and soft shafts of light */}
      {[0.6, 3.6, 6.6].map((z, i) => (
        <group key={i}>
          <mesh position={[5.98, 2.4, z]} rotation={[0, -Math.PI / 2, 0]}>
            <planeGeometry args={[1.8, 1.9]} />
            <meshBasicMaterial color="#fff4dc" toneMapped={false} />
          </mesh>
          <mesh position={[5.97, 2.4, z]} rotation={[0, -Math.PI / 2, 0]}>
            <planeGeometry args={[0.06, 1.9]} />
            <meshBasicMaterial color="#5a4a36" />
          </mesh>
          <mesh position={[4.2, 1.6, z - 0.6]} rotation={[0, -Math.PI / 2 + 0.5, -0.55]}>
            <planeGeometry args={[4.5, 1.7]} />
            <meshBasicMaterial color="#ffe9c0" transparent opacity={0.07} depthWrite={false} blending={THREE.AdditiveBlending} />
          </mesh>
        </group>
      ))}
      {/* the chalkboard in a wooden frame, with a chalk ledge */}
      <mesh position={[0, 2.35, -1.16]} material={deskM}>
        <boxGeometry args={[6.6, 2.6, 0.06]} />
      </mesh>
      <mesh position={[(-1 + reveal) * 3.1 * 0, 2.35, -1.12]}>
        <planeGeometry args={[6.2, 2.2]} />
        <primitive object={slate} attach="material" />
      </mesh>
      {reveal < 1 ? (
        <mesh position={[-3.1 + 6.2 * reveal + (6.2 * (1 - reveal)) / 2, 2.35, -1.11]}>
          <planeGeometry args={[6.2 * (1 - reveal), 2.2]} />
          <meshStandardMaterial color="#24362c" roughness={0.92} />
        </mesh>
      ) : null}
      <mesh position={[0, 1.2, -1.05]} material={deskM}>
        <boxGeometry args={[6.4, 0.06, 0.18]} />
      </mesh>
      {/* desks and benches */}
      {DESKS.map((p, i) => (
        <group key={i} position={p}>
          <mesh position={[0, 0.78, 0]} rotation={[0.08, 0, 0]} material={deskM}>
            <boxGeometry args={[1.9, 0.06, 0.62]} />
          </mesh>
          <mesh position={[0, 0.48, 0.28]} material={deskM}>
            <boxGeometry args={[1.9, 0.6, 0.04]} />
          </mesh>
          {[-0.85, 0.85].map((x) => (
            <mesh key={x} position={[x, 0.38, -0.2]} material={leg}>
              <boxGeometry args={[0.05, 0.76, 0.05]} />
            </mesh>
          ))}
          <mesh position={[0, 0.45, 0.75]} material={deskM}>
            <boxGeometry args={[1.9, 0.05, 0.32]} />
          </mesh>
          {[-0.85, 0.85].map((x) => (
            <mesh key={`b${x}`} position={[x, 0.22, 0.75]} material={leg}>
              <boxGeometry args={[0.05, 0.45, 0.05]} />
            </mesh>
          ))}
          {/* an exercise book on some desks */}
          {random(`bk-${i}`) > 0.4 ? (
            <mesh position={[(random(`bx-${i}`) - 0.5) * 1.2, 0.82, 0]} rotation={[0.08, random(`br-${i}`) - 0.5, 0]}>
              <boxGeometry args={[0.42, 0.02, 0.3]} />
              <meshStandardMaterial color={random(`bc-${i}`) > 0.5 ? "#2f5d8a" : "#9a3b2e"} roughness={0.8} />
            </mesh>
          ) : null}
        </group>
      ))}
      <Motes t={t} box={[9, 4, 8]} c={[1.5, 2, 3.5]} color="#ffe7c2" size={0.01} o={0.5} n={120} />
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ beakers of water in a freezer

// A 100 ml Pyrex beaker holding 70 ml (MO69's set-up), with a thermometer. `ice` grows a crust from
// the top surface and the walls inward (MO69: cooling mainly from the top surface).
const Beaker: React.FC<{ p: V3; t: number; temp: number; ice: number; steam: number; seed: string }> = ({ p, t, temp, ice, steam, seed }) => {
  const r = 0.5;
  const h = 1.05;
  const water = 0.72;
  const glass = useMemo(
    () => new THREE.MeshPhysicalMaterial({ color: "#ffffff", roughness: 0.04, transmission: 1, thickness: 0.05, ior: 1.47, transparent: true, opacity: 1, side: THREE.DoubleSide }),
    [],
  );
  // thermometer: column height from -10 °C to 110 °C
  const col = 0.15 + 1.15 * sat((temp + 10) / 120);
  return (
    <group position={p}>
      <mesh position={[0, h / 2, 0]} material={glass}>
        <cylinderGeometry args={[r, r, h, 64, 1, true]} />
      </mesh>
      <mesh position={[0, 0.005, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glass}>
        <circleGeometry args={[r, 64]} />
      </mesh>
      {/* graduations */}
      {[0.25, 0.45, 0.65, 0.85].map((y) => (
        <mesh key={y} position={[0, y, r + 0.002]}>
          <planeGeometry args={[0.16, 0.012]} />
          <meshBasicMaterial color="#ffffff" transparent opacity={0.65} />
        </mesh>
      ))}
      {/* water */}
      <mesh position={[0, water / 2, 0]}>
        <cylinderGeometry args={[r - 0.015, r - 0.015, water, 64]} />
        <meshPhysicalMaterial color={new THREE.Color("#4f9be0").lerp(new THREE.Color("#e08a5f"), sat(temp / 100) * 0.3)} roughness={0.05} transmission={0.45} thickness={0.8} ior={1.33} attenuationColor="#2c78c8" attenuationDistance={0.6} />
      </mesh>
      {/* ice: a crust on top and a sleeve on the walls */}
      {ice > 0.01 ? (
        <group>
          <mesh position={[0, water - 0.03 * ice, 0]}>
            <cylinderGeometry args={[r - 0.012, r - 0.012, 0.08 * ice + 0.01, 64]} />
            <meshPhysicalMaterial color="#f4fbff" roughness={0.55} transmission={0.35} thickness={0.2} />
          </mesh>
          <mesh position={[0, water / 2, 0]}>
            <cylinderGeometry args={[r - 0.014, r - 0.014, water * Math.min(1, ice * 1.2), 64, 1, true]} />
            <meshStandardMaterial color="#eef8ff" roughness={0.6} transparent opacity={0.55 * ice} side={THREE.DoubleSide} />
          </mesh>
          <TrayFrostRing r={r} y={water + 0.02} k={ice} seed={seed} />
        </group>
      ) : null}
      {/* thermometer leaning in the beaker */}
      <group position={[0.2, 0.1, -0.12]} rotation={[0, 0, -0.12]}>
        <mesh position={[0, 0.8, 0]} material={glass}>
          <cylinderGeometry args={[0.035, 0.035, 1.6, 20]} />
        </mesh>
        <mesh position={[0, 0.02, 0]}>
          <sphereGeometry args={[0.05, 20, 14]} />
          <meshStandardMaterial color="#d22b22" emissive="#7a0f0a" emissiveIntensity={0.4} roughness={0.3} />
        </mesh>
        <mesh position={[0, col / 2, 0]}>
          <cylinderGeometry args={[0.012, 0.012, col, 10]} />
          <meshStandardMaterial color="#e2332a" emissive="#8a120c" emissiveIntensity={0.5} />
        </mesh>
      </group>
      <Steam at={[0, water, 0]} w={0.7} d={0.7} t={t} o={steam} rise={1.2} scale={0.45} />
    </group>
  );
};

const TrayFrostRing: React.FC<{ r: number; y: number; k: number; seed: string }> = ({ r, y, k, seed }) => (
  <group position={[0, y, 0]}>
    {Array.from({ length: Math.floor(90 * k) }, (_, i) => {
      const a = random(`${seed}-ra-${i}`) * Math.PI * 2;
      const rr = (r - 0.05) * Math.sqrt(random(`${seed}-rr-${i}`));
      const s = 0.012 + 0.02 * random(`${seed}-rs-${i}`);
      return (
        <mesh key={i} position={[Math.cos(a) * rr, 0, Math.sin(a) * rr]} rotation={[random(`${seed}-q-${i}`) * 3, 0, random(`${seed}-w-${i}`) * 3]} scale={[s, s * 0.4, s]}>
          <octahedronGeometry args={[1, 0]} />
          <meshStandardMaterial color="#ffffff" emissive="#dfeeff" emissiveIntensity={0.3} roughness={0.2} />
        </mesh>
      );
    })}
  </group>
);

export const BeakerScene: React.FC<{
  W: number;
  H: number;
  t: number;
  pos: V3;
  look: V3;
  fov: number;
  hot: { temp: number; ice: number; steam: number };
  cold: { temp: number; ice: number };
}> = ({ W, H, t, pos, look, fov, hot, cold }) => (
  <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#0b1018" }}>
    <Rig pos={pos} look={look} fov={fov} />
    <Env strength={0.6} />
    <ambientLight intensity={0.08} color="#bcd4ff" />
    <spotLight position={[0, 1.95, -0.2]} angle={1.1} penumbra={0.8} intensity={10} distance={6} decay={1.6} color="#cfe2ff" />
    <spotLight position={[1.5, 2.6, 7]} angle={0.4} penumbra={1} intensity={22} distance={14} decay={1.4} color="#ffcf98" />
    <Chamber w={3.6} h={2.0} d={2.6} />
    {/* an insulating sheet under the beakers (MO69: polystyrene foam) */}
    <mesh position={[0, 0.03, 0.1]}>
      <boxGeometry args={[3, 0.06, 1.6]} />
      <meshStandardMaterial color="#cfd2d4" roughness={0.95} />
    </mesh>
    <Beaker p={[-0.75, 0.06, 0.1]} t={t + 2} temp={cold.temp} ice={cold.ice} steam={0} seed="bc" />
    <Beaker p={[0.75, 0.06, 0.1]} t={t} temp={hot.temp} ice={hot.ice} steam={hot.steam} seed="bh" />
    <Motes t={t} box={[3.4, 2, 2.4]} c={[0, 1, 0.4]} color="#e8f2ff" size={0.004} o={0.35} n={50} />
  </ThreeCanvas>
);
export const BEAKER_TOP = { hot: [0.75, 0.06 + 0.72, 0.1] as V3, cold: [-0.75, 0.06 + 0.72, 0.1] as V3 };

// ------------------------------------------------------------------ one glass bead and a laser (KB20)

// KB20: a 1.5 µm silica bead in water, moved by optical tweezers (a focused laser) under feedback,
// so that it feels a tilted double-well potential. Drawn huge; the potential is drawn as a glowing
// curve beneath, and the bead jitters as Brownian motion does. Illustration, not data.
const WELL = (x: number) => 0.55 * (x * x - 1) * (x * x - 1) * 0.9 - 0.22 * x; // a tilted double well, |x| <= 1.6
export const BeadScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov: number; hotK: number }> = ({ W, H, t, pos, look, fov, hotK }) => {
  const curve = useMemo(() => {
    const pts = Array.from({ length: 160 }, (_, i) => {
      const x = -1.6 + (3.2 * i) / 159;
      return new THREE.Vector3(x * 1.6, -1.1 + WELL(x), 0);
    });
    return new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 200, 0.025, 8, false);
  }, []);
  // bead: random walk, wider when "hot"
  const amp = 0.06 + 0.5 * hotK;
  const bx = amp * (Math.sin(t * 3.1) * 0.6 + Math.sin(t * 7.3 + 1) * 0.3 + (random(`bd-${Math.floor(t * 12)}`) - 0.5) * 0.4);
  const by = amp * 0.5 * (Math.sin(t * 4.3 + 2) * 0.6 + (random(`bdy-${Math.floor(t * 12)}`) - 0.5) * 0.5);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 40%, #0f2a44 0%, #050b16 75%)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <Env strength={1} />
      <ambientLight intensity={0.3} />
      <pointLight position={[2, 3, 4]} intensity={18} distance={14} color="#cfe6ff" />
      {/* the laser: a green cone focused down onto the bead */}
      <mesh position={[bx, 1.6 + by, 0]}>
        <coneGeometry args={[0.9, 3.2, 48, 1, true]} />
        <meshBasicMaterial color="#39ff7a" transparent opacity={0.13} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
      </mesh>
      <mesh position={[bx, 1.6 + by, 0]}>
        <coneGeometry args={[0.32, 3.2, 32, 1, true]} />
        <meshBasicMaterial color="#8cffb0" transparent opacity={0.22} depthWrite={false} blending={THREE.AdditiveBlending} side={THREE.DoubleSide} />
      </mesh>
      <Glow p={[bx, by, 0]} s={1.6} color="#5cff95" o={0.55} />
      <mesh position={[bx, by, 0]}>
        <sphereGeometry args={[0.32, 64, 48]} />
        <meshPhysicalMaterial color="#e8f6ff" roughness={0.02} transmission={1} thickness={0.6} ior={1.46} clearcoat={1} />
      </mesh>
      <mesh geometry={curve}>
        <meshBasicMaterial color="#F9D23C" toneMapped={false} />
      </mesh>
      <Motes t={t} box={[7, 5, 4]} c={[0, 0.2, -0.5]} color="#9fd4ff" size={0.012} o={0.7} n={140} />
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ trapped ions (T25)

export const IonScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov: number }> = ({ W, H, t, pos, look, fov }) => {
  const rod = useMemo(() => metal("#d8b25a", 0.25), []);
  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 45%, #14183a 0%, #05060f 75%)" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <Env strength={1.2} />
      <ambientLight intensity={0.2} />
      <pointLight position={[0, 2, 3]} intensity={14} distance={12} color="#c8d4ff" />
      {[
        [0.7, 0.7],
        [-0.7, 0.7],
        [0.7, -0.7],
        [-0.7, -0.7],
      ].map(([y, z], i) => (
        <mesh key={i} position={[0, y, z]} rotation={[0, 0, Math.PI / 2]} material={rod}>
          <cylinderGeometry args={[0.16, 0.16, 9, 40]} />
        </mesh>
      ))}
      {Array.from({ length: 6 }, (_, i) => {
        const x = (i - 2.5) * 0.62 + Math.sin(t * 2 + i) * 0.015;
        const pulse = 0.75 + 0.25 * Math.sin(t * 3 + i * 1.3);
        return (
          <group key={i}>
            <Glow p={[x, 0, 0]} s={0.9 * pulse} color="#7fb6ff" o={0.9} />
            <Glow p={[x, 0, 0]} s={0.35} color="#ffffff" o={1} />
          </group>
        );
      })}
      {/* a laser beam along the chain */}
      <mesh rotation={[0, 0, Math.PI / 2]}>
        <cylinderGeometry args={[0.025, 0.025, 10, 12]} />
        <meshBasicMaterial color="#6a7bff" transparent opacity={0.55} blending={THREE.AdditiveBlending} depthWrite={false} />
      </mesh>
      <Motes t={t} box={[8, 4, 4]} c={[0, 0, 0]} color="#aab8ff" size={0.01} o={0.4} />
    </ThreeCanvas>
  );
};

void sm;
