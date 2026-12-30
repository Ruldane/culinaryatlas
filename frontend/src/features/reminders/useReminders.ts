import { useQuery } from '@tanstack/react-query';

import { dataOf, listReminders } from '@/lib/api';
import { today } from '@/i18n/days';

/** They come from the plan and the freezer, so they follow every change of the planning. */
export function useReminders(wanted = true) {
  const day = today();
  return useQuery({
    queryKey: ['planning', 'reminders', day],
    queryFn: async ({ signal }) =>
      (await dataOf(listReminders({ query: { today: day }, signal }))).items,
    enabled: wanted,
  });
}
