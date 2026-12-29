import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';
import { Orbit } from '@/features/pictures/Orbit';

import styles from './WelcomeScene.module.css';

const AROUND: readonly Food[] = ['lemon', 'fish', 'chili', 'wheat', 'eggplant', 'shrimp', 'garlic'];
const SERVED: readonly Food[] = ['rice', 'tomato', 'egg', 'herb', 'mushroom', 'carrot'];
const LETTERS_FOR_ONE_FOOD = 3;
const FARTHEST_LOOK = 24;

interface WelcomeSceneProps {
  /** Letters typed so far, but never which ones. */
  letters: number;
  /** A secret is being typed: the cover comes down, and looks away. */
  secret: boolean;
}

/** A plate that fills while a name is typed, and a cover that never looks at passwords. */
export function WelcomeScene({ letters, secret }: WelcomeSceneProps) {
  const served = Math.ceil(letters / LETTERS_FOR_ONE_FOOD);
  const look = (Math.min(letters, FARTHEST_LOOK) / FARTHEST_LOOK) * 10 - 5;
  return (
    <div className={styles.scene} data-secret={secret} aria-hidden="true">
      <Orbit foods={AROUND} className={styles.table}>
        <svg viewBox="0 0 400 400" focusable="false" className={styles.plate}>
          <circle cx="200" cy="200" r="190" className={styles.china} />
          <circle cx="200" cy="200" r="168" className={styles.rim} />
          <circle cx="200" cy="200" r="132" className={styles.well} />
        </svg>
        <div className={styles.food}>
          {SERVED.map((food, place) => (
            <span key={food} data-served={place < served}>
              <FoodPicture food={food} />
            </span>
          ))}
        </div>
        <svg viewBox="0 0 400 400" focusable="false" className={styles.cover}>
          <path d="M60 268c0-86 60-146 140-146s140 60 140 146z" className={styles.dome} />
          <path d="M92 236c8-44 34-72 72-84" className={styles.shine} />
          <rect x="44" y="262" width="312" height="22" rx="11" className={styles.edge} />
          <circle cx="200" cy="108" r="16" className={styles.edge} />
          <g className={styles.open}>
            <circle cx="168" cy="206" r="17" />
            <circle cx="232" cy="206" r="17" />
            <g className={styles.pupils} style={{ transform: `translateX(${String(look)}px)` }}>
              <circle cx="168" cy="210" r="8" />
              <circle cx="232" cy="210" r="8" />
            </g>
          </g>
          <path d="M152 208q16 14 32 0M216 208q16 14 32 0" className={styles.shut} />
          <path d="M186 238q14 12 28 0" className={styles.smile} />
        </svg>
      </Orbit>
    </div>
  );
}
