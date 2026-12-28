import { useQuery } from '@tanstack/react-query';
import { useParams } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { MoreButton } from '@/components/ui/MoreButton';
import { Notice } from '@/components/ui/Notice';
import { PageTitle } from '@/components/ui/PageTitle';
import { Waiting } from '@/components/ui/Waiting';
import { useCurrentUser } from '@/features/accounts/useSession';
import { CookActions } from '@/features/community/CookActions';
import { COMMUNITY, useCookRecipes } from '@/features/community/useCommunity';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { t } from '@/i18n';
import { ApiFailure, dataOf, getProfile } from '@/lib/api';

import styles from './accounts.module.css';

/** Public page of a person. */
export function CookPage() {
  const user = useCurrentUser();
  const { handle = '' } = useParams();
  const { data: cook, error } = useQuery({
    queryKey: [...COMMUNITY, 'cook', handle],
    queryFn: ({ signal }) => dataOf(getProfile({ path: { handle }, signal })),
    retry: false,
  });
  if (error instanceof ApiFailure && error.status === 404) {
    return <Notice title={t('cook.missing.title')} text={t('cook.missing.text')} />;
  }
  if (error) return <Notice title={t('error.title')} text={describeProblem(error)} />;
  if (!cook) return <Waiting />;
  return (
    <article className={styles.cook}>
      <PageTitle>{cook.display_name}</PageTitle>
      <h1>{cook.display_name}</h1>
      <p className={styles.handle}>@{cook.handle}</p>
      <p className={styles.biography}>{cook.biography || t('cook.empty')}</p>
      <p>
        {cook.follower_count === 1
          ? t('cook.followers.one')
          : t('cook.followers.many', { count: cook.follower_count })}
      </p>
      {user && <CookActions cook={cook} />}
      <CookRecipes handle={cook.handle} />
    </article>
  );
}

function CookRecipes({ handle }: { handle: string }) {
  const query = useCookRecipes(handle);
  const recipes = query.data?.pages.flatMap((page) => page.items);
  if (!recipes) return null;
  return (
    <section className={styles.recipes} aria-labelledby="cook-recipes-title">
      <h2 id="cook-recipes-title">{t('cook.recipes')}</h2>
      {recipes.length === 0 ? <p>{t('cook.recipes.empty')}</p> : <RecipeRows recipes={recipes} />}
      <MoreButton query={query} />
    </section>
  );
}
