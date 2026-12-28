import styles from './AtlasPlate.module.css';
import { meridian, parallel } from './globe';

const RADIUS = 118;
const GRID = [
  ...[-40, -20, 0, 20, 40, 60].map((latitude) => parallel(latitude, RADIUS)),
  ...[-75, -50, -25, 0, 25, 50, 75].map((longitude) => meridian(longitude, RADIUS)),
].map((points) => points.map(([x, y]) => `${x.toFixed(1)},${y.toFixed(1)}`).join(' '));
const RIM_MARKS = Array.from({ length: 36 }, (_, index) => index * 10);

/** A dinner plate whose well is a globe, with a fork and knife for a compass needle. */
export function AtlasPlate({ className }: { className?: string }) {
  return (
    <svg
      className={[styles.plate, className].filter(Boolean).join(' ')}
      viewBox="-200 -200 400 400"
      aria-hidden="true"
      focusable="false"
    >
      <circle r="196" className={styles.china} />
      <circle r="184" className={styles.band} />
      {RIM_MARKS.map((angle) => (
        <path
          key={angle}
          className={styles.line}
          d={angle % 90 === 0 ? 'M 0 -174 V -150' : 'M 0 -168 V -158'}
          transform={`rotate(${angle})`}
        />
      ))}
      <circle r="138" className={styles.line} />
      <circle r={RADIUS} className={styles.globe} />
      {GRID.map((points) => (
        <polyline key={points} className={styles.line} points={points} />
      ))}
      <g className={styles.needle}>
        <path d="M -20 -146 H 20 V -100 H -20 Z" className={styles.tines} />
        <path d="M -5 0 L -7 -92 C -18 -98 -20 -108 -20 -146 H -14 V -112 H -9 V -146 H -3 V -112 H 3 V -146 H 9 V -112 H 14 V -146 H 20 C 20 -108 18 -98 7 -92 L 5 0 Z" />
        <path d="M -5 0 H 5 L 7 62 C 14 84 16 118 2 148 L -7 148 Z" className={styles.blade} />
        <circle r="9" className={styles.pivot} />
      </g>
    </svg>
  );
}
