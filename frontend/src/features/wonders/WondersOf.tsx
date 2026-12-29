import { Link } from 'react-router';

import { useCurrentUser } from '@/features/accounts/useSession';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import { t } from '@/i18n';

import styles from './WondersOf.module.css';

/** What else can be done with a dish. Each page opens with the dish already chosen. */
const WAYS = [
  ['/dinners', t('wonders.dinner'), 'noodles'],
  ['/postcards', t('wonders.postcard'), 'fruit'],
] as const;

export function WondersOf({ slug }: { slug: string }) {
  const user = useCurrentUser();
  if (!user) return null;
  return (
    <section className={styles.wonders} aria-labelledby="wonders-title" data-reveal="">
      <h2 id="wonders-title">{t('wonders.title')}</h2>
      <ul>
        {WAYS.map(([path, text, food]) => (
          <li key={path}>
            <FoodPicture food={food} />
            <Link to={`${path}?recipe=${slug}`}>{text}</Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
