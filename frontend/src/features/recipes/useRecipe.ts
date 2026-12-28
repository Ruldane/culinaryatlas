import { useQuery } from '@tanstack/react-query';

import { ApiFailure, dataOf, getRecipe } from '@/lib/api';

export function useRecipe(slug: string) {
  return useQuery({
    queryKey: ['recipe', slug],
    queryFn: ({ signal }) => dataOf(getRecipe({ path: { slug }, signal })),
    // A recipe that does not exist will not appear by asking again.
    retry: (count, error) => !(error instanceof ApiFailure && error.status === 404) && count < 2,
  });
}
