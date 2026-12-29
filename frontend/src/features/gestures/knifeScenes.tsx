import type { ReactNode } from 'react';

import styles from './scenes.module.css';

const join = (...names: (string | undefined)[]) => names.filter(Boolean).join(' ');

const BOARD = <path d="M16 98h168v12H16z" fill="var(--paint-toast)" />;

/** Its tip is at the left, on the board. */
function Knife({ className }: { className?: string }) {
  return (
    <g className={className}>
      <path d="M48 94c22-20 52-26 86-26v26z" fill="var(--paint-white)" />
      <path d="M134 66h42c8 0 8 14 0 14h-42z" fill="var(--paint-cocoa)" />
      <path d="M148 73h.1M162 73h.1" />
    </g>
  );
}

function pieces(size: number, places: readonly (readonly [number, number])[], fill: string) {
  return places.map(([x, y]) => (
    <rect
      key={`${String(x)} ${String(y)}`}
      x={x}
      y={y}
      width={size}
      height={size}
      rx="2"
      fill={fill}
    />
  ));
}

export const KNIFE_SCENES: Record<string, ReactNode> = {
  chop: (
    <>
      {BOARD}
      {pieces(
        13,
        [
          [54, 85],
          [70, 84],
          [88, 85],
          [105, 84],
          [62, 72],
          [80, 71],
        ],
        'var(--paint-tomato)',
      )}
      <Knife className={styles.rock} />
    </>
  ),
  mince: (
    <>
      {BOARD}
      <path d="M50 98c8-14 24-20 40-20s30 8 36 20z" fill="var(--paint-leaf)" />
      <path d="M64 92h.1M76 86h.1M88 90h.1M100 85h.1M110 92h.1M94 95h.1M72 95h.1" />
      <g className={styles.turn}>
        <Knife className={join(styles.rock, styles.quick)} />
      </g>
    </>
  ),
  slice: (
    <>
      {BOARD}
      <path d="M22 98V70c0-10 34-14 50-8v36z" fill="var(--paint-orange)" />
      <path
        d="M84 98l8-32c6-2 10 0 10 4l-8 28zM108 98l10-30c6-1 9 1 9 4l-9 26z"
        fill="var(--paint-lemon)"
      />
      <g className={styles.slide}>
        <path d="M74 20h12v50c-8 0-12-4-12-12z" fill="var(--paint-white)" />
        <path d="M72 -2h16v24H72z" fill="var(--paint-cocoa)" />
      </g>
    </>
  ),
  dice: (
    <>
      {BOARD}
      {pieces(
        15,
        [
          [24, 83],
          [40, 83],
          [24, 67],
          [40, 67],
        ],
        'var(--paint-orange)',
      )}
      {pieces(
        15,
        [
          [98, 83],
          [120, 82],
          [142, 83],
          [110, 66],
          [134, 65],
        ],
        'var(--paint-lemon)',
      )}
      <g className={styles.down}>
        <path d="M64 4h16v58H70c-4 0-6-3-6-8z" fill="var(--paint-white)" />
        <path d="M80 6h30c7 0 7 13 0 13H80z" fill="var(--paint-cocoa)" />
      </g>
    </>
  ),
  julienne: (
    <>
      {BOARD}
      <path d="M22 98V74h42v24z" fill="var(--paint-orange)" />
      <path d="M22 82h42M22 90h42" />
      <path
        d="M96 96h58M100 90h58M94 84h58M102 78h54"
        strokeWidth="5"
        stroke="var(--paint-orange)"
      />
      <g className={styles.down}>
        <path d="M70 4h14v60h-6c-5 0-8-3-8-8z" fill="var(--paint-white)" />
        <path d="M84 6h30c7 0 7 13 0 13H84z" fill="var(--paint-cocoa)" />
      </g>
    </>
  ),
  zest: (
    <>
      <path d="M96 104L46 34l22-14 50 70z" fill="var(--paint-white)" />
      <path d="M64 40l8-5M72 51l8-5M80 62l8-5M88 73l8-5M96 84l8-5" />
      <path d="M46 34L34 16l22-14 12 18z" fill="var(--paint-plum)" />
      <g className={styles.rub}>
        <path
          d="M104 28c14-14 40-10 48 6 6 14-4 32-22 34-18 0-32-22-26-40z"
          fill="var(--paint-lemon)"
        />
        <path d="M118 36h.1M130 32h.1M138 42h.1M124 50h.1" />
      </g>
      <g className={styles.fall}>
        <path d="M62 92l7 5M78 98l-6 6M52 80l6 6" stroke="var(--paint-orange)" />
      </g>
    </>
  ),
};
