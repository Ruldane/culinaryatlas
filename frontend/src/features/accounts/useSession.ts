import { queryOptions, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { dropTicks } from '@/features/pocket/ticks';
import { dataOf, getSession, type SessionState, setCsrfToken, signIn, signOut } from '@/lib/api';
import { forgetKept } from '@/lib/pocket';

function remember(state: SessionState): SessionState {
  setCsrfToken(state.csrf_token);
  return state;
}

export const sessionQuery = queryOptions({
  queryKey: ['session'],
  queryFn: async ({ signal }) => remember(await dataOf(getSession({ signal }))),
  staleTime: 5 * 60_000,
});

/** Who is signed in: `undefined` while unknown, `null` for a visitor. */
export function useCurrentUser() {
  return useQuery(sessionQuery).data?.user;
}

export function useSignIn() {
  const queries = useQueryClient();
  return async (email: string, password: string, code = '') => {
    const state = remember(await dataOf(signIn({ body: { email, password, code } })));
    // This device may still hold what someone else opened.
    forgetKept();
    queries.setQueryData(sessionQuery.queryKey, state);
  };
}

/** Leave nothing private on the screen or in memory. */
export function useForgetSession() {
  const queries = useQueryClient();
  return () => {
    setCsrfToken(null);
    forgetKept();
    dropTicks();
    // Replaced, not removed: the screens that are open must see the change.
    queries.setQueryData(sessionQuery.queryKey, { user: null, csrf_token: null });
    queries.removeQueries({ predicate: ({ queryKey }) => queryKey[0] !== 'session' });
  };
}

export function useSignOut() {
  // Even when the session had already ended.
  return useMutation({ mutationFn: () => dataOf(signOut()), onSettled: useForgetSession() });
}
