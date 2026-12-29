import type { CSSProperties } from 'react';

import { t } from '@/i18n';

import type { Sky } from './useWeather';
import styles from './Window.module.css';

const DROPS = Array.from({ length: 18 }, (_, index) => index);

/** The kitchen window: the sky that the person chose, and a pot that steams when it is cold. */
export function Window({ sky, temperature }: { sky: Sky; temperature: number }) {
  return (
    <div className={styles.window} data-sky={sky} aria-hidden="true">
      <div className={styles.sun} />
      <div className={styles.cloud} />
      <div className={styles.cloud} />
      {(sky === 'rain' || sky === 'snow') &&
        DROPS.map((drop) => (
          <i
            key={drop}
            style={
              {
                '--x': `${String((drop * 37) % 100)}%`,
                '--late': `${String((drop * 0.31) % 2)}s`,
              } as CSSProperties
            }
          />
        ))}
      <strong>{t('weather.degrees', { degrees: String(temperature) })}</strong>
      <svg viewBox="0 0 200 90" focusable="false" data-steam={temperature <= 12 || undefined}>
        <path
          className={styles.steam}
          d="M75 30c-12-12 12-16 0-28M100 30c-12-12 12-16 0-28M125 30c-12-12 12-16 0-28"
        />
        <path d="M45 38h110v12H45zM52 50h96l-6 34q-2 6-8 6H66q-6 0-8-6zM28 54h24v8H30zM148 54h24v8h-22z" />
      </svg>
    </div>
  );
}
