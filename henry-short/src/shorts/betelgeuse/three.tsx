import React, { useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import type { Layout } from "../../layout";

// Betelgeuse drawn live in three.js: a procedural boiling surface (the same palette as the Blender
// star, tools/blender/betelgeuse_world.py), darker toward the limb, a soft outer glow and a field of
// stars. Everything is a function of the frame passed in (no clock), so renders are deterministic.
// The camera is placed from the frame's own width, so the whole star always fits a 9:16 frame.

// 3D simplex noise: Ian McEwan, Ashima Arts (MIT licence), as widely reproduced.
const NOISE = /* glsl */ `
vec3 mod289(vec3 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 mod289(vec4 x){return x-floor(x*(1.0/289.0))*289.0;}
vec4 permute(vec4 x){return mod289(((x*34.0)+1.0)*x);}
vec4 taylorInvSqrt(vec4 r){return 1.79284291400159-0.85373472095314*r;}
float snoise(vec3 v){
  const vec2 C=vec2(1.0/6.0,1.0/3.0); const vec4 D=vec4(0.0,0.5,1.0,2.0);
  vec3 i=floor(v+dot(v,C.yyy)); vec3 x0=v-i+dot(i,C.xxx);
  vec3 g=step(x0.yzx,x0.xyz); vec3 l=1.0-g; vec3 i1=min(g.xyz,l.zxy); vec3 i2=max(g.xyz,l.zxy);
  vec3 x1=x0-i1+C.xxx; vec3 x2=x0-i2+C.yyy; vec3 x3=x0-D.yyy;
  i=mod289(i);
  vec4 p=permute(permute(permute(i.z+vec4(0.0,i1.z,i2.z,1.0))+i.y+vec4(0.0,i1.y,i2.y,1.0))+i.x+vec4(0.0,i1.x,i2.x,1.0));
  float n_=0.142857142857; vec3 ns=n_*D.wyz-D.xzx;
  vec4 j=p-49.0*floor(p*ns.z*ns.z); vec4 x_=floor(j*ns.z); vec4 y_=floor(j-7.0*x_);
  vec4 x=x_*ns.x+ns.yyyy; vec4 y=y_*ns.x+ns.yyyy; vec4 h=1.0-abs(x)-abs(y);
  vec4 b0=vec4(x.xy,y.xy); vec4 b1=vec4(x.zw,y.zw);
  vec4 s0=floor(b0)*2.0+1.0; vec4 s1=floor(b1)*2.0+1.0; vec4 sh=-step(h,vec4(0.0));
  vec4 a0=b0.xzyw+s0.xzyw*sh.xxyy; vec4 a1=b1.xzyw+s1.xzyw*sh.zzww;
  vec3 p0=vec3(a0.xy,h.x); vec3 p1=vec3(a0.zw,h.y); vec3 p2=vec3(a1.xy,h.z); vec3 p3=vec3(a1.zw,h.w);
  vec4 norm=taylorInvSqrt(vec4(dot(p0,p0),dot(p1,p1),dot(p2,p2),dot(p3,p3)));
  p0*=norm.x; p1*=norm.y; p2*=norm.z; p3*=norm.w;
  vec4 m=max(0.6-vec4(dot(x0,x0),dot(x1,x1),dot(x2,x2),dot(x3,x3)),0.0); m=m*m;
  return 42.0*dot(m*m,vec4(dot(p0,x0),dot(p1,x1),dot(p2,x2),dot(p3,x3)));
}
float fbm(vec3 p){float a=0.5,s=0.0;for(int i=0;i<6;i++){s+=a*snoise(p);p*=2.03;a*=0.62;}return s;}
vec3 hash3(vec3 p){
  p = vec3(dot(p,vec3(127.1,311.7,74.7)), dot(p,vec3(269.5,183.3,246.1)), dot(p,vec3(113.5,271.9,124.6)));
  return fract(sin(p)*43758.5453);
}
// Cellular (Worley) distance to the nearest feature point, the points drifting with t: the granules.
float cells(vec3 p, float t){
  vec3 i = floor(p), f = fract(p); float d = 1.5;
  for (int x=-1; x<=1; x++) for (int y=-1; y<=1; y++) for (int z=-1; z<=1; z++){
    vec3 g = vec3(float(x), float(y), float(z));
    vec3 o = hash3(i + g); o = 0.5 + 0.45*sin(t + 6.2831*o);
    d = min(d, length(g + o - f));
  }
  return d;
}
`;

const VERT = /* glsl */ `
varying vec3 vObj; varying vec3 vN; varying vec3 vV;
void main(){
  vObj = position;
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  vN = normalize(normalMatrix * normal);
  vV = normalize(-mv.xyz);
  gl_Position = projectionMatrix * mv;
}`;

const FRAG = /* glsl */ `
uniform float uTime; uniform float uDim; uniform float uHot;
varying vec3 vObj; varying vec3 vN; varying vec3 vV;
${NOISE}
vec3 ramp(float x){
  // Blender's ramp (linear colours): 0.3 dark red, 0.46 red, 0.6 orange, 0.78 pale gold.
  // uHot = 1 is the Sun: warm yellow-white (more green than this reads as lime on screen).
  vec3 c0 = mix(vec3(0.1,0.008,0.0), vec3(0.6,0.16,0.01), uHot);
  vec3 c1 = mix(vec3(0.62,0.09,0.005), vec3(0.95,0.36,0.04), uHot);
  vec3 c2 = mix(vec3(1.0,0.32,0.03), vec3(1.0,0.55,0.14), uHot);
  vec3 c3 = mix(vec3(1.0,0.68,0.28), vec3(1.0,0.8,0.5), uHot);
  if (x < 0.46) return mix(c0, c1, smoothstep(0.3, 0.46, x));
  if (x < 0.6) return mix(c1, c2, (x - 0.46) / 0.14);
  return mix(c2, c3, smoothstep(0.6, 0.78, x));
}
void main(){
  // The Blender recipe: big noise (0.8) plus small smooth cells (0.3), through the same ramp,
  // emission 1.7 with limb darkening, shown through a standard sRGB transform (Blender's "Standard").
  vec3 p = normalize(vObj) * 1.7;
  float big = 0.5 + 0.38*fbm(p + vec3(0.0, 0.0, uTime*0.12));
  float small = cells(p * 3.2, uTime*0.4);
  float x = 0.8*big + 0.3*small;
  float mu = clamp(dot(vN, vV), 0.0, 1.0);
  float limb = mix(1.0, 0.18, pow(1.0 - mu, 1.6));
  vec3 lin = ramp(x) * 1.55 * limb * uDim;
  vec3 c = clamp(lin, 0.0, 1.0);
  gl_FragColor = vec4(mix(c*12.92, 1.055*pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)), 1.0);
}`;

const GLOW_FRAG = /* glsl */ `
uniform vec3 uColor; uniform float uStrength; uniform float uInner;
varying vec2 vUv;
void main(){
  float d = length(vUv - 0.5) * 2.0;
  float a = d < uInner ? 1.0 : pow(max(0.0, 1.0 - (d - uInner) / (1.0 - uInner)), 2.6);
  gl_FragColor = vec4(uColor * a * uStrength, 1.0);
}`;
const GLOW_VERT = /* glsl */ `
varying vec2 vUv;
void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;

const FOV = 30; // vertical, degrees

type V3 = [number, number, number];

/** Distance at which a sphere of radius r fills `frac` of the frame's width. */
export const fitDistance = (
  r: number,
  frac: number,
  aspect: number,
  fov = FOV,
) => {
  const half = Math.atan(Math.tan(((fov / 2) * Math.PI) / 180) * aspect);
  return r / Math.sin(frac * half);
};

// The camera, set from props on every frame (nothing in the canvas animates on its own).
const Rig: React.FC<{ pos: V3; look: V3; fov: number }> = ({
  pos,
  look,
  fov,
}) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.set(...pos);
  camera.fov = fov;
  const d = Math.hypot(...pos);
  camera.near = Math.max(0.01, d * 0.002); // scales with distance: the scale shot pulls back ~1000x
  camera.far = d * 4 + 3000;
  camera.lookAt(...look);
  camera.updateProjectionMatrix();
  return null;
};

// Soft round particles: per-point position, colour, alpha and size, set from JS each frame.
const PT_VERT = /* glsl */ `
attribute float aSize; attribute float aAlpha; attribute vec3 aColor;
uniform float uScale;
varying float vAlpha; varying vec3 vColor;
void main(){
  vec4 mv = modelViewMatrix * vec4(position, 1.0);
  gl_PointSize = aSize * uScale / -mv.z;
  vAlpha = aAlpha; vColor = aColor;
  gl_Position = projectionMatrix * mv;
}`;
const PT_FRAG = /* glsl */ `
varying float vAlpha; varying vec3 vColor;
void main(){
  float r = length(gl_PointCoord - 0.5) * 2.0;
  float a = pow(max(0.0, 1.0 - r), 1.6) * vAlpha;
  gl_FragColor = vec4(vColor, a);
}`;

type Pt = { p: V3; c: V3; a: number; s: number };
const Particles: React.FC<{ pts: Pt[]; additive?: boolean }> = ({
  pts,
  additive,
}) => {
  const n = pts.length;
  const { geo, uniforms } = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute(
      "position",
      new THREE.BufferAttribute(new Float32Array(n * 3), 3),
    );
    g.setAttribute(
      "aColor",
      new THREE.BufferAttribute(new Float32Array(n * 3), 3),
    );
    g.setAttribute("aAlpha", new THREE.BufferAttribute(new Float32Array(n), 1));
    g.setAttribute("aSize", new THREE.BufferAttribute(new Float32Array(n), 1));
    return { geo: g, uniforms: { uScale: { value: 1 } } };
  }, [n]);
  const size = useThree((s) => s.size);
  const cam = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  const dpr = useThree((s) => s.viewport.dpr);
  uniforms.uScale.value =
    (size.height * dpr) / (2 * Math.tan(((cam.fov / 2) * Math.PI) / 180));
  const P = geo.getAttribute("position") as THREE.BufferAttribute;
  const C = geo.getAttribute("aColor") as THREE.BufferAttribute;
  const A = geo.getAttribute("aAlpha") as THREE.BufferAttribute;
  const S = geo.getAttribute("aSize") as THREE.BufferAttribute;
  pts.forEach((q, i) => {
    P.setXYZ(i, ...q.p);
    C.setXYZ(i, ...q.c);
    A.setX(i, q.a);
    S.setX(i, q.s);
  });
  P.needsUpdate = C.needsUpdate = A.needsUpdate = S.needsUpdate = true;
  geo.computeBoundingSphere();
  return (
    <points geometry={geo} frustumCulled={false}>
      <shaderMaterial
        vertexShader={PT_VERT}
        fragmentShader={PT_FRAG}
        uniforms={uniforms}
        transparent
        depthWrite={false}
        blending={additive ? THREE.AdditiveBlending : THREE.NormalBlending}
      />
    </points>
  );
};

const seeded = (seed: number) => {
  let s = seed;
  return () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
};

const Star: React.FC<{ t: number; r: number; dim: number; hot?: number }> = ({
  t,
  r,
  dim,
  hot = 0,
}) => {
  const uniforms = useMemo(
    () => ({ uTime: { value: 0 }, uDim: { value: 1 }, uHot: { value: 0 } }),
    [],
  );
  uniforms.uTime.value = t / 30;
  uniforms.uDim.value = dim;
  uniforms.uHot.value = hot;
  return (
    <mesh rotation={[0.25, t * 0.0015, 0.1]} scale={r}>
      <sphereGeometry args={[1, 128, 96]} />
      <shaderMaterial
        vertexShader={VERT}
        fragmentShader={FRAG}
        uniforms={uniforms}
      />
    </mesh>
  );
};

// A camera-facing disc around a body, added on top of what is behind it: its glow.
const Glow: React.FC<{
  r: number;
  color: V3;
  strength: number;
  at?: V3;
  spread?: number;
}> = ({ r, color, strength, at = [0, 0, 0], spread = 3.2 }) => {
  const camera = useThree((s) => s.camera);
  const uniforms = useMemo(
    () => ({
      uColor: { value: new THREE.Color() },
      uStrength: { value: 1 },
      uInner: { value: 0.3 },
    }),
    [],
  );
  uniforms.uColor.value.setRGB(...color);
  uniforms.uStrength.value = strength;
  uniforms.uInner.value = 1 / spread;
  return (
    <mesh
      position={at}
      quaternion={camera.quaternion}
      scale={r * spread}
      renderOrder={-1}
    >
      <planeGeometry args={[2, 2]} />
      <shaderMaterial
        vertexShader={GLOW_VERT}
        fragmentShader={GLOW_FRAG}
        uniforms={uniforms}
        transparent
        depthWrite={false}
        blending={THREE.AdditiveBlending}
      />
    </mesh>
  );
};

const Sky: React.FC = () => {
  const geo = useMemo(() => {
    let s = 7;
    const rnd = () => ((s = (s * 16807) % 2147483647) - 1) / 2147483646;
    const n = 1800;
    const pos = new Float32Array(n * 3);
    const col = new Float32Array(n * 3);
    for (let i = 0; i < n; i++) {
      const u = rnd() * 2 - 1;
      const a = rnd() * Math.PI * 2;
      const q = Math.sqrt(1 - u * u);
      pos.set([q * Math.cos(a), u, q * Math.sin(a)], i * 3);
      const b = 0.25 + 0.75 * rnd() ** 3;
      col.set([b * 0.9, b * 0.93, b], i * 3);
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.BufferAttribute(pos, 3));
    g.setAttribute("color", new THREE.BufferAttribute(col, 3));
    return g;
  }, []);
  // A unit sphere of stars centred on the camera, pushed out past everything else in the scene, so it
  // stays a backdrop however far the camera pulls back (the scale shot goes ~1000x).
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  return (
    <points
      geometry={geo}
      position={camera.position}
      scale={camera.far * 0.6}
      frustumCulled={false}
    >
      <pointsMaterial size={2.2} sizeAttenuation={false} vertexColors />
    </points>
  );
};

type Box = { x: number; y: number; w: number; h: number };

// One canvas over a stage-space box. ThreeCanvas wants whole pixels: round up so it still covers it.
const Canvas3: React.FC<{
  L: Layout;
  box: Box;
  children: (aspect: number) => React.ReactNode;
}> = ({ L, box, children }) => {
  const w = Math.ceil(box.w);
  const h = Math.ceil(box.h);
  return (
    <div
      style={{
        position: "absolute",
        left: box.x,
        top: box.y,
        width: w,
        height: h,
      }}
    >
      <ThreeCanvas
        width={w}
        height={h}
        dpr={L.vertical ? 1.3 : 1}
        style={{ background: "#020104" }}
      >
        {children(w / h)}
      </ThreeCanvas>
    </div>
  );
};

const STAR_GLOW: V3 = [1.0, 0.42, 0.12];

// Betelgeuse, whole, framed for the layout: `fill` is the share of the frame's width the disc takes.
export const ThreeStar: React.FC<{
  L: Layout;
  t: number;
  fill: number;
  box: Box;
  dim?: number;
  /** 0-1: a dark dust cloud over the southern part of the disc only (NASA20, M21). */
  dust?: number;
}> = ({ L, t, fill, box, dim = 1, dust = 0 }) => (
  <Canvas3 L={L} box={box}>
    {(aspect) => (
      <>
        <Rig
          pos={[0, 0, fitDistance(1, fill, aspect)]}
          look={[0, 0, 0]}
          fov={FOV}
        />
        <Sky />
        <Glow r={1} color={STAR_GLOW} strength={0.55} />
        <Star t={t} r={1} dim={dim} />
        {dust > 0 ? (
          <Particles
            pts={DUST.map((q) => ({
              p: [q.p[0] + 0.03 * Math.sin(t / 40 + q.k), q.p[1], q.p[2]],
              c: [0.06, 0.03, 0.02],
              a: dust * q.a,
              s: q.s,
            }))}
          />
        ) : null}
      </>
    )}
  </Canvas3>
);

// The dust cloud: in front of the lower (southern) part of the disc, a little to the left (southeast).
const DUST = (() => {
  const rnd = seeded(23);
  return Array.from({ length: 420 }, () => {
    const a = rnd() * Math.PI * 2;
    const r = Math.sqrt(rnd());
    return {
      p: [
        -0.12 + 0.62 * r * Math.cos(a),
        -0.55 + 0.32 * r * Math.sin(a),
        1.05,
      ] as V3,
      a: 0.6 * (1 - r * 0.55),
      s: 0.25 + 0.3 * rnd(),
      k: rnd() * 6,
    };
  });
})();

// The Sun beside Betelgeuse at true scale (Betelgeuse ~750 solar radii, J20/ANU). The camera pulls
// back from the Sun until Betelgeuse fits the frame whole; the Sun holds its place on screen, and
// SunRing marks it once it is too small to see. `k` is 0 at the start of the pull-back, 1 at the end.
const R_BET = 750;
const scaleCamera = (k: number, aspect: number) => {
  const e = k * k * (3 - 2 * k);
  const dEnd = fitDistance(R_BET, 0.88, aspect) * 1.02;
  const dStart = fitDistance(1, 0.6, aspect); // the Sun whole, 60% of the frame's width
  const dist = Math.exp(
    Math.log(dStart) + (Math.log(dEnd) - Math.log(dStart)) * e,
  );
  const up = ((6.5 * Math.PI) / 180) * e; // the Sun ends a little above frame centre
  return {
    dist,
    pos: [0, 0, dist] as V3,
    look: [0, -dist * Math.tan(up), 0] as V3,
  };
};

export const ThreeScale: React.FC<{
  L: Layout;
  t: number;
  k: number;
  box: Box;
}> = ({ L, t, k, box }) => (
  <Canvas3 L={L} box={box}>
    {(aspect) => {
      const c = scaleCamera(k, aspect);
      return (
        <>
          <Rig pos={c.pos} look={c.look} fov={FOV} />
          <Sky />
          <Glow
            r={R_BET}
            at={[0, -1.15 * R_BET, 0]}
            color={STAR_GLOW}
            strength={0.22} // softer: up close to the Sun it would otherwise tint the whole sky
          />
          <Star t={t} r={1} dim={1} hot={1} />
          <group position={[0, -1.15 * R_BET, 0]}>
            <Star t={t} r={R_BET} dim={1} />
          </group>
        </>
      );
    }}
  </Canvas3>
);

/** Where the Sun is on screen in ThreeScale (stage coordinates) and its radius there. */
export const sunOnScreen = (k: number, box: Box) => {
  const w = Math.ceil(box.w);
  const h = Math.ceil(box.h);
  const c = scaleCamera(k, w / h);
  const cam = new THREE.PerspectiveCamera(FOV, w / h, 0.01, 1e6);
  cam.position.set(...c.pos);
  cam.lookAt(...c.look);
  cam.updateMatrixWorld();
  const p = new THREE.Vector3(0, 0, 0).project(cam);
  const half = Math.tan(((FOV / 2) * Math.PI) / 180);
  return {
    x: box.x + ((p.x + 1) / 2) * w,
    y: box.y + ((1 - p.y) / 2) * h,
    r: (Math.tan(Math.asin(1 / c.dist)) / half) * (h / 2),
  };
};

// Hot gas leaving the southeast limb (lower left as seen), drifting out and cooling from gold to
// dark dust (NASA20). One take: `t` counts frames from the start of the outburst. Sizes illustrative.
const PLUME = (() => {
  const rnd = seeded(11);
  const g = () => (rnd() + rnd() + rnd() - 1.5) * 0.8;
  const o = new THREE.Vector3(-0.62, -0.7, 0.35).normalize();
  return Array.from({ length: 700 }, () => {
    const d = o
      .clone()
      .add(new THREE.Vector3(g() * 0.85, g() * 0.85, g() * 0.4))
      .normalize();
    return {
      t0: rnd() * 90,
      d,
      v: 0.22 + 0.4 * rnd(),
      s: 0.12 + 0.2 * rnd(),
    };
  });
})();
const PLUME_O = new THREE.Vector3(-0.62, -0.7, 0.35).normalize();

export const ThreeBurst: React.FC<{ L: Layout; t: number; box: Box }> = ({
  L,
  t,
  box,
}) => {
  // Two passes: the hot gas glows (added light), the cooled dust darkens what is behind it.
  const hot: Pt[] = [];
  const cool: Pt[] = [];
  for (const q of PLUME) {
    const age = (t - q.t0) / 30;
    const p = PLUME_O.clone().addScaledVector(q.d, q.v * Math.max(0, age));
    const heat = Math.max(0, 1 - age / 3.2);
    const on = age > 0 ? Math.min(1, age * 4) : 0;
    const s = q.s * (1 + 0.5 * Math.max(0, age));
    hot.push({
      p: [p.x, p.y, p.z],
      c: [1.0, 0.42 + 0.25 * heat, 0.1 + 0.1 * heat],
      a: on * heat * 0.16,
      s,
    });
    cool.push({
      p: [p.x, p.y, p.z],
      c: [0.2, 0.1, 0.06], // dust faintly lit by the star, so it reads against black space
      a: on * (1 - heat) * 0.55,
      s,
    });
  }
  const look: V3 = [-0.55, -0.65, 0];
  return (
    <Canvas3 L={L} box={box}>
      {(aspect) => {
        const d = fitDistance(2.35, 1, aspect, 36);
        return (
          <>
            <Rig
              pos={[look[0] + 0.15, look[1] + 0.1, d - 0.02 * t]}
              look={look}
              fov={36}
            />
            <Sky />
            <Glow r={1} color={STAR_GLOW} strength={0.5} />
            <Star t={t} r={1} dim={1} />
            <Particles pts={cool} />
            <Particles pts={hot} additive />
          </>
        );
      }}
    </Canvas3>
  );
};

// The companion on its (schematic) orbit inside the outer atmosphere, a trail of dense gas behind it
// (NASA26). `view`: "above" shows the whole orbit; "low" is nearly edge-on, the companion crossing.
const RING = (() => {
  const g = new THREE.BufferGeometry();
  g.setFromPoints(
    Array.from(
      { length: 160 },
      (_, i) =>
        new THREE.Vector3(
          1.9 * Math.cos((i / 160) * 2 * Math.PI),
          0,
          1.9 * Math.sin((i / 160) * 2 * Math.PI),
        ),
    ),
  );
  return g;
})();

export const ThreeOrbit: React.FC<{
  L: Layout;
  t: number;
  box: Box;
  view?: "above" | "low";
  fill?: number;
  /** Only suspected: the companion a faint, pulsing glow, no wake. */
  ghost?: boolean;
  /** Fix the companion's place on its orbit (degrees) instead of moving it with t. */
  angle?: number;
}> = ({ L, t, box, view = "above", fill = 0.84, ghost = false, angle }) => {
  const th = ((angle ?? 200 - 0.45 * t) * Math.PI) / 180;
  const comp: V3 = [1.9 * Math.cos(th), 0, 1.9 * Math.sin(th)];
  const wake: Pt[] = Array.from({ length: ghost ? 0 : 56 }, (_, i) => {
    const a = th + ((4 + i * 3.2) * Math.PI) / 180;
    const r = 1.9 + i * 0.012;
    return {
      p: [r * Math.cos(a), 0, r * Math.sin(a)],
      c: [0.95, 0.32, 0.1],
      a: 0.55 * (1 - i / 56),
      s: 0.1 + i * 0.012,
    };
  });
  const dir = view === "above" ? [0, 0.8, 1] : [0, 0.16, 1];
  const n = Math.hypot(dir[0], dir[1], dir[2]);
  return (
    <Canvas3 L={L} box={box}>
      {(aspect) => {
        const d = fitDistance(2.45, fill, aspect, 40);
        return (
          <>
            <Rig
              pos={[(dir[0] / n) * d, (dir[1] / n) * d, (dir[2] / n) * d]}
              look={[0, 0, 0]}
              fov={40}
            />
            <Sky />
            <Glow r={1} color={STAR_GLOW} strength={0.28} spread={2.7} />
            <Glow r={1} color={STAR_GLOW} strength={0.5} />
            <lineLoop geometry={RING}>
              <lineBasicMaterial color="#9cc7ff" transparent opacity={0.22} />
            </lineLoop>
            <Star t={t} r={1} dim={1} />
            <Particles pts={wake} additive />
            {ghost ? null : (
              <mesh position={comp} scale={0.055}>
                <sphereGeometry args={[1, 24, 16]} />
                <meshBasicMaterial color="#eef4ff" />
              </mesh>
            )}
            <Glow
              r={0.055}
              at={comp}
              color={[0.55, 0.72, 1.0]}
              strength={ghost ? 0.35 + 0.25 * Math.sin(t / 6) : 1.1}
              spread={ghost ? 6 : 4.5}
            />
          </>
        );
      }}
    </Canvas3>
  );
};

// A supernova as people imagined it (always labelled so on screen): the star blazes white, then a
// shell of hot gas blows outward, cooling from blue-white to orange. Nothing in it is measured.
// `t` counts frames from the flash (negative before it). The camera backs off as the shell grows,
// so the whole of it stays in the frame.
const SHELL = (() => {
  const rnd = seeded(41);
  const g = () => rnd() + rnd() + rnd() - 1.5;
  return Array.from({ length: 2400 }, () => {
    const d = new THREE.Vector3(g(), g(), g()).normalize();
    return { d, w: rnd() ** 2.2, lag: rnd() * 0.18, s: 0.05 + 0.07 * rnd() };
  });
})();

export const ThreeNova: React.FC<{ L: Layout; t: number; box: Box }> = ({
  L,
  t,
  box,
}) => {
  const s = Math.max(0, t) / 30;
  // Rises over 8 frames rather than in one, so the screen never jumps from dark to white.
  const flash = t < 0 ? 0 : Math.min(1, t / 8) * Math.exp(-s * 2.2);
  const r = 1 + 2.4 * (1 - Math.exp(-s * 0.9));
  const heat = Math.exp(-s * 0.8);
  const shell: Pt[] = SHELL.map((q) => {
    const p = q.d.clone().multiplyScalar(r * (1 - q.lag));
    return {
      p: [p.x, p.y, p.z],
      c: [1.0, 0.45 + 0.5 * heat, 0.15 + 0.85 * heat],
      a: t < 0 ? 0 : q.w * 0.5 * (0.35 + 0.65 * heat) * Math.min(1, s * 5),
      s: q.s * (1 + s * 0.35),
    };
  });
  return (
    <Canvas3 L={L} box={box}>
      {(aspect) => {
        const d = Math.max(
          fitDistance(1, 0.62, aspect),
          fitDistance(r * 1.12, 0.95, aspect),
        );
        return (
          <>
            <Rig pos={[0, 0, d]} look={[0, 0, 0]} fov={FOV} />
            <Sky />
            <Glow r={1} color={STAR_GLOW} strength={0.55 + 0.6 * flash} />
            <Glow
              r={1}
              color={[0.85, 0.9, 1.0]}
              strength={1.3 * flash}
              spread={5}
            />
            <Star t={t} r={1} dim={1 + 1.6 * flash} />
            <Particles pts={shell} additive />
          </>
        );
      }}
    </Canvas3>
  );
};

/** Where the companion is on screen in ThreeOrbit (box coordinates), with the same camera. */
export const companionOnScreen = (
  angle: number,
  box: Box,
  view: "above" | "low" = "above",
  fill = 0.84,
) => {
  const w = Math.ceil(box.w);
  const h = Math.ceil(box.h);
  const th = (angle * Math.PI) / 180;
  const dir = new THREE.Vector3(
    0,
    view === "above" ? 0.8 : 0.16,
    1,
  ).normalize();
  const cam = new THREE.PerspectiveCamera(40, w / h, 0.01, 1e5);
  cam.position.copy(dir.multiplyScalar(fitDistance(2.45, fill, w / h, 40)));
  cam.lookAt(0, 0, 0);
  cam.updateMatrixWorld();
  const p = new THREE.Vector3(
    1.9 * Math.cos(th),
    0,
    1.9 * Math.sin(th),
  ).project(cam);
  return { x: box.x + ((p.x + 1) / 2) * w, y: box.y + ((1 - p.y) / 2) * h };
};
