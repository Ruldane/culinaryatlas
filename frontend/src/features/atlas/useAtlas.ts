import { useQuery } from '@tanstack/react-query';

import { nameContinent, nameCountry } from '@/i18n';
import { dataOf, getCountry, listCountries, listIngredients } from '@/lib/api';

/** Use the names of the chosen language. */
function namePlace<P extends { code: string; name: string; continent: string }>(place: P): P {
  return { ...place, name: nameCountry(place), continent: nameContinent(place.continent) };
}

export function useCountries() {
  return useQuery({
    queryKey: ['countries'],
    queryFn: async ({ signal }) => {
      const { items } = await dataOf(listCountries({ signal }));
      return items.map(namePlace).sort((a, b) => a.name.localeCompare(b.name));
    },
  });
}

export function useCountry(code: string) {
  return useQuery({
    queryKey: ['countries', code],
    queryFn: async ({ signal }) => namePlace(await dataOf(getCountry({ path: { code }, signal }))),
  });
}

/** Ingredients that lead to a recipe. */
export function useIngredients() {
  return useQuery({
    queryKey: ['ingredients'],
    queryFn: async ({ signal }) => (await dataOf(listIngredients({ signal }))).items,
  });
}
