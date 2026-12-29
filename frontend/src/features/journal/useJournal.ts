import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { useCurrentUser } from '@/features/accounts/useSession';
import {
  addCookedMeal,
  changeCookedMeal,
  type CookedMealChange,
  dataOf,
  deleteCookedMeal,
  getJournal,
  getPassport,
  type NewCookedMeal,
} from '@/lib/api';

/** The journal and the passport change together: a meal can give a stamp. */
const JOURNAL = ['journal'];

/** Cooked meals, the last one first: all of them, or those of one recipe. */
export function useJournal(slug?: string) {
  const user = useCurrentUser();
  return useInfiniteQuery({
    queryKey: [...JOURNAL, 'meals', slug],
    queryFn: ({ pageParam, signal }) =>
      dataOf(getJournal({ query: { slug, before: pageParam }, signal })),
    initialPageParam: undefined as string | undefined,
    getNextPageParam: (page) => page.next_before ?? undefined,
    enabled: Boolean(user),
  });
}

export function usePassport() {
  return useQuery({
    queryKey: [...JOURNAL, 'passport'],
    queryFn: ({ signal }) => dataOf(getPassport({ signal })),
  });
}

function useWriting<Values, Answer>(write: (values: Values) => Promise<Answer>) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: write,
    onSuccess: () => queries.invalidateQueries({ queryKey: JOURNAL }),
  });
}

export const useAddMeal = () =>
  useWriting((body: NewCookedMeal) => dataOf(addCookedMeal({ body })));

export const useChangeMeal = (id: string) =>
  useWriting((body: CookedMealChange) =>
    dataOf(changeCookedMeal({ path: { entry_id: id }, body })),
  );

export const useDeleteMeal = (id: string) =>
  useWriting(() => dataOf(deleteCookedMeal({ path: { entry_id: id } })));
