import { keepPreviousData, useQuery } from '@tanstack/react-query';

import { dataOf, getCountryPast, getRecipeHistory, getWorldPast } from '@/lib/api';

export function useWorldPast() {
  return useQuery({
    queryKey: ['time'],
    queryFn: ({ signal }) => dataOf(getWorldPast({ signal })),
  });
}

/** What a country could cook then. The last answer stays while the next one comes. */
export function useCountryPast(code: string, year: number) {
  return useQuery({
    queryKey: ['time', code, year],
    queryFn: ({ signal }) => dataOf(getCountryPast({ path: { code }, query: { year }, signal })),
    enabled: code !== '',
    placeholderData: keepPreviousData,
  });
}

export function useRecipeHistory(slug: string) {
  return useQuery({
    queryKey: ['time', 'recipe', slug],
    queryFn: ({ signal }) => dataOf(getRecipeHistory({ path: { slug }, signal })),
  });
}
