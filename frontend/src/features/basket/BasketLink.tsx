import { Link } from 'react-router';

import { t } from '@/i18n';

import { useBasket } from './basket';
import styles from './basket.module.css';
import { BasketDrawing } from './PushToBasket';

/** The basket in the header. It jumps when something falls in. */
export function BasketLink() {
  const count = useBasket().length;
  return (
    <Link to="/basket" className={styles.link} data-basket="">
      <BasketDrawing key={count} className={count > 0 ? styles.jump : styles.icon} />
      <span data-word="">{t('nav.basket')}</span>{' '}
      {count > 0 && (
        <span className={styles.count}>
          <span className="visually-hidden">{t('nav.basket.count')}</span> {count}
        </span>
      )}
    </Link>
  );
}
