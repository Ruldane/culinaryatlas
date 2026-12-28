import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useRef } from 'react';

import { unreadKey } from '@/features/community/useCommunity';
import {
  dataOf,
  getConversation,
  listConversations,
  readConversation,
  sendMessage,
} from '@/lib/api';

const MESSAGES = ['messages'];

/** Nothing pushes messages to the page: it asks again while it is visible. */
const LIST_INTERVAL = 30_000;
const CONVERSATION_INTERVAL = 8_000;

export function useConversations() {
  return useQuery({
    queryKey: [...MESSAGES, 'list'],
    queryFn: async ({ signal }) => (await dataOf(listConversations({ signal }))).items,
    refetchInterval: LIST_INTERVAL,
  });
}

export function useConversation(handle: string) {
  return useInfiniteQuery({
    queryKey: [...MESSAGES, 'with', handle],
    queryFn: ({ pageParam, signal }) =>
      dataOf(getConversation({ path: { handle }, query: { cursor: pageParam }, signal })),
    initialPageParam: undefined as string | undefined,
    getNextPageParam: (page) => page.next_cursor ?? undefined,
    refetchInterval: CONVERSATION_INTERVAL,
    retry: false,
  });
}

/** Remember that the person has seen the messages on the screen. */
export function useMarkRead(handle: string) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: () => dataOf(readConversation({ path: { handle } })),
    onSuccess: async () => {
      await queries.invalidateQueries({ queryKey: [...MESSAGES, 'list'] });
      await queries.invalidateQueries({ queryKey: unreadKey });
    },
  }).mutate;
}

export function useSendMessage(handle: string) {
  const queries = useQueryClient();
  // The same key until the server has answered: a second try is never a second message.
  const attempt = useRef({ body: '', key: '' });
  return async (body: string) => {
    if (attempt.current.body !== body) attempt.current = { body, key: crypto.randomUUID() };
    const headers = { 'Idempotency-Key': attempt.current.key };
    await dataOf(sendMessage({ path: { handle }, headers, body: { body } }));
    attempt.current = { body: '', key: '' };
    await queries.invalidateQueries({ queryKey: MESSAGES });
  };
}
