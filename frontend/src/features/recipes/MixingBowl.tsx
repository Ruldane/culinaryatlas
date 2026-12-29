import type { CSSProperties } from 'react';

import { FoodPicture } from '@/features/pictures/FoodPicture';
import { pictureOf } from '@/features/pictures/pictureOf';
import { t } from '@/i18n';

import styles from './MixingBowl.module.css';

interface MixingBowlProps {
  /** Names of the ingredients that are ticked, in the order of the ticks. */
  ready: readonly string[];
  total: number;
}

/** What is ticked falls into a bowl. When all of it is there, the bowl says so. */
export function MixingBowl({ ready, total }: MixingBowlProps) {
  const full = ready.length === total;
  return (
    <div className={styles.bowl} data-full={full}>
      <div className={styles.foods} aria-hidden="true">
        {ready.map((name, position) => (
          <span
            key={`${String(position)} ${name}`}
            // Never two at the same place, and always the same place for the same line.
            style={
              {
                '--left': `${String(18 + ((position * 37) % 56))}%`,
                '--lean': `${String(((position * 53) % 70) - 35)}deg`,
              } as CSSProperties
            }
          >
            <FoodPicture food={pictureOf(name) ?? 'spice'} />
          </span>
        ))}
      </div>
      <svg viewBox="0 0 200 90" aria-hidden="true" focusable="false">
        <path d="M6 8h188c0 50-34 78-94 78S6 58 6 8z" />
        <path d="M24 34c30 10 122 10 152 0" />
      </svg>
      <p role="status">
        {full ? t('recipe.bowl.full') : t('recipe.bowl', { ready: ready.length, total })}
      </p>
    </div>
  );
}
