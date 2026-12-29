import { useQuery } from '@tanstack/react-query';

import { dataOf, getRecipe } from '@/lib/api';

export function useRecipe(slug: string, enabled = true) {
  return useQuery({
    queryKey: ['recipe', slug],
    queryFn: ({ signal }) => dataOf(getRecipe({ path: { slug }, signal })),
    enabled,
  });
}
