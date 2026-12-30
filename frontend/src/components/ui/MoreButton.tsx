import { t } from '@/i18n';

import { Button } from './Button';

interface MoreButtonProps {
  query: { hasNextPage: boolean; isFetchingNextPage: boolean; fetchNextPage: () => unknown };
}

/** Bring the next page of a list, when there is one. */
export function MoreButton({ query }: MoreButtonProps) {
  if (!query.hasNextPage) return null;
  return (
    <Button
      aria-disabled={query.isFetchingNextPage}
      onClick={() => {
        if (!query.isFetchingNextPage) query.fetchNextPage();
      }}
    >
      {t('search.more')}
    </Button>
  );
}
