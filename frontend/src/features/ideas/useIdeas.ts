import { useQuery } from '@tanstack/react-query';

import { dataOf, findNextBuys, getCousins, getTimeline, planAgainstWaste } from '@/lib/api';
import { today } from '@/i18n/days';

// They change with the pantry, so they share its key.
const FROM_PANTRY = ['planning', 'ideas'];
const DAYS = 7;

export function useWastePlan() {
  const query = { start: today(), days: DAYS };
  return useQuery({
    queryKey: [...FROM_PANTRY, 'waste', query],
    queryFn: ({ signal }) => dataOf(planAgainstWaste({ query, signal })),
  });
}

export function useNextBuys() {
  return useQuery({
    queryKey: [...FROM_PANTRY, 'next-buys'],
    queryFn: ({ signal }) => dataOf(findNextBuys({ signal })),
  });
}

export function useTimeline(slugs: string[]) {
  return useQuery({
    queryKey: ['timeline', slugs],
    queryFn: ({ signal }) => dataOf(getTimeline({ query: { slug: slugs }, signal })),
    enabled: slugs.length > 0,
  });
}

export function useCousins(slug: string) {
  return useQuery({
    queryKey: ['cousins', slug],
    queryFn: async ({ signal }) => (await dataOf(getCousins({ path: { slug }, signal }))).items,
  });
}
