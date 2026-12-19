import React, { useEffect, useLayoutEffect, useMemo, useState } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { continueRender, delayRender, random, staticFile } from "remotion";
import * as THREE from "three";

// 3D illustrations for the solar storm + Vikings short. Two worlds:
//  - Globe: Earth from orbit, textured with NASA's Blue Marble (July), lit by the Sun from one side
//    (no city lights: the story is 1859 and the year 1000). It can show an aurora band spreading
//    south, a stream of particles from the Sun, a sailing route and glowing place markers.
//  - Wood: a log end in a dark studio, its growth rings drawn from a seeded list of ring widths, so
//    every ring's radius is known and a ring can be lit, and the rings out to the bark counted.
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

const Rig: React.FC<{ pos: V3; look: V3; fov: number; far?: number }> = ({ pos, look, fov, far = 20000 }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  useLayoutEffect(() => {
    camera.position.set(...pos);
    camera.fov = fov;
    camera.near = 0.05;
    camera.far = far;
    camera.lookAt(...look);
    camera.updateProjectionMatrix();
  });
  return null;
};

export const toScreen = (W: number, H: number, pos: V3, look: V3, fov: number, p: V3): [number, number] => {
  const cam = new THREE.PerspectiveCamera(fov, W / H, 0.05, 20000);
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

const STAR_N = 2600;
const StarField: React.FC<{ r?: number }> = ({ r = 6000 }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    const p = new Float32Array(STAR_N * 3);
    const c = new Float32Array(STAR_N * 3);
    for (let i = 0; i < STAR_N; i++) {
      const u = random(`sv-su-${i}`) * 2 - 1;
      const a = random(`sv-sa-${i}`) * Math.PI * 2;
      const s = Math.sqrt(1 - u * u);
      p.set([Math.cos(a) * s * r, u * r, Math.sin(a) * s * r], i * 3);
      const b = 0.35 + 0.65 * Math.pow(random(`sv-sb-${i}`), 3);
      const warm = random(`sv-sw-${i}`);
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

// ------------------------------------------------------------------ the globe

export const EARTH_R = 100;
/** A point on (or above) the globe: lon/lat in degrees, r in globe units. Lon 0 faces +z. */
export const surf = (lon: number, lat: number, r = EARTH_R): V3 => {
  const la = (lat * Math.PI) / 180,
    lo = (lon * Math.PI) / 180;
  return [r * Math.cos(la) * Math.sin(lo), r * Math.sin(la), r * Math.cos(la) * Math.cos(lo)];
};
const vec = (p: V3) => new THREE.Vector3(...p);

const EARTH_VERT = `varying vec2 vUv; varying vec3 vNw;
void main(){ vUv = uv; vNw = normalize((modelMatrix * vec4(normal,0.0)).xyz); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0); }`;
// Day side lit by the Sun, a soft terminator, and a dim, blue-grey night side (moonlight), so the
// night side still shows land without any modern city lights.
const EARTH_FRAG = `uniform sampler2D map; uniform vec3 sun; uniform float night; varying vec2 vUv; varying vec3 vNw;
void main(){ vec3 c = texture2D(map, vUv).rgb; float d = dot(normalize(vNw), normalize(sun));
  float day = smoothstep(-0.12, 0.25, d);
  vec3 lit = c * (0.25 + 0.95 * max(d, 0.0)) * 1.08;
  vec3 dark = c * vec3(0.20, 0.24, 0.34) * night;
  gl_FragColor = vec4(mix(dark, lit, day), 1.0); }`;

const ATMO_VERT = `varying vec3 vN; varying vec3 vV;
void main(){ vec4 mv = modelViewMatrix * vec4(position,1.0); vN = normalize(normalMatrix*normal); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`;
const ATMO_FRAG = `uniform vec3 c; uniform float k; varying vec3 vN; varying vec3 vV;
void main(){ float f = pow(1.0 - abs(dot(vN, vV)), 3.2); gl_FragColor = vec4(c * f * k, f * k); }`;

// The aurora: a glowing shell whose brightness follows geomagnetic latitude. `edge` is the lowest
// geomagnetic latitude the band reaches (degrees); curtains ripple along longitude with time.
// Only drawn on the night side. Pole: the geomagnetic north pole, roughly where it was in 1859.
const AURORA_VERT = `varying vec3 vP; varying vec3 vNw; varying vec3 vV;
void main(){ vP = normalize(position); vNw = normalize((modelMatrix*vec4(normal,0.0)).xyz); vec4 mv = modelViewMatrix*vec4(position,1.0); vV = normalize(-mv.xyz); gl_Position = projectionMatrix*mv; }`;
const AURORA_FRAG = `uniform vec3 pole; uniform vec3 sun; uniform float edge; uniform float t; uniform float k; varying vec3 vP; varying vec3 vNw; varying vec3 vV;
void main(){
  float glat = degrees(asin(clamp(dot(vP, normalize(pole)), -1.0, 1.0)));
  float top = 72.0;
  float inBand = smoothstep(edge - 3.0, edge + 2.0, glat) * (1.0 - smoothstep(top - 4.0, top + 2.0, glat));
  vec3 e = normalize(cross(normalize(pole), vec3(0.0,1.0,0.0)) + vec3(1e-4));
  vec3 n2 = normalize(cross(normalize(pole), e));
  float lon = atan(dot(vP, n2), dot(vP, e));
  float curt = 0.55 + 0.45 * sin(lon * 23.0 + t * 1.7) * sin(lon * 7.0 - t * 0.9 + glat * 0.15);
  float lowEdge = exp(-pow((glat - edge - 3.0) / 5.0, 2.0));
  float dark = 1.0 - smoothstep(-0.25, 0.15, dot(normalize(vNw), normalize(sun)));
  float rim = 0.6 + 0.8 * pow(1.0 - abs(dot(normalize(vNw), vV)), 1.5);
  float a = inBand * (0.35 + 0.65 * curt) * dark * k * rim;
  vec3 green = vec3(0.30, 1.0, 0.55);
  vec3 red = vec3(1.0, 0.25, 0.35);
  vec3 col = mix(green, red, 0.55 * (1.0 - lowEdge) * smoothstep(edge + 8.0, top, glat) + 0.35 * lowEdge * step(edge, 40.0));
  gl_FragColor = vec4(col * a, a);
}`;

export type Marker = { lon: number; lat: number; color?: string; s?: number; o?: number };

export const Globe: React.FC<{
  W: number;
  H: number;
  pos: V3;
  look: V3;
  fov?: number;
  t: number;
  sun?: V3; // direction to the Sun
  night?: number;
  aurora?: number; // 0..1 brightness
  auroraEdge?: number; // lowest geomagnetic latitude of the band
  particles?: number; // 0..1, a stream from the Sun hitting the dayside
  pulse?: number; // 0..1 flash of the upper air where particles hit
  route?: { from: [number, number]; to: [number, number]; draw: number };
  markers?: Marker[];
  spin?: number;
}> = ({ W, H, pos, look, fov = 40, t, sun = [1, 0.25, 0.4], night = 1, aurora = 0, auroraEdge = 60, particles = 0, pulse = 0, route, markers = [], spin = 0 }) => {
  const tex = useTex("img/solar-storm-vikings/blue-marble-july.jpg");
  const sunV = useMemo(() => new THREE.Vector3(...sun).normalize(), [sun]);
  const earth = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: EARTH_VERT,
        fragmentShader: EARTH_FRAG,
        uniforms: { map: { value: null }, sun: { value: new THREE.Vector3(1, 0, 0) }, night: { value: 1 } },
      }),
    [],
  );
  earth.uniforms.map.value = tex;
  earth.uniforms.sun.value = sunV;
  earth.uniforms.night.value = night;
  const atmo = useMemo(
    () => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#5aa0ff") }, k: { value: 1.2 } }, transparent: true, blending: THREE.AdditiveBlending, side: THREE.BackSide, depthWrite: false }),
    [],
  );
  const rim = useMemo(
    () => new THREE.ShaderMaterial({ vertexShader: ATMO_VERT, fragmentShader: ATMO_FRAG, uniforms: { c: { value: new THREE.Color("#3f7fe0") }, k: { value: 0.5 } }, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false }),
    [],
  );
  rim.uniforms.k.value = 0.5 + 1.6 * pulse;
  rim.uniforms.c.value = new THREE.Color(pulse > 0 ? "#7fd0ff" : "#3f7fe0");
  const pole = useMemo(() => vec(surf(-68, 78, 1)), []);
  const aur = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: AURORA_VERT,
        fragmentShader: AURORA_FRAG,
        uniforms: { pole: { value: pole }, sun: { value: new THREE.Vector3(1, 0, 0) }, edge: { value: 60 }, t: { value: 0 }, k: { value: 0 } },
        transparent: true,
        blending: THREE.AdditiveBlending,
        depthWrite: false,
      }),
    [pole],
  );
  aur.uniforms.sun.value = sunV;
  aur.uniforms.edge.value = auroraEdge;
  aur.uniforms.t.value = t;
  aur.uniforms.k.value = aurora * 1.4;

  // Particle streaks: parallel to the Sun's direction, ending on the dayside air.
  const streaks = useMemo(
    () =>
      Array.from({ length: 220 }, (_, i) => {
        const a = random(`sv-pa-${i}`) * Math.PI * 2;
        const r = Math.sqrt(random(`sv-pr-${i}`)) * EARTH_R * 1.3;
        return { a, r, t0: random(`sv-pt-${i}`) * 3, len: 30 + 60 * random(`sv-pl-${i}`), b: 0.5 + 0.5 * random(`sv-pb-${i}`) };
      }),
    [],
  );
  const s = sunV.clone();
  const up = Math.abs(s.y) > 0.9 ? new THREE.Vector3(1, 0, 0) : new THREE.Vector3(0, 1, 0);
  const e1 = new THREE.Vector3().crossVectors(s, up).normalize();
  const e2 = new THREE.Vector3().crossVectors(s, e1).normalize();
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), s);

  const routePts = useMemo(() => {
    if (!route) return [] as THREE.Vector3[];
    const a = vec(surf(route.from[0], route.from[1], 1));
    const b = vec(surf(route.to[0], route.to[1], 1));
    const n = 80;
    return Array.from({ length: n + 1 }, (_, i) => {
      const u = i / n;
      const p = a.clone().lerp(b, u).normalize();
      return p.multiplyScalar(EARTH_R * (1.006 + 0.05 * Math.sin(Math.PI * u)));
    });
  }, [route?.from[0], route?.from[1], route?.to[0], route?.to[1]]); // eslint-disable-line react-hooks/exhaustive-deps

  return (
    <ThreeCanvas width={W} height={H} dpr={1} style={{ position: "absolute", inset: 0, background: "#000" }}>
      <Rig pos={pos} look={look} fov={fov} />
      <StarField />
      <group rotation={[0, -Math.PI / 2 + spin, 0]}>
        <mesh material={earth}>
          <sphereGeometry args={[EARTH_R, 192, 144]} />
        </mesh>
      </group>
      <mesh material={rim}>
        <sphereGeometry args={[EARTH_R * 1.002, 96, 72]} />
      </mesh>
      <mesh material={atmo}>
        <sphereGeometry args={[EARTH_R * 1.035, 96, 72]} />
      </mesh>
      {aurora > 0 ? (
        <mesh material={aur}>
          <sphereGeometry args={[EARTH_R * 1.012, 192, 144]} />
        </mesh>
      ) : null}
      {particles > 0
        ? streaks.map((p, i) => {
            const tt = (((t * 1.3 - p.t0) % 3) + 3) % 3;
            const travel = 520 * (1 - tt / 1.2);
            if (travel < -10) return null;
            // where the streak's line meets the near side of the sphere (or passes it)
            const off = e1.clone().multiplyScalar(Math.cos(p.a) * p.r).add(e2.clone().multiplyScalar(Math.sin(p.a) * p.r));
            const hitD = p.r < EARTH_R * 1.03 ? Math.sqrt(Math.max(0, (EARTH_R * 1.03) ** 2 - p.r * p.r)) : -400;
            const headD = Math.max(hitD, travel);
            const head = off.clone().add(s.clone().multiplyScalar(headD));
            const tail = head.clone().add(s.clone().multiplyScalar(p.len));
            const mid = head.clone().add(tail).multiplyScalar(0.5);
            const o = particles * p.b * (headD === hitD ? Math.max(0, 1 - (hitD - travel) / 60) : 1);
            if (o <= 0.01) return null;
            return (
              <group key={i}>
                <mesh position={[mid.x, mid.y, mid.z]} quaternion={q}>
                  <cylinderGeometry args={[0.25, 0.25, p.len, 5, 1, true]} />
                  <meshBasicMaterial color="#9fe6ff" transparent opacity={o * 0.8} blending={THREE.AdditiveBlending} depthWrite={false} />
                </mesh>
                {headD === hitD ? <Glow p={[head.x, head.y, head.z]} s={6} color="#bff0ff" o={o} /> : null}
              </group>
            );
          })
        : null}
      {route && route.draw > 0 ? (
        <>
          {routePts.slice(0, Math.max(2, Math.round(route.draw * (routePts.length - 1)) + 1)).map((p, i, arr) =>
            i % 3 === 2 || i === arr.length - 1 ? null : (
              <Glow key={i} p={[p.x, p.y, p.z]} s={1.6} color="#f9d23c" o={0.95} />
            ),
          )}
          {(() => {
            const p = routePts[Math.round(route.draw * (routePts.length - 1))];
            return <Glow p={[p.x, p.y, p.z]} s={7} color="#fff2b0" o={0.9} />;
          })()}
        </>
      ) : null}
      {markers.map((m, i) => {
        const p = surf(m.lon, m.lat, EARTH_R * 1.008);
        return (
          <group key={i}>
            <Glow p={p} s={(m.s ?? 1) * 4} color={m.color ?? "#f9d23c"} o={m.o ?? 1} />
            <Glow p={p} s={(m.s ?? 1) * 12} color={m.color ?? "#f9d23c"} o={0.35 * (m.o ?? 1)} />
          </group>
        );
      })}
    </ThreeCanvas>
  );
};

// ------------------------------------------------------------------ the log end

// Ring widths from the bark inwards (index 0 = the outermost ring, the "waney edge"). Seeded, so the
// same log is drawn every frame; a few narrow years mimic real growth. The ring of 993 sits at index
// 28 (K21: ring -28 is 993 when the waney edge, ring 0, is 1021).
export const RINGS = 64;
export const RING_993 = 28;
const ringWidths = (seed: string) =>
  Array.from({ length: RINGS }, (_, i) => {
    const r = random(`${seed}-w-${i}`);
    const narrow = random(`${seed}-n-${i}`) < 0.12 ? 0.45 : 1;
    return (0.7 + 0.6 * r) * narrow * (1 + i * 0.012);
  });
/** Outer radius of each ring (index from the bark), log radius 1. */
export const ringRadii = (seed: string) => {
  const w = ringWidths(seed);
  const total = w.reduce((a, b) => a + b, 0) / 0.97; // pith region ~3%
  const out: number[] = [];
  let r = 1;
  for (let i = 0; i < RINGS; i++) {
    out.push(r);
    r -= w[i] / total;
  }
  return out; // out[i] = outer edge of ring i; inner edge = out[i+1] (or ~0.03 for the last)
};

const woodTexture = (seed: string, wob: number) => {
  const N = 2048;
  const c = document.createElement("canvas");
  c.width = c.height = N;
  const g = c.getContext("2d")!;
  const R = ringRadii(seed);
  const cx = N / 2,
    cy = N / 2,
    s = N / 2;
  g.fillStyle = "#3b2414";
  g.fillRect(0, 0, N, N);
  const wobble = (a: number, i: number) => 1 + wob * (0.012 * Math.sin(3 * a + i * 0.2) + 0.008 * Math.sin(5 * a + 1.3) + 0.004 * Math.sin(11 * a + i));
  const path = (r: number, i: number) => {
    g.beginPath();
    for (let k = 0; k <= 360; k++) {
      const a = (k / 360) * Math.PI * 2;
      const rr = r * s * wobble(a, i);
      const x = cx + Math.cos(a) * rr,
        y = cy + Math.sin(a) * rr;
      if (k === 0) g.moveTo(x, y);
      else g.lineTo(x, y);
    }
    g.closePath();
  };
  // each ring: pale earlywood filling it, a darker latewood band at its outer edge
  for (let i = 0; i < RINGS; i++) {
    const outer = R[i];
    const inner = i + 1 < RINGS ? R[i + 1] : 0.0;
    const tone = 0.92 + 0.08 * random(`${seed}-t-${i}`);
    path(outer, i);
    g.fillStyle = `rgb(${Math.round(150 * tone)},${Math.round(104 * tone)},${Math.round(66 * tone)})`;
    g.fill();
    path(outer - (outer - inner) * 0.08, i);
    g.fillStyle = `rgb(${Math.round(222 * tone)},${Math.round(176 * tone)},${Math.round(124 * tone)})`;
    g.fill();
    path(inner + (outer - inner) * 0.3, i);
    g.fillStyle = `rgb(${Math.round(228 * tone)},${Math.round(186 * tone)},${Math.round(136 * tone)})`;
    g.fill();
  }
  // pith
  g.beginPath();
  g.arc(cx, cy, s * 0.02, 0, Math.PI * 2);
  g.fillStyle = "#6b4426";
  g.fill();
  // saw marks and fine grain noise
  const img = g.getImageData(0, 0, N, N);
  for (let p = 0; p < img.data.length; p += 4) {
    const y = Math.floor(p / 4 / N);
    const n = (random(`${seed}-px-${p % 9973}`) - 0.5) * 18 + 6 * Math.sin(y * 0.09 + (p % 37));
    img.data[p] = Math.max(0, Math.min(255, img.data[p] + n));
    img.data[p + 1] = Math.max(0, Math.min(255, img.data[p + 1] + n * 0.85));
    img.data[p + 2] = Math.max(0, Math.min(255, img.data[p + 2] + n * 0.7));
  }
  g.putImageData(img, 0, 0);
  // bark ring outside the last ring
  g.lineWidth = s * 0.05;
  g.strokeStyle = "#2a1a10";
  path(1.02, 0);
  g.stroke();
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.anisotropy = 8;
  return t;
};

const barkTexture = (seed: string) => {
  const W = 1024,
    H = 512;
  const c = document.createElement("canvas");
  c.width = W;
  c.height = H;
  const g = c.getContext("2d")!;
  g.fillStyle = "#3a2a1e";
  g.fillRect(0, 0, W, H);
  for (let i = 0; i < 900; i++) {
    const x = random(`${seed}-bx-${i}`) * W;
    const w = 2 + 10 * random(`${seed}-bw-${i}`);
    const l = 30 + 200 * random(`${seed}-bl-${i}`);
    const y = random(`${seed}-by-${i}`) * H;
    const d = random(`${seed}-bd-${i}`);
    g.fillStyle = d < 0.5 ? `rgba(20,12,8,${0.3 + 0.4 * d})` : `rgba(110,88,66,${0.15 + 0.25 * (d - 0.5)})`;
    g.fillRect(x, y, w, l);
  }
  const t = new THREE.CanvasTexture(c);
  t.colorSpace = THREE.SRGBColorSpace;
  t.wrapS = t.wrapT = THREE.RepeatWrapping;
  t.repeat.set(3, 1);
  return t;
};

export type LogSpec = {
  seed: string;
  at: V3;
  rot?: number; // spin about the log's axis (radians)
  tilt?: number; // tilt of the cut face toward the camera (radians)
  scale?: number;
  glow?: number; // 0..1, the ring of 993 lit
  count?: number; // 0..28: rings counted from 993 out to the bark
  bark?: number; // 0..1, the outermost ring (the bark edge) lit
  faint?: number; // 0..1, a dim "no clear trace" ring at `faintAt`
  faintAt?: number;
};

const ringGeo = (inner: number, outer: number) => new THREE.RingGeometry(inner, outer, 256, 1);

const Log: React.FC<LogSpec & { t: number }> = ({ seed, at, rot = 0, tilt = 0, scale = 1, glow = 0, count = 0, bark = 0, faint = 0, faintAt = 12, t }) => {
  const R = useMemo(() => ringRadii(seed), [seed]);
  const top = useMemo(() => woodTexture(seed, 1), [seed]);
  const side = useMemo(() => barkTexture(seed), [seed]);
  const L = 1.5;
  const ring = (i: number) => [i + 1 < RINGS ? R[i + 1] : 0.03, R[i]] as const;
  const g993 = ring(RING_993);
  const geo993 = useMemo(() => ringGeo(g993[0], g993[1]), [g993[0], g993[1]]); // eslint-disable-line react-hooks/exhaustive-deps
  const halo993 = useMemo(() => ringGeo(g993[0] - 0.012, g993[1] + 0.012), [g993[0], g993[1]]); // eslint-disable-line react-hooks/exhaustive-deps
  const counted = Math.floor(count);
  const frac = count - counted;
  return (
    <group position={at} rotation={[tilt, 0, 0]} scale={[scale, scale, scale]}>
      <group rotation={[0, rot, 0]}>
        <mesh position={[0, -L / 2, 0]} castShadow receiveShadow>
          <cylinderGeometry args={[1.02, 1.05, L, 128, 1, true]} />
          <meshStandardMaterial map={side} roughness={0.95} metalness={0} color="#c9b8a6" side={THREE.DoubleSide} />
        </mesh>
        {/* the cut face */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.001, 0]} receiveShadow>
          <circleGeometry args={[1.04, 256]} />
          <meshStandardMaterial map={top} roughness={0.8} metalness={0} />
        </mesh>
        {/* 993, lit */}
        {glow > 0 ? (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} geometry={geo993}>
            <meshBasicMaterial color="#ffd23c" transparent opacity={glow * (0.85 + 0.15 * Math.sin(t * 5))} blending={THREE.AdditiveBlending} depthWrite={false} />
          </mesh>
        ) : null}
        {glow > 0 ? (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.005, 0]} geometry={halo993}>
            <meshBasicMaterial color="#ffb020" transparent opacity={glow * 0.35} blending={THREE.AdditiveBlending} depthWrite={false} />
          </mesh>
        ) : null}
        {/* the count: each ring outward from 993 flashes white as it is counted, then stays faintly lit */}
        {Array.from({ length: RING_993 }, (_, j) => {
          const i = RING_993 - 1 - j; // j = 0 is 994 ... j = 27 is 1021 (index 0)
          if (j >= counted + 1) return null;
          const fresh = j === counted ? frac : 1;
          const flash = j === counted ? 1 : j === counted - 1 ? 1 - frac : 0;
          const [a, b] = ring(i);
          return (
            <mesh key={j} rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]}>
              <ringGeometry args={[a, b, 192, 1]} />
              <meshBasicMaterial color={flash > 0.5 ? "#ffffff" : "#9fe0ff"} transparent opacity={fresh * (0.18 + 0.6 * flash)} blending={THREE.AdditiveBlending} depthWrite={false} />
            </mesh>
          );
        })}
        {bark > 0 ? (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.007, 0]}>
            <ringGeometry args={[ring(0)[0], 1.04, 256, 1]} />
            <meshBasicMaterial color="#ffffff" transparent opacity={bark * (0.75 + 0.25 * Math.sin(t * 6))} blending={THREE.AdditiveBlending} depthWrite={false} />
          </mesh>
        ) : null}
        {faint > 0 ? (
          <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.006, 0]}>
            <ringGeometry args={[ring(faintAt)[0], ring(faintAt)[1], 256, 1]} />
            <meshBasicMaterial color="#9fe0ff" transparent opacity={faint * 0.45} blending={THREE.AdditiveBlending} depthWrite={false} />
          </mesh>
        ) : null}
      </group>
    </group>
  );
};

/** Screen position of a point on a log's cut face: ring radius r (0..1) at angle a, for leaders. */
export const logPoint = (spec: LogSpec, r: number, a: number): V3 => {
  const s = spec.scale ?? 1;
  const tilt = spec.tilt ?? 0;
  const rot = spec.rot ?? 0;
  const p = new THREE.Vector3(Math.cos(a + rot) * r * s, 0.006 * s, -Math.sin(a + rot) * r * s);
  p.applyEuler(new THREE.Euler(tilt, 0, 0));
  return [p.x + spec.at[0], p.y + spec.at[1], p.z + spec.at[2]];
};

export const WoodScene: React.FC<{ W: number; H: number; t: number; pos: V3; look: V3; fov?: number; logs: LogSpec[]; warm?: number }> = ({ W, H, t, pos, look, fov = 35, logs, warm = 1 }) => (
  <ThreeCanvas width={W} height={H} dpr={1} shadows style={{ position: "absolute", inset: 0, background: "radial-gradient(ellipse at 50% 40%, #2a2018 0%, #0d0a08 70%)" }}>
    <Rig pos={pos} look={look} fov={fov} far={200} />
    <ambientLight intensity={0.35} />
    <directionalLight position={[-3, 6, 4]} intensity={2.4 * warm} color="#ffe2b8" castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} />
    <directionalLight position={[4, 2, -3]} intensity={0.6} color="#8fb6ff" />
    <pointLight position={[0, 3, 2]} intensity={6} distance={12} color="#ffd9a0" />
    {/* a dark table the logs stand on */}
    <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -1.52, 0]} receiveShadow>
      <planeGeometry args={[60, 60]} />
      <meshStandardMaterial color="#17110c" roughness={0.9} />
    </mesh>
    {logs.map((l, i) => (
      <Log key={i} {...l} t={t} />
    ))}
  </ThreeCanvas>
);

export const sat01 = sat;
