import type { RecipeDetail } from '@/lib/api';

/** Quantities, a range, a line without quantity, and two timers. */
export const tagine: RecipeDetail = {
  slug: 'chicken-tagine',
  title: 'Chicken tagine',
  description: 'Slow cooked with preserved lemon.',
  total_minutes: 80,
  prep_minutes: 20,
  cook_minutes: 60,
  difficulty: 'easy',
  servings: 4,
  origin: 'user',
  source: null,
  countries: [{ code: 'MA', name: 'Morocco' }],
  terms: [{ kind: 'specialty', slug: 'tagine', name: 'Tagine' }],
  ingredients: [
    ingredient('1.2', 'kg', 'chicken thighs'),
    { ...ingredient('0.5', null, 'preserved lemon'), note: 'rinsed' },
    { ...ingredient('2', 'clove', 'garlic'), quantity_max: '3' },
    { ...ingredient(null, null, 'salt'), text: 'Salt, to taste' },
  ],
  steps: [
    { instruction: 'Brown the chicken.', duration_seconds: 90 },
    { instruction: 'Cover and simmer.', duration_seconds: 3600 },
    { instruction: 'Taste and serve.', duration_seconds: null },
  ],
};

function ingredient(quantity: string | null, unit: string | null, name: string) {
  return { section: null, quantity, quantity_max: null, unit, name, note: null, text: name };
}
