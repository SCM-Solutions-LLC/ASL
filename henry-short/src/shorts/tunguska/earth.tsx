import React from "react";
import { geoDistance, geoGraticule10, geoOrthographic, geoPath } from "d3-geo";
import type { FeatureCollection, Geometry } from "geojson";
import { COLOR } from "../../brand/tokens";
import world from "./world.json";

// A real globe (A6): country outlines from Natural Earth 1:110m (public domain), via the
// world-atlas package, converted once to GeoJSON as world.json (see the SOURCES block of script/tunguska.txt). Orthographic view
// centred on (lon, lat); d3-geo clips the far side. One edit to the data: the Crimea polygon is
// filed under Ukraine, not Russia (internationally recognised borders, as on NASA's own map; C6).
const WORLD = world as unknown as FeatureCollection<Geometry, { name: string }>;
const GRAT = geoGraticule10();

export type Project = (lon: number, lat: number) => readonly [number, number] | null;

export const projector = (cx: number, cy: number, r: number, lon: number, lat: number): Project => {
  const p = geoOrthographic().rotate([-lon, -lat]).translate([cx, cy]).scale(r).clipAngle(90);
  return (lo, la) => {
    if (geoDistance([lo, la], [lon, lat]) > Math.PI / 2) return null;
    const q = p([lo, la]);
    return q ? ([q[0], q[1]] as const) : null;
  };
};

export const Earth: React.FC<{
  id: string; // unique per use, for gradient ids
  cx: number;
  cy: number;
  r: number;
  lon: number;
  lat: number;
  hi?: string; // country name to highlight
  hiO?: number; // 0..1
  night?: number; // 0..1 darkens the whole globe
}> = ({ id, cx, cy, r, lon, lat, hi, hiO = 0, night = 0 }) => {
  const proj = geoOrthographic().rotate([-lon, -lat]).translate([cx, cy]).scale(r).clipAngle(90).precision(0.5);
  const path = geoPath(proj);
  return (
    <g>
      <defs>
        <radialGradient id={`${id}Sea`} cx="38%" cy="32%" r="75%">
          <stop offset="0" stopColor="#2b5ea0" />
          <stop offset="1" stopColor="#0c1c38" />
        </radialGradient>
        <radialGradient id={`${id}Shade`} cx="38%" cy="32%" r="72%">
          <stop offset="0.55" stopColor="#000" stopOpacity="0" />
          <stop offset="1" stopColor="#000" stopOpacity="0.55" />
        </radialGradient>
      </defs>
      <circle cx={cx} cy={cy} r={r * 1.035} fill="#6aa8ff" opacity={0.2} />
      <circle cx={cx} cy={cy} r={r} fill={`url(#${id}Sea)`} />
      <path d={path(GRAT) ?? ""} fill="none" stroke="#9fc2ff" strokeOpacity={0.13} strokeWidth={1.2} />
      {WORLD.features.map((c, i) => {
        const d = path(c);
        if (!d) return null;
        const on = hi && c.properties.name === hi ? hiO : 0;
        return (
          <g key={i}>
            <path d={d} fill="#4f7d5c" stroke="#0f1420" strokeOpacity={0.75} strokeWidth={1.4} strokeLinejoin="round" />
            {on > 0 ? <path d={d} fill="#e9dca6" fillOpacity={0.5 * on} stroke={COLOR.highlight} strokeOpacity={on} strokeWidth={3} strokeLinejoin="round" /> : null}
          </g>
        );
      })}
      <circle cx={cx} cy={cy} r={r} fill={`url(#${id}Shade)`} />
      {night > 0 ? <circle cx={cx} cy={cy} r={r} fill="#060a16" opacity={night} /> : null}
    </g>
  );
};
