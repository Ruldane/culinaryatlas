import { useQuery } from '@tanstack/react-query';

import { dataOf, getCountry, listCountries, listIngredients } from '@/lib/api';

export function useCountries() {
  return useQuery({
    queryKey: ['countries'],
    queryFn: async ({ signal }) => (await dataOf(listCountries({ signal }))).items,
  });
}

export function useCountry(code: string) {
  return useQuery({
    queryKey: ['countries', code],
    queryFn: ({ signal }) => dataOf(getCountry({ path: { code }, signal })),
  });
}

/** Ingredients that lead to a recipe. */
export function useIngredients() {
  return useQuery({
    queryKey: ['ingredients'],
    queryFn: async ({ signal }) => (await dataOf(listIngredients({ signal }))).items,
  });
}
