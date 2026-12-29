import type { ReactNode } from 'react';
import { Link } from 'react-router';

import { formatMoment, t } from '@/i18n';

import { type Coin, writePrice } from './coins';
import styles from './MenuCard.module.css';

interface MenuCardProps {
  name: string;
  host: string;
  /** Missing while the person has not chosen it yet. */
  opensAt: string | undefined;
  coin: Coin;
  dishes: { slug: string; title: string; price: number }[];
  /** What a person can do with one dish. */
  tools?: (slug: string) => ReactNode;
  children?: ReactNode;
}

/** The front of the restaurant: an awning, a sign, and the menu under it. */
export function MenuCard({ name, host, opensAt, coin, dishes, tools, children }: MenuCardProps) {
  return (
    <div className={styles.front}>
      <div className={styles.awning} aria-hidden="true" />
      <div className={styles.menu}>
        <p className={styles.sign}>{name || t('supper.unnamed')}</p>
        <p>
          {opensAt && <span>{formatMoment(opensAt)}</span>}
          {host && <span>{t('supper.host', { name: host })}</span>}
        </p>
        <ul>
          {dishes.map(({ slug, title, price }) => (
            <li key={slug}>
              <Link to={`/recipes/${slug}`}>{title}</Link>
              <span className={styles.dots} aria-hidden="true" />
              <span>{writePrice(price, coin)}</span>
              {tools?.(slug)}
            </li>
          ))}
        </ul>
        {dishes.length === 0 && <p>{t('supper.empty')}</p>}
        {children}
      </div>
    </div>
  );
}
