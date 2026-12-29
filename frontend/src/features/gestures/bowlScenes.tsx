import type { ReactNode } from 'react';

import styles from './scenes.module.css';

const TABLE = <path d="M16 104h168" />;

/** The inside is drawn first, then the front of the bowl. */
function Bowl({ children, fill }: { children?: ReactNode; fill: string }) {
  return (
    <>
      {children}
      <path d="M44 58h112c0 28-22 46-56 46S44 86 44 58z" fill={fill} />
      {TABLE}
    </>
  );
}

const WHISK = (
  <g className={styles.beat}>
    <path d="M124 12l8 3-16 40-6-3z" fill="var(--paint-cocoa)" />
    <path d="M112 52c-12 10-18 24-12 32 10 2 20-12 20-28M112 52c-4 12-8 22-12 32" />
  </g>
);

export const BOWL_SCENES: Record<string, ReactNode> = {
  knead: (
    <>
      <g className={styles.push}>
        <path d="M54 96c-4-26 18-42 46-42s50 16 46 42z" fill="var(--paint-cream)" />
        <path d="M80 72c10 6 24 6 36 0" />
      </g>
      <g className={styles.palm}>
        <path
          d="M36 14l26 24c10-2 26 2 34 8 6 6-2 12-8 9l-14-5-6 12c-10 0-20-6-26-14L22 28z"
          fill="var(--paint-rose)"
        />
      </g>
      {TABLE}
      <path d="M30 98h.1M170 98h.1M160 94h.1" />
    </>
  ),
  rise: (
    <Bowl fill="var(--paint-sea)">
      <g className={styles.grow}>
        <path d="M50 66c-4-36 24-50 50-50s54 14 50 50z" fill="var(--paint-cream)" />
        <path d="M84 36h.1M108 30h.1M122 44h.1" />
      </g>
    </Bowl>
  ),
  fold_in: (
    <Bowl fill="var(--paint-plum)">
      <path
        d="M50 60c2-18 16-14 22-22 10 8 20-6 30 2 12-8 18 4 28 4 14-2 18 6 20 16z"
        fill="var(--paint-white)"
      />
      <path d="M62 54c10-8 20 4 32-2s22 2 42-2" stroke="var(--paint-cocoa)" />
      <g className={styles.sweep}>
        <path d="M98 8l8 2-6 46-8-1z" fill="var(--paint-toast)" />
        <path d="M88 52l16 2c2 14-4 24-12 24s-8-12-4-26z" fill="var(--paint-tomato)" />
      </g>
    </Bowl>
  ),
  whip_whites: (
    <Bowl fill="var(--paint-sea)">
      <g className={styles.grow}>
        <path
          d="M52 62c0-14 8-20 16-18 0-14 14-18 20-12 2-12 12-20 18-24 0 12 6 14 10 22 10-2 16 6 14 16 10 0 18 6 18 16z"
          fill="var(--paint-white)"
        />
      </g>
      {WHISK}
    </Bowl>
  ),
  cream_butter: (
    <Bowl fill="var(--paint-leaf)">
      <path d="M58 62l8-24h28l6 24zM96 62l10-18 26 4 8 14z" fill="var(--paint-lemon)" />
      <g className={styles.fall}>
        <path d="M74 26h.1M84 20h.1M92 30h.1M66 32h.1" strokeWidth="5" />
      </g>
      {WHISK}
    </Bowl>
  ),
  emulsify: (
    <Bowl fill="var(--paint-rose)">
      <path d="M52 62c10-8 26 0 40-4s32-4 56 4z" fill="var(--paint-lemon)" />
      <path d="M30 4h22v8l10 6-4 8H30z" fill="var(--paint-leaf)" />
      <path className={styles.drop} d="M66 26c-4 6-4 9 0 9s4-3 0-9z" fill="var(--paint-lemon)" />
      {WHISK}
    </Bowl>
  ),
};
