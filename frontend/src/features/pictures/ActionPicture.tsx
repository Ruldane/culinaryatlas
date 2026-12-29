import type { ReactNode } from 'react';

import styles from './pictures.module.css';
import type { Action } from './actions';

const POT = 'M20 48h60v26c0 8-6 14-14 14H34c-8 0-14-6-14-14z';

const DRAWINGS: Record<Action, ReactNode> = {
  knife: (
    <>
      <path d="M10 80h80v8H10z" fill="var(--paint-toast)" />
      <path d="M58 62c10 0 18 8 18 18H42c0-10 6-18 16-18z" fill="var(--paint-tomato)" />
      <g className={styles.chop}>
        <path d="M14 52L62 26c2 10-2 20-12 26z" fill="var(--paint-white)" />
        <path d="M62 26l22-12c6 0 8 8 2 12L66 36z" fill="var(--paint-cocoa)" />
      </g>
    </>
  ),
  oven: (
    <>
      <path d="M14 14h72v74H14z" fill="var(--paint-sea)" />
      <path d="M24 38h52v38H24z" className={styles.glow} />
      <path d="M34 66c0-10 8-16 16-16s16 6 16 16z" fill="var(--paint-toast)" />
      <path d="M26 26h.1M38 26h.1M62 26h12" />
    </>
  ),
  pot: (
    <>
      <g className={styles.steam}>
        <path d="M36 32c-6-8 6-10 0-20M50 30c-6-8 6-10 0-20M64 32c-6-8 6-10 0-20" />
      </g>
      <path d="M12 56h8M80 56h8" />
      <path d={POT} fill="var(--paint-tomato)" />
      <path d="M14 42h72v8H14z" fill="var(--paint-cream)" className={styles.lid} />
    </>
  ),
  pan: (
    <>
      <g className={styles.toss}>
        <path d="M36 38c8-6 18-4 22 2-6 8-18 6-22-2z" fill="var(--paint-orange)" />
        <path d="M22 44h.1M66 34h.1" />
      </g>
      <path d="M10 58h54c0 12-8 20-20 20H30c-12 0-20-8-20-20z" fill="var(--paint-plum)" />
      <path d="M64 58h28v8H63z" fill="var(--paint-cocoa)" />
    </>
  ),
  spoon: (
    <>
      <g className={styles.stir}>
        <path d="M52 56L74 10l6 4-22 46z" fill="var(--paint-toast)" />
      </g>
      <path d="M10 50h80c0 24-16 38-40 38S10 74 10 50z" fill="var(--paint-lemon)" />
      <path d="M24 60c4 10 10 16 18 18" />
    </>
  ),
  clock: (
    <>
      <circle cx="50" cy="52" r="36" fill="var(--paint-cream)" />
      <path d="M50 20v6M50 78v6M18 52h6M76 52h6" />
      <path d="M50 52V32" className={styles.hand} />
      <path d="M50 52l12 8" />
    </>
  ),
  plate: (
    <>
      <circle cx="50" cy="52" r="38" fill="var(--paint-white)" />
      <circle cx="50" cy="52" r="26" fill="var(--paint-cream)" />
      <path d="M34 58c4-16 26-20 32-4-6 12-26 14-32 4z" fill="var(--paint-tomato)" />
      <g className={styles.fall}>
        <path
          d="M44 40c-6 0-8-4-8-8 6 0 8 3 8 8zM58 44c4-4 9-4 12-1-3 4-8 5-12 1z"
          fill="var(--paint-leaf)"
        />
      </g>
    </>
  ),
};

/** A small moving drawing of what the step asks for. */
export function ActionPicture({ action, className }: { action: Action; className?: string }) {
  return (
    <svg
      viewBox="0 0 100 100"
      className={[styles.picture, className].filter(Boolean).join(' ')}
      aria-hidden="true"
      focusable="false"
    >
      {DRAWINGS[action]}
    </svg>
  );
}
