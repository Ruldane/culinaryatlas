import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  changeShoppingItem,
  dataOf,
  getMealPlan,
  getShoppingList,
  type ItemChange,
  listPantry,
  listShoppingLists,
  type Shopping,
} from '@/lib/api';

/** Everything about the pantry, the plan and the lists starts with this key. */
const PLANNING = ['planning'];

export function useRefreshPlanning() {
  const queries = useQueryClient();
  return () => queries.invalidateQueries({ queryKey: PLANNING });
}

export function usePantry() {
  return useQuery({
    queryKey: [...PLANNING, 'pantry'],
    queryFn: async ({ signal }) => (await dataOf(listPantry({ signal }))).items,
  });
}

export const PANTRY_MATCHES = [...PLANNING, 'pantry', 'matches'];

export function useMealPlan(start: string, end: string) {
  return useQuery({
    queryKey: [...PLANNING, 'meals', start, end],
    queryFn: async ({ signal }) =>
      (await dataOf(getMealPlan({ query: { start, end }, signal }))).items,
  });
}

export function useShoppingLists() {
  return useQuery({
    queryKey: [...PLANNING, 'lists'],
    queryFn: async ({ signal }) => (await dataOf(listShoppingLists({ signal }))).items,
  });
}

const listKey = (id: string) => [...PLANNING, 'list', id];

export function useShoppingList(id: string) {
  return useQuery({
    queryKey: listKey(id),
    queryFn: ({ signal }) => dataOf(getShoppingList({ path: { list_id: id }, signal })),
  });
}

/** Tick at once, because a shop often has a poor connection. A refusal takes the tick back. */
export function useChangeItem(listId: string) {
  const queries = useQueryClient();
  const queryKey = listKey(listId);
  return useMutation({
    mutationFn: ({ id, ...body }: ItemChange & { id: string }) =>
      dataOf(changeShoppingItem({ path: { list_id: listId, item_id: id }, body })),
    onMutate: async ({ id, bought }) => {
      if (bought === undefined) return {};
      await queries.cancelQueries({ queryKey });
      const before = queries.getQueryData<Shopping>(queryKey);
      if (before) {
        const items = before.items.map((item) => (item.id === id ? { ...item, bought } : item));
        queries.setQueryData(queryKey, { ...before, items });
      }
      return { before };
    },
    onError: (_error, _change, context) => {
      if (context?.before) queries.setQueryData(queryKey, context.before);
    },
    onSettled: () => queries.invalidateQueries({ queryKey: PLANNING }),
  });
}
