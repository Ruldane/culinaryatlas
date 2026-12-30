import type { ReactNode } from 'react';

import { describeProblem } from '@/components/forms/problems';
import { Button } from '@/components/ui/Button';
import { countRecipes, t } from '@/i18n';

import type { Filters } from './filters';
import { RecipeCards } from './RecipeCards';
import styles from './RecipeResults.module.css';
import { useRecipes } from './useRecipes';

interface RecipeResultsProps {
  filters: Filters;
  /** The page is the search itself: say how many recipes were found. */
  main?: boolean;
  /** What stands at the other end of that line. */
  children?: ReactNode;
}

export function RecipeResults({ filters, main = false, children }: RecipeResultsProps) {
  const { data, error, hasNextPage, isFetchingNextPage, fetchNextPage } = useRecipes(filters);
  const [first] = data?.pages ?? [];
  let news = '';
  if (error) news = describeProblem(error);
  else if (!first) news = t('app.loading');
  else if (main && first.total > 0) news = countRecipes(first.total);
  return (
    <>
      <div className={styles.head}>
        {/* Always there: a screen reader only announces what changes inside. */}
        <p role="status" className={styles.news}>
          {news} {first?.approximate && t('search.approximate')}
        </p>
        {children}
      </div>
      {first?.total === 0 && (
        <div className={styles.nothing}>
          <h2>{t('search.nothing.title')}</h2>
          <p>{t('search.nothing.text')}</p>
          {filters.max_time && <p>{t('search.unknownTimes')}</p>}
        </div>
      )}
      <RecipeCards
        heading={main ? 'h2' : 'h3'}
        recipes={data?.pages.flatMap((page) => page.items) ?? []}
      />
      {hasNextPage && (
        <Button
          className={styles.more}
          aria-disabled={isFetchingNextPage}
          onClick={() => {
            if (!isFetchingNextPage) void fetchNextPage();
          }}
        >
          {t('search.more')}
        </Button>
      )}
    </>
  );
}
