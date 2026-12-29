import { useQuery } from '@tanstack/react-query';
import { Link } from 'react-router';

import { describeProblem } from '@/components/forms/problems';
import { MoreButton } from '@/components/ui/MoreButton';
import { PageTitle } from '@/components/ui/PageTitle';
import { RequireUser } from '@/features/accounts/RequireUser';
import { COMMUNITY, useFeed } from '@/features/community/useCommunity';
import { RecipeRows } from '@/features/recipes/RecipeRows';
import { EmptyPlate } from '@/features/pictures/EmptyPlate';
import { HowItWorks } from '@/features/help/HowItWorks';
import { t } from '@/i18n';
import { dataOf, listFollowing } from '@/lib/api';
import library from '@/pages/library/library.module.css';

import styles from './community.module.css';

export function FeedPage() {
  return <RequireUser>{() => <Feed />}</RequireUser>;
}

/** New recipes of the cooks that the person follows. The date alone decides the order. */
function Feed() {
  const feed = useFeed();
  const following = useQuery({
    queryKey: [...COMMUNITY, 'following'],
    queryFn: async ({ signal }) => (await dataOf(listFollowing({ signal }))).items,
  });
  const items = feed.data?.pages.flatMap((page) => page.items) ?? [];
  const authors = new Map(items.map(({ recipe, author }) => [recipe.slug, author]));
  return (
    <div className={library.page}>
      <PageTitle>{t('feed.title')}</PageTitle>
      <h1>{t('feed.title')}</h1>
      <HowItWorks tool="feed" />
      {feed.error && <p role="alert">{describeProblem(feed.error)}</p>}
      {feed.data && items.length === 0 && (
        <EmptyPlate foods={['bread', 'tomato', 'shrimp']}>
          <p>{t('feed.empty')}</p>
        </EmptyPlate>
      )}
      <RecipeRows
        recipes={items.map(({ recipe }) => recipe)}
        heading="h2"
        action={({ slug }) => {
          const author = authors.get(slug);
          return (
            author && (
              <Link to={`/cooks/${author.handle}`}>
                {t('feed.by', { name: author.display_name })}
              </Link>
            )
          );
        }}
      />
      <MoreButton query={feed} />
      {following.data && following.data.length > 0 && (
        <section aria-labelledby="following-title">
          <h2 id="following-title">{t('feed.following')}</h2>
          <ul className={styles.names}>
            {following.data.map(({ handle, display_name }) => (
              <li key={handle}>
                <Link to={`/cooks/${handle}`}>{display_name}</Link>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
