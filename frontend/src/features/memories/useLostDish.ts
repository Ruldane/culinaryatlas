import { useMutation, useQuery } from '@tanstack/react-query';

import { answerMemory, dataOf, getMemory, type MemoryRound, tellMemory } from '@/lib/api';

const POLL_MS = 1500;

const isOver = (round: MemoryRound | undefined) =>
  round?.status === 'succeeded' || round?.status === 'failed';

/** The search for a dish: tell, answer, and look until each round is over. */
export function useLostDish() {
  const tell = useMutation({
    mutationFn: (memory: string) => dataOf(tellMemory({ body: { memory } })),
  });
  const answer = useMutation({
    mutationFn: ({ id, answers }: { id: string; answers: string[] }) =>
      dataOf(answerMemory({ path: { round_id: id }, body: { answers } })),
  });
  // The last round that was asked.
  const asked = answer.data ?? tell.data;
  const { data, error } = useQuery({
    queryKey: ['memories', asked?.id],
    queryFn: ({ signal }) => dataOf(getMemory({ path: { round_id: asked?.id ?? '' }, signal })),
    enabled: Boolean(asked),
    refetchInterval: ({ state }) => (isOver(state.data) ? false : POLL_MS),
  });
  return {
    tell: tell.mutateAsync,
    answer: answer.mutateAsync,
    /** What the detective knows so far, even while it thinks. */
    asked,
    round: isOver(data) ? data : undefined,
    error,
    working: Boolean(asked && !error && !isOver(data)),
    startAgain: () => {
      answer.reset();
      tell.reset();
    },
  };
}
