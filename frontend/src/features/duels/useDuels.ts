import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { dataOf, listDuels, type NewDuel, startDuel, voteInDuel, withdrawDuel } from '@/lib/api';

// Under the journal: a dish that is cooked can open a vote.
const DUELS = ['journal', 'duels'];

export function useDuels() {
  return useQuery({
    queryKey: DUELS,
    queryFn: async ({ signal }) => (await dataOf(listDuels({ signal }))).items,
  });
}

function useChange<Values>(change: (values: Values) => Promise<unknown>) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: change,
    onSuccess: () => queries.invalidateQueries({ queryKey: DUELS }),
  });
}

export const useStartDuel = () => useChange((body: NewDuel) => dataOf(startDuel({ body })));

export const useVote = (id: string) =>
  useChange((slug: string) => dataOf(voteInDuel({ path: { duel_id: id }, body: { slug } })));

export const useWithdrawDuel = (id: string) =>
  useChange(() => dataOf(withdrawDuel({ path: { duel_id: id } })));
