import styles from './GhostDrawing.module.css';

interface GhostDrawingProps {
  /** From 0, a mist, to 1, as clear as it can be. */
  clarity: number;
  /** It has said its name: the cover goes up. */
  named: boolean;
}

/** A dish under a cloth that floats. It gets clearer with each clue. */
export function GhostDrawing({ clarity, named }: GhostDrawingProps) {
  return (
    <svg
      className={named ? styles.named : styles.ghost}
      viewBox="0 0 320 300"
      aria-hidden="true"
      focusable="false"
    >
      <ellipse className={styles.shadow} cx="160" cy="278" rx="92" ry="10" />
      <g className={styles.plate}>
        <ellipse cx="160" cy="244" rx="128" ry="22" />
        <ellipse cx="160" cy="240" rx="92" ry="13" />
      </g>
      <g className={styles.cloth} style={{ opacity: 0.35 + clarity * 0.6 }}>
        <path d="M74 236c-6-76 16-190 86-190s92 114 86 190c-12-14-24-14-34 0-10-14-26-14-35 0-10-14-24-14-34 0-9-14-25-14-35 0-10-14-22-14-34 0Z" />
        <circle cx="134" cy="126" r="11" />
        <circle cx="186" cy="126" r="11" />
        <path className={styles.mouth} d="M142 160c10 12 26 12 36 0" />
      </g>
      <g className={styles.steam}>
        <path d="M120 34c-8-8 8-14 0-24" />
        <path d="M160 26c-8-8 8-14 0-24" />
        <path d="M200 34c-8-8 8-14 0-24" />
      </g>
    </svg>
  );
}
