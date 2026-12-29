import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  addCapsuleVoice,
  dataOf,
  deleteCapsule,
  hearCapsule,
  hearHeldCapsule,
  listCapsules,
  type NewCapsule,
  readCapsule,
  renewCapsuleLink,
  sealCapsule,
} from '@/lib/api';

const CAPSULES = ['capsules'];

export function useCapsules() {
  return useQuery({
    queryKey: CAPSULES,
    queryFn: async ({ signal }) => (await dataOf(listCapsules({ signal }))).items,
  });
}

function useChange<Input, Output>(change: (input: Input) => Promise<Output>) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: change,
    onSuccess: () => queries.invalidateQueries({ queryKey: CAPSULES }),
  });
}

export const useSealCapsule = () => useChange((body: NewCapsule) => dataOf(sealCapsule({ body })));

export const useAddVoice = () =>
  useChange(({ id, voice }: { id: string; voice: Blob }) =>
    dataOf(addCapsuleVoice({ path: { capsule_id: id }, body: voice })),
  );

/** What the author does with one capsule. */
export function useCapsule(id: string) {
  const path = { capsule_id: id };
  return {
    remove: useChange(() => dataOf(deleteCapsule({ path }))),
    renew: useChange(() => dataOf(renewCapsuleLink({ path }))),
    hear: () => dataOf(hearCapsule({ path, parseAs: 'blob' })),
  };
}

/** What the holder of the link reads. */
export function useHeldCapsule(secret: string) {
  const headers = { 'X-Link-Secret': secret };
  return {
    capsule: useQuery({
      queryKey: ['capsules', 'held', secret],
      queryFn: ({ signal }) => dataOf(readCapsule({ headers, signal })),
    }),
    hear: () => dataOf(hearHeldCapsule({ headers, parseAs: 'blob' })),
  };
}
