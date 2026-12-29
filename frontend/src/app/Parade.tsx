import { FoodPicture } from '@/features/pictures/FoodPicture';
import type { Food } from '@/features/pictures/foods';

import styles from './Parade.module.css';

const WALKERS: readonly Food[] = [
  'tomato',
  'fish',
  'garlic',
  'chili',
  'bread',
  'shrimp',
  'lemon',
  'mushroom',
  'eggplant',
  'egg',
  'corn',
  'cheese',
  'carrot',
  'rice',
];

/** The market goes home along the bottom of every page. */
export function Parade() {
  return (
    <div className={styles.parade} aria-hidden="true">
      {['first', 'second'].map((group) => (
        <div key={group} className={styles.group}>
          {WALKERS.map((food) => (
            <FoodPicture key={food} food={food} className={styles.walker} />
          ))}
        </div>
      ))}
    </div>
  );
}
