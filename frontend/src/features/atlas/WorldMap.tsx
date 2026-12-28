import type { PointerEvent } from 'react';
import { Link } from 'react-router';

import { countRecipes, t } from '@/i18n';
import type { CountryItem } from '@/lib/api';

import { useWorld } from './shapes';
import styles from './WorldMap.module.css';

interface WorldMapProps {
  countries: CountryItem[];
  /** Code of the country to point out. */
  active: string | undefined;
  onActiveChange: (code: string | undefined) => void;
}

/**
 * The map is for the eyes and the pointer. The list beside it holds the same links for the
 * keyboard and for screen readers, so the map stays silent for them.
 */
export function WorldMap({ countries, active, onActiveChange }: WorldMapProps) {
  const world = useWorld();
  const shown = countries.find(({ code }) => code === active);

  function pointOut(event: PointerEvent) {
    const country = (event.target as Element).closest('[data-code]');
    onActiveChange(country?.getAttribute('data-code') ?? undefined);
  }

  return (
    <div className={styles.map} aria-hidden="true">
      <svg
        viewBox={`0 0 4000 ${String(world?.height ?? 1870)}`}
        focusable="false"
        onPointerOver={pointOut}
        onPointerLeave={() => {
          onActiveChange(undefined);
        }}
      >
        {world &&
          countries.map(({ code, recipe_count }) => {
            const path = world.countries[code];
            const dot = world.dots[code];
            if (!path && !(dot && recipe_count > 0)) return null;
            return (
              <Link
                key={code}
                to={`/atlas/${code}`}
                tabIndex={-1}
                data-code={code}
                className={recipe_count > 0 ? styles.cooked : styles.empty}
                data-active={code === active || undefined}
              >
                {path ? <path d={path} /> : <circle cx={dot?.[0]} cy={dot?.[1]} r="16" />}
              </Link>
            );
          })}
      </svg>
      <p className={styles.caption}>
        {shown && (
          <>
            <strong>{shown.name}</strong>{' '}
            {shown.recipe_count > 0 ? countRecipes(shown.recipe_count) : t('atlas.none')}
          </>
        )}
      </p>
    </div>
  );
}
