import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useNextBuys } from '@/features/ideas/useIdeas';
import { FoodPicture } from '@/features/pictures/FoodPicture';
import { pictureOf } from '@/features/pictures/pictureOf';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { countRecipes, t } from '@/i18n';
import type { NextBuy } from '@/lib/api';

import styles from './ideas.module.css';

export function NextBuysPage() {
  return <RequireUser>{() => <NextBuys />}</RequireUser>;
}

function NextBuys() {
  const { data, error } = useNextBuys();
  return (
    <div className={styles.page}>
      <PageTitle>{t('nextBuys.title')}</PageTitle>
      <header>
        <h1>{t('nextBuys.title')}</h1>
        <HowItWorks tool="nextBuys" />
        {data && data.items.length > 0 && (
          <p>{t('nextBuys.text', { ready: countRecipes(data.ready) })}</p>
        )}
      </header>
      {error && <p role="alert">{describeProblem(error)}</p>}
      {!data && !error && <Waiting />}
      {data?.items.length === 0 && (
        <EmptyPlate foods={['onion', 'rice', 'lemon', 'mushroom']}>
          <p>
            {t('nextBuys.empty')} <Link to="/pantry">{t('waste.empty.pantry')}</Link>
          </p>
        </EmptyPlate>
      )}
      {data && (
        <ul className={styles.buys}>
          {data.items.map((item) => (
            <Buy key={item.name} item={item} />
          ))}
        </ul>
      )}
    </div>
  );
}

function Buy({ item }: { item: NextBuy }) {
  const food = pictureOf(item.name);
  return (
    <li data-reveal="">
      <span className={styles.food}>{food && <FoodPicture food={food} />}</span>
      <div>
        <h2>{item.name}</h2>
        <p>{t('nextBuys.opens', { recipes: countRecipes(item.count) })}</p>
        <ul>
          {item.recipes.map(({ slug, title }) => (
            <li key={slug}>
              <Link to={`/recipes/${slug}`}>{title}</Link>
            </li>
          ))}
        </ul>
      </div>
    </li>
  );
}
