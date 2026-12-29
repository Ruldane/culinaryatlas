import { keepPreviousData, useQuery } from '@tanstack/react-query';

import { cookForWeather, dataOf } from '@/lib/api';

export const SKIES = ['sun', 'clouds', 'rain', 'snow'] as const;
export type Sky = (typeof SKIES)[number];

export interface Weather {
  temperature: number;
  sky: Sky;
  month: number;
}

/** Dishes of the countries that know this weather. The last ones stay while the next come. */
export function useWeather(weather: Weather) {
  return useQuery({
    queryKey: ['weather', weather],
    queryFn: ({ signal }) => dataOf(cookForWeather({ query: weather, signal })),
    placeholderData: keepPreviousData,
  });
}
