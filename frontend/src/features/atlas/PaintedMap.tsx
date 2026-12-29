import type { CSSProperties, MouseEvent, ReactNode } from 'react';

import styles from './PaintedMap.module.css';
import { useWorld, type World } from './shapes';

interface PaintedMapProps {
  /** How much color each country has, from 0 to 1. A country that is not here stays empty. */
  shares: Partial<Record<string, number>>;
  /** Code of the country that the page talks about. */
  chosen?: string | undefined;
  onChoose?: (code: string) => void;
  /** What is drawn over the countries. */
  children?: (world: World) => ReactNode;
}

/**
 * A map that is painted by numbers. It is for the eyes and the pointer: each page that shows it
 * also says the same in words, with a control for the keyboard.
 */
export function PaintedMap({ shares, chosen, onChoose, children }: PaintedMapProps) {
  const world = useWorld();

  function choose(event: MouseEvent) {
    const code = (event.target as Element).closest('[data-code]')?.getAttribute('data-code');
    if (code && code in shares) onChoose?.(code);
  }

  return (
    <div className={styles.map} aria-hidden="true">
      <svg
        viewBox={`0 0 4000 ${String(world?.height ?? 1870)}`}
        focusable="false"
        onClick={onChoose && choose}
      >
        {world &&
          Object.entries(world.countries).map(([code, path]) => {
            const share = shares[code];
            return (
              <path
                key={code}
                d={path}
                data-code={code}
                data-painted={share !== undefined || undefined}
                data-chosen={code === chosen || undefined}
                style={{ '--share': `${String(Math.round((share ?? 0) * 100))}%` } as CSSProperties}
              />
            );
          })}
        {world &&
          Object.entries(world.dots).map(([code, [x, y]]) => {
            const share = shares[code];
            if (share === undefined || code in world.countries) return null;
            return (
              <circle
                key={code}
                cx={x}
                cy={y}
                r="16"
                data-code={code}
                data-painted=""
                data-chosen={code === chosen || undefined}
                style={{ '--share': `${String(Math.round(share * 100))}%` } as CSSProperties}
              />
            );
          })}
        {world && children?.(world)}
      </svg>
    </div>
  );
}
