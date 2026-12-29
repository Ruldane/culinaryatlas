import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';

import { FormPage } from '@/components/forms/FormPage';
import { describeProblem } from '@/components/forms/problems';
import { RequireUser } from '@/features/accounts/RequireUser';
import { useStartRecipe } from '@/features/studio/useStudio';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { formatDate, t } from '@/i18n';
import { dataOf, listOwnRecipes, type OwnRecipe } from '@/lib/api';

import styles from './studio.module.css';

export function StudioPage() {
  return <RequireUser>{() => <Studio />}</RequireUser>;
}

/** The recipes of a cook, and where each one stands. */
function Studio() {
  const start = useStartRecipe();
  const { data, error } = useQuery({
    queryKey: ['own-recipes'],
    queryFn: async ({ signal }) => (await dataOf(listOwnRecipes({ signal }))).items,
  });
  const problem = start.error ?? error;
  return (
    <FormPage
      title={t('studio.title')}
      text={t('studio.text')}
      help={<HowItWorks tool="studio" />}
      aside={
        <button
          type="button"
          onClick={() => {
            if (!start.isPending) start.mutate(undefined);
          }}
        >
          {t('studio.start')}
        </button>
      }
    >
      {problem && <p role="alert">{describeProblem(problem)}</p>}
      {data?.length === 0 && (
        <EmptyPlate foods={['wheat', 'egg', 'butter', 'milk']}>
          <p>{t('studio.empty')}</p>
        </EmptyPlate>
      )}
      {data && data.length > 0 && (
        <ul className={styles.recipes}>
          {data.map((recipe) => (
            <OwnRecipeRow key={recipe.id} recipe={recipe} />
          ))}
        </ul>
      )}
    </FormPage>
  );
}

function OwnRecipeRow({ recipe }: { recipe: OwnRecipe }) {
  const status = recipe.withdrawn ? 'withdrawn' : recipe.status;
  return (
    <li>
      <Link className={styles.name} to={`/studio/${recipe.id}`}>
        {recipe.title || t('studio.untitled')}
      </Link>
      <span className={styles.status} data-status={status}>
        {t(`studio.status.${status}`)}
      </span>
      <small>{t('studio.updated', { date: formatDate(recipe.updated_at) })}</small>
      {recipe.slug && <Link to={`/recipes/${recipe.slug}`}>{t('studio.public')}</Link>}
    </li>
  );
}
