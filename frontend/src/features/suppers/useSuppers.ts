import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { language } from '@/i18n';
import {
  bookTable,
  cancelBooking,
  closeRestaurant,
  dataOf,
  listRestaurants,
  type NewBooking,
  type NewSupper,
  openRestaurant,
  printBills,
  printMenu,
  readMenu,
  renewRestaurantLink,
} from '@/lib/api';
import { saveFile } from '@/lib/download';

const SUPPERS = ['suppers'];

export function useSuppers() {
  return useQuery({
    queryKey: SUPPERS,
    queryFn: async ({ signal }) => (await dataOf(listRestaurants({ signal }))).items,
  });
}

function useChange<Input, Output>(change: (input: Input) => Promise<Output>) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: change,
    onSuccess: () => queries.invalidateQueries({ queryKey: SUPPERS }),
  });
}

export const useOpenSupper = () => useChange((body: NewSupper) => dataOf(openRestaurant({ body })));

/** What the host does with one restaurant. */
export function useSupper(id: string) {
  const path = { supper_id: id };
  return {
    close: useChange(() => dataOf(closeRestaurant({ path }))),
    renew: useChange(() => dataOf(renewRestaurantLink({ path }))),
    cancel: useChange((booking: string) =>
      dataOf(cancelBooking({ path: { ...path, booking_id: booking } })),
    ),
    print: useMutation({
      mutationFn: async (what: 'menu' | 'bills') => {
        const { timeZone: timezone } = Intl.DateTimeFormat().resolvedOptions();
        const order = { path, body: { language, timezone }, parseAs: 'blob' } as const;
        const file = await dataOf(what === 'menu' ? printMenu(order) : printBills(order));
        saveFile(`${what}.pdf`, file, 'application/pdf');
      },
    }),
  };
}

/** What the holder of the link reads and does. */
export function useHeldMenu(secret: string) {
  const queries = useQueryClient();
  const headers = { 'X-Link-Secret': secret };
  const key = ['suppers', 'held', secret];
  return {
    menu: useQuery({
      queryKey: key,
      queryFn: ({ signal }) => dataOf(readMenu({ headers, signal })),
    }),
    book: useMutation({
      mutationFn: (body: NewBooking) => dataOf(bookTable({ headers, body })),
      onSuccess: (menu) => {
        queries.setQueryData(key, menu);
      },
    }),
  };
}
