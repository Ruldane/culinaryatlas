import type { CSSProperties, ReactNode } from 'react';

import { FoodPicture } from './FoodPicture';
import type { Food } from './foods';
import styles from './Orbit.module.css';

interface OrbitProps {
  foods: readonly Food[];
  /** What the foods turn around. */
  children: ReactNode;
  className?: string;
}

/** Foods that turn slowly around a plate, like the moons of a planet. */
export function Orbit({ foods, children, className }: OrbitProps) {
  return (
    <div className={[styles.orbit, className].filter(Boolean).join(' ')}>
      {children}
      <div className={styles.ring} aria-hidden="true">
        {foods.map((food, position) => (
          <span
            key={food}
            className={styles.place}
            style={{ '--turn': `${String((position / foods.length) * 360)}deg` } as CSSProperties}
          >
            <FoodPicture food={food} className={styles.food} />
          </span>
        ))}
      </div>
    </div>
  );
}
