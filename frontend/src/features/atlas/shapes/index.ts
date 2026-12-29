import { queryOptions, useQuery } from '@tanstack/react-query';

export interface World {
  height: number;
  /** Paths by country code, 4000 units wide. */
  countries: Record<string, string>;
  /** Places of the countries that are too small to have a path. */
  dots: Record<string, [number, number]>;
}

// Loaded apart from the pages: the text never waits for the drawings.
const outlinesQuery = queryOptions({
  queryKey: ['shapes', 'outlines'],
  queryFn: async (): Promise<Record<string, string>> => (await import('./outlines.json')).default,
  staleTime: Infinity,
});

const worldQuery = queryOptions({
  queryKey: ['shapes', 'world'],
  queryFn: async () => (await import('./world.json')).default as unknown as World,
  staleTime: Infinity,
});

/** Outline of a country, centered on 0 and at most 1180 units across. */
export function useOutline(code: string | undefined): string | undefined {
  const { data } = useQuery(outlinesQuery);
  return code ? data?.[code] : undefined;
}

export function useWorld(): World | undefined {
  return useQuery(worldQuery).data;
}
