import styles from './Jar.module.css';

interface JarProps {
  open: boolean;
  /** The name on the label. */
  name: string;
}

/** A jar of preserves with a wax lid and a letter inside. */
export function Jar({ open, name }: JarProps) {
  return (
    <svg
      className={open ? styles.open : styles.closed}
      viewBox="0 0 240 320"
      aria-hidden="true"
      focusable="false"
    >
      <path
        className={styles.glass}
        d="M62 84h116c4 18 26 24 26 54v138c0 18-10 28-28 28H64c-18 0-28-10-28-28V138c0-30 22-36 26-54Z"
      />
      <g className={styles.letter}>
        <rect x="76" y="118" width="88" height="70" rx="3" />
        <path d="M76 120l44 38 44-38" />
      </g>
      <rect className={styles.label} x="52" y="204" width="136" height="62" rx="4" />
      <text x="120" y="243" textAnchor="middle">
        {name.length > 11 ? `${name.slice(0, 10)}…` : name}
      </text>
      <g className={styles.lid}>
        <path d="M54 46c0-14 12-20 26-20h80c14 0 26 6 26 20v34H54Z" />
        <path d="M54 78c4 18 14 6 20 16s14-8 24 0 18 12 26 0 18 2 28 0 14 6 20-2 10 2 14-14Z" />
      </g>
    </svg>
  );
}
