import { useQueryClient } from '@tanstack/react-query';
import { useEffect, useSyncExternalStore } from 'react';

import { sessionQuery, useCurrentUser } from '@/features/accounts/useSession';
import { ApiFailure, changeShoppingItem, dataOf, type Shopping } from '@/lib/api';
import { dropTick, onTicks, readTicks, withTicks } from '@/lib/ticks';

function onNetwork(listener: () => void) {
  window.addEventListener('online', listener);
  window.addEventListener('offline', listener);
  return () => {
    window.removeEventListener('online', listener);
    window.removeEventListener('offline', listener);
  };
}

export function useOnline(): boolean {
  return useSyncExternalStore(onNetwork, () => navigator.onLine);
}

export function useTicks() {
  return useSyncExternalStore(onTicks, readTicks);
}

/** A line that is gone, or a list that is no longer theirs: there is nothing left to tell. */
const isOver = (error: unknown) => error instanceof ApiFailure && [404, 422].includes(error.status);

const SLOWEST = 30_000;

/** Tell the site what was ticked without network, as soon as it answers again. */
export function useTellTicks() {
  const queries = useQueryClient();
  const handle = useCurrentUser()?.handle;
  const online = useOnline();
  const waiting = useTicks().some(({ person }) => person === handle);
  useEffect(() => {
    if (!handle || !online || !waiting) return;
    let left = false;
    const tell = async () => {
      // The device may have remembered the session: its token must come from the site.
      const session = await queries.query({ ...sessionQuery, staleTime: 0 });
      if (session.user?.handle !== handle || !session.csrf_token) return;
      for (const tick of readTicks().filter(({ person }) => person === handle)) {
        if (left) return;
        const path = { list_id: tick.list, item_id: tick.item };
        try {
          await dataOf(changeShoppingItem({ path, body: { bought: tick.bought } }));
          // The list on screen learns it first: without the tick, the box would blink.
          const queryKey = ['planning', 'list', tick.list];
          await queries.cancelQueries({ queryKey });
          queries.setQueryData<Shopping>(queryKey, (list) => list && withTicks(list, [tick]));
          dropTick(tick);
        } catch (error) {
          if (!isOver(error)) return;
          dropTick(tick);
        }
      }
      await queries.invalidateQueries({ queryKey: ['planning'] });
    };
    // A network that says it is back does not always answer: soon again, then less often.
    let again: ReturnType<typeof setTimeout>;
    const insist = async (delay: number) => {
      await tell().catch(() => undefined);
      if (!left) again = setTimeout(() => void insist(Math.min(delay * 2, SLOWEST)), delay);
    };
    void insist(1000);
    return () => {
      left = true;
      clearTimeout(again);
    };
  }, [handle, online, queries, waiting]);
}
