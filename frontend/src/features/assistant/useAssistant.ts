import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';
import { useRef } from 'react';

import { useCurrentUser } from '@/features/accounts/useSession';
import {
  cancelRun,
  dataOf,
  deleteThread,
  getThread,
  listThreads,
  type Run,
  type RunRequest,
  saveRunRecipe,
  startRun,
  type ThreadDetail,
} from '@/lib/api';

const THREADS = ['threads'];
const POLL_MS = 1500;

export function isActive(run: Run | undefined): boolean {
  return run?.status === 'queued' || run?.status === 'running';
}

/** The conversations of the signed-in person, and whether a model answers them. */
export function useThreads() {
  const user = useCurrentUser();
  return useQuery({
    queryKey: THREADS,
    queryFn: ({ signal }) => dataOf(listThreads({ signal })),
    enabled: Boolean(user),
  });
}

/** One conversation. While an answer is on its way, ask for it again. */
export function useThread(id: string | undefined) {
  return useQuery({
    queryKey: [...THREADS, id],
    queryFn: ({ signal }) => dataOf(getThread({ path: { thread_id: id ?? '' }, signal })),
    enabled: id !== undefined,
    refetchInterval: ({ state }) => (isActive(state.data?.runs.at(-1)) ? POLL_MS : false),
  });
}

export function useAsk() {
  const queries = useQueryClient();
  // The same words sent again after a lost connection keep their key: one answer, not two.
  const last = useRef({ text: '', key: '' });
  return useMutation({
    mutationFn: (body: RunRequest) => {
      const text = JSON.stringify(body);
      if (last.current.text !== text) last.current = { text, key: crypto.randomUUID() };
      return dataOf(startRun({ body, headers: { 'idempotency-key': last.current.key } }));
    },
    onSuccess: (run) => {
      last.current = { text: '', key: '' };
      queries.setQueryData([...THREADS, run.thread_id], (thread?: ThreadDetail) => ({
        id: run.thread_id,
        title: run.question,
        updated_at: run.created_at,
        ...thread,
        runs: [...(thread?.runs ?? []).filter(({ id }) => id !== run.id), run],
      }));
      return queries.invalidateQueries({ queryKey: THREADS, exact: true });
    },
  });
}

export function useCancelRun() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (run: Run) => dataOf(cancelRun({ path: { run_id: run.id } })),
    onSettled: () => queries.invalidateQueries({ queryKey: THREADS }),
  });
}

export function useSaveRecipe() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (run: Run) => dataOf(saveRunRecipe({ path: { run_id: run.id } })),
    onSuccess: () => queries.invalidateQueries({ queryKey: THREADS }),
  });
}

export function useDeleteThread() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (id: string) => dataOf(deleteThread({ path: { thread_id: id } })),
    onSuccess: (_, id) => {
      queries.removeQueries({ queryKey: [...THREADS, id] });
      return queries.invalidateQueries({ queryKey: THREADS, exact: true });
    },
  });
}
