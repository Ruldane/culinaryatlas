import type { FoodArrival } from '@/lib/api';

import styles from './time.module.css';
import { writeYear } from './years';

/** Foods that came from elsewhere, each with the source of its date. */
export function Arrivals({
  arrivals,
  about,
}: {
  arrivals: (FoodArrival & { recipe_count?: number })[];
  /** What to add after a food, such as the number of its recipes. */
  about?: (count: number) => string;
}) {
  return (
    <ul className={styles.arrivals}>
      {arrivals.map((arrival) => (
        <li key={arrival.food}>
          <strong className={styles.year}>{writeYear(arrival)}</strong>
          <div>
            <p lang="en">
              <strong>{arrival.name}</strong>. {arrival.note}
            </p>
            <small>
              {about && arrival.recipe_count !== undefined && `${about(arrival.recipe_count)} `}
              <a href={arrival.source_url} rel="noreferrer" lang="en">
                {arrival.source_title}, {arrival.source_publisher}
              </a>
            </small>
          </div>
        </li>
      ))}
    </ul>
  );
}
