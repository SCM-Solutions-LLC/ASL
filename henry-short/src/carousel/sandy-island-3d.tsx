import React, { useLayoutEffect, useMemo } from "react";
import { useThree } from "@react-three/fiber";
import { ThreeCanvas } from "@remotion/three";
import { staticFile, delayRender, continueRender } from "remotion";
import * as THREE from "three";

// The Sandy Island spot as a 3D block of ocean (src/carousel/sandy-island.tsx, slides 1 and 5).
// The seabed is the real GEBCO 2026 grid around the spot (public/data/sandy-island-seafloor.json, from
// tools/sandy_island_maps.py): ~40 km x 38 km, depths 1,461-2,786 m. 1 unit = 1 km across; heights are
// stretched by VE (vertical exaggeration) so the depth reads, and everything vertical (seabed, tower)
// uses the same VE, so heights stay true relative to each other. The black slab on the surface is the
// island as the old data sets drew it (~25 km x 5 km, outline approximate).

export const VE = 6;

type Field = { lon: [number, number]; lat: [number, number]; km: [number, number]; island: { lon: number; lat: number }; depth_m: number[][] };

const useField = () => {
  const [field, setField] = React.useState<Field | null>(null);
  const [handle] = React.useState(() => delayRender("seafloor"));
  React.useEffect(() => {
    fetch(staticFile("data/sandy-island-seafloor.json"))
      .then((r) => r.json())
      .then((j: Field) => {
        setField(j);
        continueRender(handle);
      });
  }, [handle]);
  return field;
};

const Camera: React.FC<{ pos: [number, number, number]; look: [number, number, number]; fov: number }> = ({ pos, look, fov }) => {
  const { camera } = useThree();
  useLayoutEffect(() => {
    const c = camera as THREE.PerspectiveCamera;
    c.position.set(...pos);
    c.fov = fov;
    c.near = 0.1;
    c.far = 500;
    c.lookAt(...look);
    c.updateProjectionMatrix();
  }, [camera, pos, look, fov]);
  return null;
};

const sandColour = (d: number) => {
  // deeper = darker
  const t = Math.min(1, Math.max(0, (-d - 1400) / 1500));
  return new THREE.Color().setRGB(0.86 - 0.42 * t, 0.7 - 0.38 * t, 0.48 - 0.26 * t);
};

const Block: React.FC<{ field: Field; tower?: boolean; isle: "solid" | "ghost" }> = ({ field, tower, isle }) => {
  const g = field.depth_m;
  const n = g.length;
  const [W, D] = field.km;
  const y = (d: number) => (d / 1000) * VE;
  const BASE = y(-3100);
  const X = (j: number) => -W / 2 + (j / (n - 1)) * W;
  const Z = (i: number) => -D / 2 + (i / (n - 1)) * D; // i = 0 is north (-z)

  const seabed = useMemo(() => {
    const pos: number[] = [];
    const col: number[] = [];
    const idx: number[] = [];
    for (let i = 0; i < n; i++)
      for (let j = 0; j < n; j++) {
        pos.push(X(j), y(g[i][j]), Z(i));
        const c = sandColour(g[i][j]);
        col.push(c.r, c.g, c.b);
      }
    for (let i = 0; i < n - 1; i++)
      for (let j = 0; j < n - 1; j++) {
        const a = i * n + j;
        idx.push(a, a + n, a + 1, a + 1, a + n, a + n + 1);
      }
    const geo = new THREE.BufferGeometry();
    geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
    geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    geo.setIndex(idx);
    geo.computeVertexNormals();
    return geo;
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [field]);

  // Side walls along the two edges facing the camera (south, +z; east, +x): water from the seabed up to
  // the surface, rock from the seabed down to the base.
  const walls = useMemo(() => {
    const edges: [number, number][][] = [
      Array.from({ length: n }, (_, j) => [n - 1, j] as [number, number]), // south edge
      Array.from({ length: n }, (_, i) => [i, n - 1] as [number, number]), // east edge
      Array.from({ length: n }, (_, j) => [0, j] as [number, number]), // north edge
      Array.from({ length: n }, (_, i) => [i, 0] as [number, number]), // west edge
    ];
    const strip = (top: (d: number) => number, bot: (d: number) => number, only?: number[]) => {
      const pos: number[] = [];
      const idx: number[] = [];
      for (const [k0, e] of edges.entries()) {
        if (only && !only.includes(k0)) continue;
        const s = pos.length / 3;
        for (const [i, j] of e) {
          pos.push(X(j), top(g[i][j]), Z(i));
          pos.push(X(j), bot(g[i][j]), Z(i));
        }
        for (let k = 0; k < e.length - 1; k++) {
          const a = s + 2 * k;
          idx.push(a, a + 1, a + 2, a + 2, a + 1, a + 3);
        }
      }
      const geo = new THREE.BufferGeometry();
      geo.setAttribute("position", new THREE.Float32BufferAttribute(pos, 3));
      geo.setIndex(idx);
      geo.computeVertexNormals();
      return geo;
    };
    // Water walls only on the far (north, west) sides, so the seabed is never seen through them.
    return { water: strip(() => 0, (d) => y(d), [2, 3]), rock: strip((d) => y(d), () => BASE) };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [field]);

  const corners = useMemo(
    () =>
      [
        [W / 2, D / 2],
        [-W / 2, D / 2],
        [W / 2, -D / 2],
      ].map(([px, pz]) => {
        const geo = new THREE.BufferGeometry().setFromPoints([new THREE.Vector3(px, 0, pz), new THREE.Vector3(px, BASE, pz)]);
        const l = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: "#9fd3f5" }));
        l.renderOrder = 5;
        return l;
      }),
    // eslint-disable-next-line react-hooks/exhaustive-deps
    [field],
  );

  const island = useMemo(() => {
    const ix = (field.island.lon - field.lon[0]) / (field.lon[1] - field.lon[0]);
    const iz = (field.island.lat - field.lat[0]) / (field.lat[1] - field.lat[0]);
    const cx = -W / 2 + ix * W;
    const cz = -D / 2 + iz * D;
    const s = new THREE.Shape();
    const h = 12.5;
    const w = 2.5;
    s.moveTo(0.1 * w, -h);
    s.bezierCurveTo(0.9 * w, -0.8 * h, 1.1 * w, -0.35 * h, 0.95 * w, 0);
    s.bezierCurveTo(0.85 * w, 0.4 * h, 0.9 * w, 0.8 * h, 0.2 * w, h);
    s.bezierCurveTo(-0.6 * w, 0.85 * h, -1.05 * w, 0.45 * h, -0.95 * w, 0.05 * h);
    s.bezierCurveTo(-0.9 * w, -0.4 * h, -0.8 * w, -0.85 * h, 0.1 * w, -h);
    const pts = s.getPoints(48).map((p) => new THREE.Vector3(cx + p.x, 0.06, cz + p.y));
    const outline = new THREE.BufferGeometry().setFromPoints(pts);
    const geo = new THREE.ExtrudeGeometry(s, { depth: 0.35, bevelEnabled: false, curveSegments: 24 });
    geo.rotateX(Math.PI / 2); // shape's y -> world z, extrude down
    geo.translate(cx, 0.36, cz);
    // depth under the island centre, for the tower
    const gi = Math.round(iz * (n - 1));
    const gj = Math.round(ix * (n - 1));
    return { geo, outline, cx, cz, floor: y(g[gi][gj]) };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [field]);

  return (
    <group>
      <mesh geometry={seabed}>
        <meshStandardMaterial vertexColors roughness={0.95} metalness={0} />
      </mesh>
      <mesh geometry={walls.rock}>
        <meshStandardMaterial color="#5a4030" side={THREE.DoubleSide} roughness={1} />
      </mesh>
      <mesh geometry={walls.water} renderOrder={2}>
        <meshStandardMaterial color="#2f8fd8" transparent opacity={0.45} side={THREE.DoubleSide} depthWrite={false} roughness={0.3} />
      </mesh>
      {/* front corners of the water box as lines, so the near sides stay open */}
      {corners.map((o, k) => (
        <primitive key={k} object={o} />
      ))}
      <lineLoop renderOrder={5}>
        <bufferGeometry attach="geometry" onUpdate={(geo) => geo.setFromPoints([new THREE.Vector3(-W / 2, 0, -D / 2), new THREE.Vector3(W / 2, 0, -D / 2), new THREE.Vector3(W / 2, 0, D / 2), new THREE.Vector3(-W / 2, 0, D / 2)])} />
        <lineBasicMaterial color="#ffffff" />
      </lineLoop>
      {isle === "solid" ? (
        <mesh geometry={island.geo} renderOrder={4}>
          <meshStandardMaterial color="#060606" roughness={0.8} />
        </mesh>
      ) : (
        <lineLoop geometry={island.outline} renderOrder={4}>
          <lineBasicMaterial color="#ffffff" />
        </lineLoop>
      )}
      {tower ? <Tower x={island.cx} z={island.cz + 2} floor={island.floor} /> : null}
    </group>
  );
};

// Burj Khalifa, simplified: 828 m tall, stepped, on the seabed under the island (same VE).
const Tower: React.FC<{ x: number; z: number; floor: number }> = ({ x, z, floor }) => {
  const H = (828 / 1000) * VE;
  const TW = 2.5; // width drawn 2.5x so it reads at phone size; height is true (same VE as the seabed)
  const tiers: [number, number][] = [
    [0.0, 0.32],
    [0.35, 0.24],
    [0.55, 0.16],
    [0.7, 0.1],
    [0.8, 0.05],
  ];
  return (
    <group position={[x, floor, z]}>
      {tiers.map(([start, r], k) => {
        const end = k + 1 < tiers.length ? tiers[k + 1][0] : 0.9;
        const h = (end - start) * H;
        return (
          <mesh key={k} position={[0, start * H + h / 2, 0]}>
            <cylinderGeometry args={[r * 0.8 * TW, r * TW, h, 6]} />
            <meshStandardMaterial color="#F9D23C" metalness={0.1} roughness={0.5} emissive="#7a5a00" />
          </mesh>
        );
      })}
      <mesh position={[0, 0.95 * H, 0]}>
        <coneGeometry args={[0.04 * TW, 0.1 * H, 6]} />
        <meshStandardMaterial color="#F9D23C" emissive="#7a5a00" />
      </mesh>
    </group>
  );
};

// Screen position of a world point for a given camera, so 2D labels can point at things in the scene.
// Island centre: x 0, z +1.11 (159.93°E 19.15°S in the 159.74-160.12°E, 18.97-19.31°S crop); the GEBCO
// depth there is 2,309 m, so the tower base sits at y(-2309) and its top 828 m higher.
export const ISLAND_WORLD: [number, number, number] = [0, 0, 1.11];
export const TOWER_TOP_WORLD: [number, number, number] = [0, ((-2309 + 828) / 1000) * VE, 1.11 + 2];
export const project = (
  p: [number, number, number],
  cam: [number, number, number],
  look: [number, number, number],
  fov: number,
  width: number,
  height: number,
): [number, number] => {
  const c = new THREE.PerspectiveCamera(fov, width / height, 0.1, 500);
  c.position.set(...cam);
  c.lookAt(...look);
  c.updateMatrixWorld();
  c.updateProjectionMatrix();
  const v = new THREE.Vector3(...p).project(c);
  return [((v.x + 1) / 2) * width, ((1 - v.y) / 2) * height];
};

export const Diorama: React.FC<{
  width: number;
  height: number;
  cam: [number, number, number];
  look: [number, number, number];
  fov?: number;
  tower?: boolean;
  isle?: "solid" | "ghost";
}> = ({ width, height, cam, look, fov = 32, tower, isle = "ghost" }) => {
  const field = useField();
  return (
    <ThreeCanvas width={width} height={height} gl={{ antialias: true, preserveDrawingBuffer: true, alpha: true }}>
      <Camera pos={cam} look={look} fov={fov} />
      <hemisphereLight args={["#cfe6ff", "#2a2018", 0.7]} />
      <directionalLight position={[-40, 18, -10]} intensity={2.8} />
      <directionalLight position={[30, 10, 40]} intensity={0.6} />
      {field ? <Block field={field} tower={tower} isle={isle} /> : null}
    </ThreeCanvas>
  );
};
