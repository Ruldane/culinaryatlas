import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import {
  dataOf,
  deleteDinner,
  getDinner,
  getGuestDinner,
  type GuestProgress,
  listDinners,
  moveDinner,
  type NewDinner,
  noteDinnerProgress,
  noteGuestProgress,
  planDinner,
  type Progress,
  renewDinnerLink,
  type Room,
} from '@/lib/api';

const DINNERS = ['dinners'];
/** Often enough to feel together, seldom enough for a phone on a kitchen shelf. */
const LOOK_AGAIN = 5_000;

export function useDinners() {
  return useQuery({
    queryKey: DINNERS,
    queryFn: async ({ signal }) => (await dataOf(listDinners({ signal }))).items,
  });
}

export function usePlanDinner() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (body: NewDinner) => dataOf(planDinner({ body })),
    onSuccess: () => queries.invalidateQueries({ queryKey: DINNERS }),
  });
}

/** The room of the person who planned the dinner. */
export function useHostRoom(id: string) {
  const queries = useQueryClient();
  const queryKey = [...DINNERS, id];
  const path = { dinner_id: id };
  const keep = (room: Room) => {
    queries.setQueryData(queryKey, room);
  };
  return {
    room: useQuery({
      queryKey,
      queryFn: ({ signal }) => dataOf(getDinner({ path, signal })),
      refetchInterval: LOOK_AGAIN,
    }),
    note: useMutation({
      mutationFn: (body: Progress) => dataOf(noteDinnerProgress({ path, body })),
      onSuccess: keep,
    }),
    move: useMutation({
      mutationFn: (minutes: number) => dataOf(moveDinner({ path, body: { minutes } })),
      onSuccess: keep,
    }),
    renew: useMutation({ mutationFn: () => dataOf(renewDinnerLink({ path })) }),
    remove: useMutation({
      mutationFn: () => dataOf(deleteDinner({ path })),
      onSuccess: () => queries.invalidateQueries({ queryKey: DINNERS, exact: true }),
    }),
  };
}

/** The room of the guest, who only has the link. */
export function useGuestRoom(secret: string) {
  const queries = useQueryClient();
  const queryKey = ['guest-dinner', secret];
  const headers = { 'X-Link-Secret': secret };
  return {
    room: useQuery({
      queryKey,
      queryFn: ({ signal }) => dataOf(getGuestDinner({ headers, signal })),
      refetchInterval: LOOK_AGAIN,
    }),
    note: useMutation({
      mutationFn: (body: GuestProgress) => dataOf(noteGuestProgress({ headers, body })),
      onSuccess: (room) => {
        queries.setQueryData(queryKey, room);
      },
    }),
  };
}
