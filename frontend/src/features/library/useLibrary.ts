import {
  useInfiniteQuery,
  useMutation,
  type UseMutationOptions,
  useQuery,
  useQueryClient,
} from '@tanstack/react-query';

import {
  addFavorite,
  addToCollection,
  dataOf,
  getKept,
  type KeptState,
  listCollections,
  listFavorites,
  removeFavorite,
  removeFromCollection,
} from '@/lib/api';

/** Everything that shows kept recipes starts with this key. */
const LIBRARY = ['library'];

export function useRefreshLibrary() {
  const queries = useQueryClient();
  return () => queries.invalidateQueries({ queryKey: LIBRARY });
}

export function useFavorites() {
  return useInfiniteQuery({
    queryKey: [...LIBRARY, 'favorites'],
    queryFn: ({ signal, pageParam }) =>
      dataOf(listFavorites({ query: { cursor: pageParam }, signal })),
    initialPageParam: undefined as string | undefined,
    getNextPageParam: (last) => last.next_cursor ?? undefined,
  });
}

export function useCollections() {
  return useQuery({
    queryKey: [...LIBRARY, 'collections'],
    queryFn: async ({ signal }) => (await dataOf(listCollections({ signal }))).items,
  });
}

export const collectionKey = (id: string) => [...LIBRARY, 'collection', id];

export function useKept(slug: string) {
  return useQuery({
    queryKey: [...LIBRARY, 'kept', slug],
    queryFn: ({ signal }) => dataOf(getKept({ path: { slug }, signal })),
  });
}

/** Show the change at once, and take it back if the server refuses. */
function useKeptChange<Change>(
  slug: string,
  send: (change: Change) => Promise<unknown>,
  apply: (state: KeptState, change: Change) => KeptState,
) {
  const queries = useQueryClient();
  const queryKey = [...LIBRARY, 'kept', slug];
  const options: UseMutationOptions<unknown, Error, Change, { before?: KeptState }> = {
    mutationFn: send,
    onMutate: async (change) => {
      await queries.cancelQueries({ queryKey });
      const before = queries.getQueryData<KeptState>(queryKey);
      if (before) queries.setQueryData(queryKey, apply(before, change));
      return { before };
    },
    onError: (_error, _change, context) => {
      if (context?.before) queries.setQueryData(queryKey, context.before);
    },
    onSettled: () => queries.invalidateQueries({ queryKey: LIBRARY }),
  };
  return useMutation(options);
}

export function useSetFavorite(slug: string) {
  return useKeptChange<boolean>(
    slug,
    (favorite) => dataOf((favorite ? addFavorite : removeFavorite)({ path: { slug } })),
    (state, favorite) => ({ ...state, favorite }),
  );
}

export function useSetCollected(slug: string) {
  return useKeptChange<{ id: string; contains: boolean }>(
    slug,
    ({ id, contains }) =>
      dataOf(
        (contains ? addToCollection : removeFromCollection)({ path: { collection_id: id, slug } }),
      ),
    (state, change) => ({
      ...state,
      collections: state.collections.map((item) =>
        item.id === change.id ? { ...item, contains: change.contains } : item,
      ),
    }),
  );
}
