import { keepPreviousData, useInfiniteQuery } from '@tanstack/react-query';

import { dataOf, listRecipes } from '@/lib/api';

import { type Filters, toQuery } from './filters';

/** Recipes that match, page after page. */
export function useRecipes(filters: Filters, limit = 12) {
  return useInfiniteQuery({
    queryKey: ['recipes', filters, limit],
    queryFn: ({ pageParam, signal }) =>
      dataOf(listRecipes({ query: { ...toQuery(filters), limit, cursor: pageParam }, signal })),
    initialPageParam: undefined as string | undefined,
    getNextPageParam: (page) => page.next_cursor ?? undefined,
    // The old results stay in place until the new ones arrive, so the page does not jump.
    placeholderData: keepPreviousData,
  });
}
