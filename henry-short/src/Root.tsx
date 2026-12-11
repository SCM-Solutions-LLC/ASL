import React from "react";
import { Composition, Still } from "remotion";
import { Scene } from "./Scene";
import { SHEET, Sheet } from "./chars/kit/Sheet";
import { STYLES } from "./chars/kit/styles";
import { SHORTS } from "./shorts";
import type { Short } from "./shorts/types";
import { THUMBS } from "./thumbnails";
import { BRAND_STILLS } from "./brand/preview";
import { ROMAN_CONCRETE_SLIDES } from "./carousel/roman-concrete";
import { DANCING_PLAGUE_SLIDES } from "./carousel/dancing-plague";
import { ZEALANDIA_SLIDES } from "./carousel/zealandia";
import { SANDY_ISLAND_SLIDES } from "./carousel/sandy-island";

// 9:16 is what gets posted; 16:9 is the same staged scene framed wider, for the monthly long-form.
const FORMATS = [
  { suffix: "", width: 1080, height: 1920 },
  { suffix: "Wide", width: 1920, height: 1080 },
];

// Remotion serialises defaultProps, and a short is mostly functions — choreography, props, camera —
// so each composition closes over its own short instead of being handed one.
const bind = (short: Short, look: string): React.FC<{ debug?: boolean }> => {
  const Bound: React.FC<{ debug?: boolean }> = ({ debug }) => <Scene short={short} look={look} debug={debug} />;
  Bound.displayName = `${short.slug}-${look}`;
  return Bound;
};

// Every short × every look it defines × both formats, so nothing is registered by hand.
const ENTRIES = SHORTS.flatMap((short) =>
  short.looks.flatMap((look) =>
    FORMATS.map((f) => ({
      id: `${short.slug}-${look.id}${f.suffix}`,
      short,
      component: bind(short, look.id),
      ...f,
    })),
  ),
);

export const RemotionRoot: React.FC = () => (
  <>
    {/* One still per style: the whole cast side by side, for choosing a look. */}
    {STYLES.map((s) => (
      <Composition
        key={`kit-${s.id}`}
        id={`kit-${s.id}`}
        component={Sheet}
        durationInFrames={1}
        fps={30}
        width={SHEET.width}
        height={SHEET.height}
        defaultProps={{ styleId: s.id }}
      />
    ))}
    {THUMBS.map((t) => (
      <Still key={t.id} id={t.id} component={t.component} width={t.width ?? 1080} height={t.height ?? 1920} />
    ))}
    {/* The Huhnestly brand furniture on one frame per format: src/brand, docs/brand.md. */}
    {BRAND_STILLS.map((b) => (
      <Still key={b.id} id={b.id} component={b.component} width={b.width} height={b.height} />
    ))}
    {/* Carousels: 1080x1350 stills, one per slide (src/carousel). */}
    {ROMAN_CONCRETE_SLIDES.map((s) => (
      <Still key={s.id} id={s.id} component={s.component} width={s.width} height={s.height} />
    ))}

    {DANCING_PLAGUE_SLIDES.map((s) => (
      <Still key={s.id} id={s.id} component={s.component} width={s.width} height={s.height} />
    ))}
    {ZEALANDIA_SLIDES.map((s) => (
      <Still key={s.id} id={s.id} component={s.component} width={s.width} height={s.height} />
    ))}
    {SANDY_ISLAND_SLIDES.map((s) => (
      <Still key={s.id} id={s.id} component={s.component} width={s.width} height={s.height} />
    ))}
    {ENTRIES.map((e) => (
      <Composition
        key={e.id}
        id={e.id}
        component={e.component}
        durationInFrames={e.short.edit.duration}
        fps={e.short.edit.fps}
        width={e.width}
        height={e.height}
        defaultProps={{ debug: false }}
      />
    ))}
  </>
);
