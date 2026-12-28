import { useInfiniteQuery, useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { useCurrentUser } from '@/features/accounts/useSession';
import {
  block,
  countUnread,
  dataOf,
  follow,
  getFeed,
  getReactions,
  getRelation,
  listComments,
  listNotifications,
  listRecipes,
  react,
  type ReactionKind,
  takeReactionBack,
  unblock,
  unfollow,
} from '@/lib/api';

/** Everything that shows people starts with this key. */
export const COMMUNITY = ['community'];

const firstPage = undefined as string | undefined;
const nextPage = (page: { next_cursor: string | null }) => page.next_cursor ?? undefined;

export function useRefreshCommunity() {
  const queries = useQueryClient();
  return () => queries.invalidateQueries({ queryKey: COMMUNITY });
}

export function useCookRecipes(handle: string) {
  return useInfiniteQuery({
    queryKey: ['recipes', 'cook', handle],
    queryFn: ({ pageParam, signal }) =>
      dataOf(listRecipes({ query: { cook: handle, cursor: pageParam }, signal })),
    initialPageParam: firstPage,
    getNextPageParam: nextPage,
  });
}

export function useFeed() {
  return useInfiniteQuery({
    queryKey: [...COMMUNITY, 'feed'],
    queryFn: ({ pageParam, signal }) => dataOf(getFeed({ query: { cursor: pageParam }, signal })),
    initialPageParam: firstPage,
    getNextPageParam: nextPage,
  });
}

export function useComments(slug: string) {
  return useInfiniteQuery({
    queryKey: [...COMMUNITY, 'comments', slug],
    queryFn: ({ pageParam, signal }) =>
      dataOf(listComments({ path: { slug }, query: { cursor: pageParam }, signal })),
    initialPageParam: firstPage,
    getNextPageParam: nextPage,
  });
}

export function useNews() {
  return useInfiniteQuery({
    queryKey: [...COMMUNITY, 'news'],
    queryFn: ({ pageParam, signal }) =>
      dataOf(listNotifications({ query: { cursor: pageParam }, signal })),
    initialPageParam: firstPage,
    getNextPageParam: nextPage,
  });
}

export const unreadKey = [...COMMUNITY, 'unread'];

/** How many news wait. Asked again every minute while the page is visible. */
export function useUnread() {
  const user = useCurrentUser();
  return useQuery({
    queryKey: unreadKey,
    queryFn: async ({ signal }) => (await dataOf(countUnread({ signal }))).count,
    enabled: Boolean(user),
    refetchInterval: 60_000,
  }).data;
}

export function useRelation(handle: string) {
  return useQuery({
    queryKey: [...COMMUNITY, 'relation', handle],
    queryFn: ({ signal }) => dataOf(getRelation({ path: { handle }, signal })),
  }).data;
}

const CHANGES = { follow, unfollow, block, unblock };

/** Follow or block someone, or stop. */
export function useChangeRelation(handle: string) {
  const refresh = useRefreshCommunity();
  return useMutation({
    mutationFn: (change: keyof typeof CHANGES) => dataOf(CHANGES[change]({ path: { handle } })),
    onSettled: refresh,
  });
}

export function useReactions(slug: string) {
  const refresh = useRefreshCommunity();
  const reactions = useQuery({
    queryKey: [...COMMUNITY, 'reactions', slug],
    queryFn: ({ signal }) => dataOf(getReactions({ path: { slug }, signal })),
  }).data;
  const change = useMutation({
    mutationFn: ({ kind, on }: { kind: ReactionKind; on: boolean }) =>
      dataOf((on ? react : takeReactionBack)({ path: { slug, kind } })),
    onSettled: refresh,
  });
  return { reactions, change };
}
