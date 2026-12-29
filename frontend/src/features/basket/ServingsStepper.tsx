import { MOST_SERVINGS } from '@/features/recipes/scaling';
import { t } from '@/i18n';

import { type BasketItem, changeServings } from './basket';
import styles from './aisles.module.css';

/** For how many people this dish is. */
export function ServingsStepper({ item }: { item: BasketItem }) {
  const { slug, title, servings } = item;
  if (servings === null) return <small>{t('basket.servings.unknown')}</small>;
  return (
    <div className={styles.stepper} role="group" aria-label={t('basket.servings.label', { title })}>
      <button
        type="button"
        className="quiet"
        aria-label={t('scale.less')}
        aria-disabled={servings <= 1}
        onClick={() => {
          if (servings > 1) changeServings(slug, servings - 1);
        }}
      >
        −
      </button>
      <output aria-label={t('basket.servings', { servings })}>{servings}</output>
      <button
        type="button"
        className="quiet"
        aria-label={t('scale.more')}
        aria-disabled={servings >= MOST_SERVINGS}
        onClick={() => {
          if (servings < MOST_SERVINGS) changeServings(slug, servings + 1);
        }}
      >
        +
      </button>
    </div>
  );
}
