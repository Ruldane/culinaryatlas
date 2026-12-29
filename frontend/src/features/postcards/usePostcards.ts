import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  dataOf,
  deletePostcard,
  listPostcards,
  type NewPostcard,
  openPostcard,
  throwPostcardAway,
  writePostcard,
} from '@/lib/api';

const CARDS = ['postcards'];

export function usePostcards() {
  return useQuery({
    queryKey: CARDS,
    queryFn: async ({ signal }) => (await dataOf(listPostcards({ signal }))).items,
  });
}

export function useWritePostcard() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (body: NewPostcard) => dataOf(writePostcard({ body })),
    onSuccess: () => queries.invalidateQueries({ queryKey: CARDS }),
  });
}

export function useDeletePostcard() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => dataOf(deletePostcard({ path: { card_id: id } })),
    onSuccess: () => queries.invalidateQueries({ queryKey: CARDS }),
  });
}

/** What the holder of a link can do. */
export function useReceivedCard(secret: string) {
  const headers = { 'X-Link-Secret': secret };
  return {
    open: useMutation({ mutationFn: () => dataOf(openPostcard({ headers })) }),
    throwAway: useMutation({ mutationFn: () => dataOf(throwPostcardAway({ headers })) }),
  };
}
