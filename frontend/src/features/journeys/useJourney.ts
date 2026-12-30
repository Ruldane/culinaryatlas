import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { language, nameCountry } from '@/i18n';
import {
  dataOf,
  endJourney,
  getJourney,
  type JourneyState,
  printJourney,
  startJourney,
} from '@/lib/api';
import { today } from '@/i18n/days';
import { saveFile } from '@/lib/download';

// Under the journal: a dish that is written there moves the journey.
const JOURNEY = ['journal', 'journey'];

export function useJourney() {
  return useQuery({
    queryKey: JOURNEY,
    queryFn: ({ signal }) => dataOf(getJourney({ signal })),
  });
}

function useChange(change: () => Promise<unknown>) {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: change,
    onSuccess: () => queries.invalidateQueries({ queryKey: JOURNEY }),
  });
}

export const useStartJourney = () =>
  useChange(() => dataOf(startJourney({ body: { started_on: today() } })));

export const useEndJourney = () => useChange(() => dataOf(endJourney()));

/** Print the notebook, and hand it to the browser. */
export async function downloadNotebook(journey: JourneyState): Promise<void> {
  const names = Object.fromEntries(journey.stops.map((stop) => [stop.code, nameCountry(stop)]));
  const file = await dataOf(printJourney({ body: { language, names }, parseAs: 'blob' }));
  saveFile(`journey-${today()}.pdf`, file, 'application/pdf');
}
