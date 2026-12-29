import styles from './pictures.module.css';
import { FOODS, type Food } from './foods';

/** The drawing of one food. It decorates a name that is written beside it. */
export function FoodPicture({ food, className }: { food: Food; className?: string }) {
  return (
    <svg
      viewBox="0 0 100 100"
      className={[styles.picture, className].filter(Boolean).join(' ')}
      aria-hidden="true"
      focusable="false"
    >
      {FOODS[food].map(([path, paint]) => (
        <path key={path} d={path} fill={paint ? `var(--paint-${paint})` : 'none'} />
      ))}
    </svg>
  );
}
