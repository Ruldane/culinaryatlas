import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useCollections, useFavorites } from '@/features/library/useLibrary';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { countRecipes, t } from '@/i18n';

import styles from './library.module.css';
import { MoreButton } from '@/components/ui/MoreButton';

export function SavedPage() {
  return <RequireUser>{() => <Saved />}</RequireUser>;
}

/** Favorites, and the collections beside them. */
function Saved() {
  const favorites = useFavorites();
  const collections = useCollections();
  const recipes = favorites.data?.pages.flatMap((page) => page.items);
  const problem = favorites.error ?? collections.error;
  return (
    <div className={styles.page}>
      <PageTitle>{t('saved.title')}</PageTitle>
      <h1>{t('saved.title')}</h1>
      <HowItWorks tool="saved" />
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      <section aria-labelledby="collections-title">
        <h2 id="collections-title">{t('saved.collections')}</h2>
        {collections.data?.length === 0 && <p>{t('saved.collections.empty')}</p>}
        <ul className={styles.shelves}>
          {collections.data?.map(({ id, name, recipe_count }) => (
            <li key={id}>
              <Link to={`/saved/${id}`}>{name}</Link>
              <small>{countRecipes(recipe_count)}</small>
            </li>
          ))}
        </ul>
      </section>
      <section aria-labelledby="favorites-title">
        <h2 id="favorites-title">{t('saved.favorites')}</h2>
        {recipes?.length === 0 && (
          <EmptyPlate foods={['chili', 'corn', 'mushroom', 'lemon']}>
            <p>
              {t('saved.empty')} <Link to="/recipes">{t('saved.browse')}</Link>
            </p>
          </EmptyPlate>
        )}
        {recipes && <RecipeRows recipes={recipes} />}
        <MoreButton query={favorites} />
      </section>
    </div>
  );
}
