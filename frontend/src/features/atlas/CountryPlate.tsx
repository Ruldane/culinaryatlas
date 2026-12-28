import { useId, useState } from 'react';

import styles from './CountryPlate.module.css';
import { useOutline } from './shapes';

interface CountryPlateProps {
  /** Code of the country served on the plate. Without it, the plate is empty. */
  country?: string;
  /** Any text. The same one always gives the same china and the same food. */
  seed: string;
  className?: string;
  /** A real photo of the dish, in place of the drawing. Without words, it is decoration. */
  photo?: { src: string; alt: string };
}

const RIMS = ['ticks', 'pearls', 'lines', 'teeth'] as const;
const FOODS = ['grains', 'seeds', 'sauce', 'leaves'] as const;
const TONES = ['saffron', 'terracotta', 'herb', 'forest'] as const;

function hash(text: string): number {
  let value = 7;
  for (const letter of text) value = (value * 31 + (letter.codePointAt(0) ?? 0)) % 1_000_003;
  return value;
}

/**
 * A dish without a photo is drawn: the country it comes from, served on a plate. It is
 * plainly a drawing, so nobody can take it for a picture of the result.
 */
export function CountryPlate({ country, seed, className, photo }: CountryPlateProps) {
  const [broken, setBroken] = useState(false);
  const shown = broken ? undefined : photo;
  const outline = useOutline(shown ? undefined : country);
  const id = useId();
  const number = hash(seed);
  const rim = RIMS[number % 4] ?? 'ticks';
  const food = FOODS[(number >> 3) % 4] ?? 'grains';
  const tone = TONES[(number >> 5) % 4] ?? 'saffron';
  return (
    <svg
      className={[styles.plate, styles[tone], className].filter(Boolean).join(' ')}
      viewBox="-1000 -1000 2000 2000"
      {...(shown?.alt ? { role: 'img', 'aria-label': shown.alt } : { 'aria-hidden': true })}
      focusable="false"
    >
      {shown ? (
        <clipPath id={id}>
          <circle r="730" />
        </clipPath>
      ) : (
        <pattern id={id} width="150" height="150" patternUnits="userSpaceOnUse">
          <Food kind={food} />
        </pattern>
      )}
      <circle r="985" className={styles.china} />
      <circle r="845" pathLength="360" className={styles[rim]} />
      {rim === 'lines' && <circle r="905" className={styles.thin} />}
      <circle r="730" className={styles.well} />
      {shown && (
        <image
          href={shown.src}
          x="-730"
          y="-730"
          width="1460"
          height="1460"
          preserveAspectRatio="xMidYMid slice"
          clipPath={`url(#${id})`}
          onError={() => {
            setBroken(true);
          }}
        />
      )}
      {outline && (
        <g className={styles.dish}>
          <path d={outline} className={styles.shadow} transform="translate(14 22)" />
          <path d={outline} className={styles.food} />
          <path d={outline} fill={`url(#${id})`} />
        </g>
      )}
    </svg>
  );
}

function Food({ kind }: { kind: (typeof FOODS)[number] }) {
  switch (kind) {
    case 'grains':
      return (
        <path
          className={styles.garnish}
          d="M20 40l30-16M95 25l16 30M60 90l34 6M15 125l14-30M118 122l26-18"
        />
      );
    case 'seeds':
      return (
        <path
          className={styles.garnishDots}
          d="M30 30h.1M100 18h.1M66 72h.1M130 84h.1M22 110h.1M94 130h.1"
        />
      );
    case 'sauce':
      return (
        <path className={styles.garnish} d="M-10 40q42-46 85 0t85 0M-10 115q42-46 85 0t85 0" />
      );
    case 'leaves':
      return (
        <path
          className={styles.garnishLeaf}
          d="M24 60q4-38 40-40q-4 38-40 40zM92 130q-8-34 22-52q12 34-22 52z"
        />
      );
  }
}
