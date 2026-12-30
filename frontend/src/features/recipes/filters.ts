import { t } from '@/i18n';
import type { ListRecipesData } from '@/lib/api';

import { formatMinutes } from '@/i18n/quantity';

type Query = NonNullable<ListRecipesData['query']>;
type Difficulty = NonNullable<Query['difficulty']>;
export type Course = NonNullable<Query['course']>;

export const DIFFICULTIES: Difficulty[] = ['easy', 'medium', 'hard'];
export const COURSES: Course[] = [
  'breakfast',
  'starter',
  'soup',
  'main',
  'side',
  'bread',
  'dessert',
  'sauce',
  'drink',
];
const LIMITS = ['max_time', 'min_time', 'max_prep', 'max_ingredients'] as const;
const MEAT_AND_FISH: NonNullable<Query['without_group']> = [
  'meat',
  'pork',
  'fish',
  'crustaceans',
  'molluscs',
];

/** What the reader looks for. It lives in the address, so a search can be shared. */
export interface Filters {
  query?: string;
  country?: string;
  term?: string;
  ingredient?: string[];
  max_time?: number;
  min_time?: number;
  max_prep?: number;
  max_ingredients?: number;
  difficulty?: Difficulty;
  course?: Course;
  meatless?: true;
  sort?: 'quickest';
}

/** Read an address. Anyone can edit it, so what makes no sense is left out. */
export function readFilters(address: URLSearchParams): Filters {
  const filters: Filters = {};
  const text = (name: string) => address.get(name)?.trim().slice(0, 100) ?? '';
  const ingredients = address.getAll('ingredient').map((name) => name.trim().slice(0, 100));
  const difficulty = DIFFICULTIES.find((level) => level === text('difficulty'));
  const course = COURSES.find((kind) => kind === text('course'));

  if (text('query')) filters.query = text('query');
  if (/^[A-Z]{2}$/.test(text('country'))) filters.country = text('country');
  if (text('term')) filters.term = text('term');
  const wanted = [...new Set(ingredients.filter(Boolean))].slice(0, 5);
  if (wanted.length > 0) filters.ingredient = wanted;
  for (const name of LIMITS) {
    const limit = Number(text(name));
    if (Number.isInteger(limit) && limit > 0 && limit <= 100_000) filters[name] = limit;
  }
  if (difficulty) filters.difficulty = difficulty;
  if (course) filters.course = course;
  if (text('meatless') === 'yes') filters.meatless = true;
  if (text('sort') === 'quickest') filters.sort = 'quickest';
  return filters;
}

export function writeFilters(filters: Filters): URLSearchParams {
  const address = new URLSearchParams();
  const set = (name: 'query' | 'country' | 'term' | 'difficulty' | 'course' | 'sort') => {
    if (filters[name]) address.set(name, filters[name]);
  };
  set('query');
  set('country');
  set('term');
  for (const name of filters.ingredient ?? []) address.append('ingredient', name);
  for (const name of LIMITS) if (filters[name]) address.set(name, String(filters[name]));
  set('difficulty');
  set('course');
  if (filters.meatless) address.set('meatless', 'yes');
  set('sort');
  return address;
}

/** Say it as the service asks for it. */
export function toQuery({ meatless, ...filters }: Filters): Query {
  return meatless ? { ...filters, without_group: MEAT_AND_FISH } : filters;
}

/** The same search without some of its filters. */
export function without(filters: Filters, ...names: (keyof Filters)[]): Filters {
  return Object.fromEntries(
    Object.entries(filters).filter(([name]) => !names.includes(name as keyof Filters)),
  );
}

interface ActiveFilter {
  label: string;
  /** The search without this filter. */
  without: Filters;
}

/** List the filters one by one, each with a way out. */
export function listActive(
  filters: Filters,
  countryName: (code: string) => string,
): ActiveFilter[] {
  const { ingredient = [], max_time, min_time, max_prep, max_ingredients } = filters;
  const { query, country, term, difficulty, course, meatless } = filters;
  const one = (name: keyof Filters, label: string | 0 | undefined): ActiveFilter[] =>
    label ? [{ label, without: without(filters, name) }] : [];
  return [
    ...one('query', query),
    ...one('country', country && countryName(country)),
    ...one('term', term?.replaceAll('-', ' ')),
    ...ingredient.map((name) => {
      const others = ingredient.filter((other) => other !== name);
      const rest = without(filters, 'ingredient');
      return { label: name, without: others.length > 0 ? { ...rest, ingredient: others } : rest };
    }),
    ...one('course', course && t(`recipe.course.${course}`)),
    ...one('max_time', limit('search.maxTime.option', max_time)),
    ...one('min_time', limit('search.minTime.option', min_time)),
    ...one('max_prep', limit('search.maxPrep.option', max_prep)),
    ...one(
      'max_ingredients',
      max_ingredients && t('search.maxIngredients.option', { count: max_ingredients }),
    ),
    ...one('difficulty', difficulty && t(`recipe.difficulty.${difficulty}`)),
    ...one('meatless', meatless && t('search.meatless')),
  ];
}

function limit(
  key: 'search.maxTime.option' | 'search.minTime.option' | 'search.maxPrep.option',
  minutes: number | undefined,
) {
  return minutes ? t(key, { time: formatMinutes(minutes) }) : undefined;
}
