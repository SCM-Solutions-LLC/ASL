import React from "react";
import { geoMercator, geoPath } from "d3-geo";
import type { FeatureCollection, Geometry } from "geojson";
import data from "./europe.json";

// Western Europe with present-day coastlines and borders: Natural Earth 1:50m (public domain), via the
// world-atlas package, cut to the countries in view and rounded to 0.01 degrees. The colours say
// which calendar a country was using; the borders are today's, which the description states.
const EU = data as unknown as FeatureCollection<Geometry, { name: string }>;

export const mapProj = (W: number, H: number, lon: number, lat: number, scale: number) =>
  geoMercator().center([lon, lat]).translate([W / 2, H * 0.42]).scale(scale).clipExtent([[-60, -60], [W + 60, H + 60]]);

export const EuropeMap: React.FC<{ W: number; H: number; lon: number; lat: number; scale: number; fill: (name: string) => string }> = ({ W, H, lon, lat, scale, fill }) => {
  const path = geoPath(mapProj(W, H, lon, lat, scale));
  return (
    <svg width={W} height={H} style={{ position: "absolute", inset: 0 }}>
      <defs>
        <radialGradient id="nbSea" cx="50%" cy="42%" r="80%">
          <stop offset="0" stopColor="#2a5674" />
          <stop offset="1" stopColor="#0e2236" />
        </radialGradient>
        <filter id="nbLand" x="-10%" y="-10%" width="120%" height="120%">
          <feDropShadow dx="0" dy="9" stdDeviation="9" floodColor="#04101c" floodOpacity="0.65" />
        </filter>
      </defs>
      <rect width={W} height={H} fill="url(#nbSea)" />
      {[26, 15, 6].map((w, i) => (
        <g key={w} opacity={0.10 + i * 0.05}>
          {EU.features.map((c, j) => <path key={j} d={path(c) ?? ""} fill="none" stroke="#a9d3e6" strokeWidth={w * 2} strokeLinejoin="round" />)}
        </g>
      ))}
      <g filter="url(#nbLand)">
        {EU.features.map((c, i) => <path key={i} d={path(c) ?? ""} fill={fill(c.properties.name)} stroke="#4a3a28" strokeWidth={2.4} strokeLinejoin="round" />)}
      </g>
    </svg>
  );
};
