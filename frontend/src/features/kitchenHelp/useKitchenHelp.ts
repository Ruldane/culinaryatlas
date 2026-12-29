import { useMutation, useQuery } from '@tanstack/react-query';

import { dataOf, getKitchenHelp, type KitchenHelp } from '@/lib/api';

const POLL_MS = 1500;

const isOver = (help: KitchenHelp | undefined) =>
  help?.status === 'succeeded' || help?.status === 'failed';

/** Ask a model for something that takes a while, then look until the answer is there. */
export function useKitchenHelp<Question>(ask: (question: Question) => Promise<KitchenHelp>) {
  const request = useMutation({ mutationFn: ask });
  const id = request.data?.id;
  const { data, error } = useQuery({
    queryKey: ['kitchen-help', id],
    queryFn: ({ signal }) => dataOf(getKitchenHelp({ path: { request_id: id ?? '' }, signal })),
    enabled: Boolean(id),
    refetchInterval: ({ state }) => (isOver(state.data) ? false : POLL_MS),
  });
  const problem = request.error ?? error;
  return {
    ask: request.mutateAsync,
    help: isOver(data) ? data : undefined,
    problem,
    working: request.isPending || Boolean(id && !problem && !isOver(data)),
  };
}
