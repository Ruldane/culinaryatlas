import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query';

import { useCurrentUser } from '@/features/accounts/useSession';
import {
  changePreferences,
  dataOf,
  type FoodGroup,
  getPreferences,
  type Preferences,
  type PreferencesChange,
} from '@/lib/api';

const PREFERENCES = ['preferences'];

/** What the signed-in person leaves out. Nothing is asked for a visitor. */
export function usePreferences() {
  const user = useCurrentUser();
  return useQuery({
    queryKey: PREFERENCES,
    queryFn: ({ signal }) => dataOf(getPreferences({ signal })),
    enabled: Boolean(user),
  });
}

export function useChangePreferences() {
  const queries = useQueryClient();
  return useMutation({
    mutationFn: (body: PreferencesChange) => dataOf(changePreferences({ body })),
    onSuccess: (saved: Preferences) => {
      queries.setQueryData(PREFERENCES, saved);
      return queries.invalidateQueries({ queryKey: ['matches'] });
    },
  });
}

/** The allergens that the European Union asks to declare, in the order of its list. */
export const ALLERGENS = [
  'gluten',
  'crustaceans',
  'eggs',
  'fish',
  'peanuts',
  'soy',
  'milk',
  'nuts',
  'celery',
  'mustard',
  'sesame',
  'sulphites',
  'lupin',
  'molluscs',
] as const satisfies readonly FoodGroup[];

export const OTHER_GROUPS = [
  'meat',
  'pork',
  'alcohol',
  'honey',
] as const satisfies readonly FoodGroup[];

const VEGETARIAN = ['meat', 'pork', 'fish', 'crustaceans', 'molluscs'] as const;

/** Ways of eating that tick several groups at once. */
export const DIETS = {
  vegetarian: VEGETARIAN,
  vegan: [...VEGETARIAN, 'eggs', 'milk', 'honey'],
} as const satisfies Record<string, readonly FoodGroup[]>;

/** Read a list typed freely: one item per line, or separated by commas. */
export function readList(text: string): string[] {
  const items = text.split(/[\n,;]+/).map((item) => item.trim());
  return [...new Set(items.filter(Boolean))];
}
