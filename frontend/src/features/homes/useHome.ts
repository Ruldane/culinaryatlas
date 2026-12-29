import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  castVote,
  dataOf,
  getHome,
  inviteHome,
  joinHome,
  leaveHome,
  listVotes,
  readHomeLink,
  renameHome,
  startHome,
  startVote,
  stopVote,
  takeOutOfHome,
  type VoteQuestion,
} from '@/lib/api';

const HOME = ['home'];
const VOTES = [...HOME, 'votes'];
/** Slow enough for a phone on the table, fast enough to see a vote end. */
const LOOK_AGAIN = 15_000;

export function useHome() {
  return useQuery({
    queryKey: HOME,
    queryFn: async ({ signal }) => (await dataOf(getHome({ signal }))).home,
  });
}

/** What the home changes: itself, and all that its people share. */
export function useChangeHome() {
  const queries = useQueryClient();
  const onSuccess = () =>
    Promise.all([
      queries.invalidateQueries({ queryKey: HOME }),
      queries.invalidateQueries({ queryKey: ['planning'] }),
    ]);
  return {
    start: useMutation({
      mutationFn: (name: string) => dataOf(startHome({ body: { name } })),
      onSuccess,
    }),
    rename: useMutation({
      mutationFn: (name: string) => dataOf(renameHome({ body: { name } })),
      onSuccess,
    }),
    invite: useMutation({ mutationFn: () => dataOf(inviteHome()) }),
    takeOut: useMutation({
      mutationFn: (handle: string) => dataOf(takeOutOfHome({ path: { handle } })),
      onSuccess,
    }),
    leave: useMutation({ mutationFn: () => dataOf(leaveHome()), onSuccess }),
    join: useMutation({
      mutationFn: (secret: string) => dataOf(joinHome({ headers: { 'X-Link-Secret': secret } })),
      onSuccess,
    }),
  };
}

export function useDoor(secret: string) {
  return useQuery({
    queryKey: ['home-link', secret],
    queryFn: ({ signal }) => dataOf(readHomeLink({ headers: { 'X-Link-Secret': secret }, signal })),
  });
}

export function useVotes() {
  return useQuery({
    queryKey: VOTES,
    queryFn: async ({ signal }) => (await dataOf(listVotes({ signal }))).items,
    refetchInterval: ({ state }) => (state.data?.some(({ open }) => open) ? LOOK_AGAIN : false),
  });
}

export function useChangeVotes() {
  const queries = useQueryClient();
  const onSuccess = () => queries.invalidateQueries({ queryKey: VOTES });
  return {
    start: useMutation({
      mutationFn: (body: VoteQuestion) => dataOf(startVote({ body })),
      onSuccess,
    }),
    cast: useMutation({
      mutationFn: ({ id, slug }: { id: string; slug: string }) =>
        dataOf(castVote({ path: { vote_id: id }, body: { slug } })),
      onSuccess,
    }),
    stop: useMutation({
      mutationFn: (id: string) => dataOf(stopVote({ path: { vote_id: id } })),
      onSuccess,
    }),
  };
}
