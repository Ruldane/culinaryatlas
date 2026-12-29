import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { useCurrentUser } from '@/features/accounts/useSession';
import { addTick, dropTick, withTicks } from '@/features/pocket/ticks';
import { useTicks } from '@/features/pocket/usePocket';
import {
  ApiFailure,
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
    queryFn: ({ signal }) => dataOf(listPantry({ signal })),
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
  const ticks = useTicks();
  return useQuery({
    queryKey: listKey(id),
    queryFn: ({ signal }) => dataOf(getShoppingList({ path: { list_id: id }, signal })),
    // What was ticked without network counts, whatever the site still says.
    select: (list) => withTicks(list, ticks),
  });
}

/**
 * Tick at once, because a shop often has a poor connection. A refusal takes the tick back.
 * Without network the tick waits on this device: see useTellTicks.
 */
export function useChangeItem(listId: string) {
  const queries = useQueryClient();
  const queryKey = listKey(listId);
  const person = useCurrentUser()?.handle ?? '';
  return useMutation({
    mutationFn: async ({ id, ...body }: ItemChange & { id: string }) => {
      const tick = { person, list: listId, item: id, bought: body.bought === true };
      try {
        await dataOf(changeShoppingItem({ path: { list_id: listId, item_id: id }, body }));
        // An older word on the same line has nothing left to say.
        dropTick(tick);
        dropTick({ ...tick, bought: !tick.bought });
      } catch (error) {
        const unreachable = error instanceof ApiFailure && error.code === 'unreachable';
        if (body.bought === undefined || !unreachable) throw error;
        addTick(tick);
      }
    },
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
