import { t } from '@/i18n';
import type { ListRecipesData } from '@/lib/api';

import { formatMinutes } from './quantity';

type Query = NonNullable<ListRecipesData['query']>;
type Difficulty = NonNullable<Query['difficulty']>;

export const DIFFICULTIES: Difficulty[] = ['easy', 'medium', 'hard'];

/** What the reader looks for. It lives in the address, so a search can be shared. */
export interface Filters {
  query?: string;
  country?: string;
  term?: string;
  ingredient?: string[];
  max_time?: number;
  difficulty?: Difficulty;
}

/** Read an address. Anyone can edit it, so what makes no sense is left out. */
export function readFilters(address: URLSearchParams): Filters {
  const filters: Filters = {};
  const text = (name: string) => address.get(name)?.trim().slice(0, 100) ?? '';
  const ingredients = address.getAll('ingredient').map((name) => name.trim().slice(0, 100));
  const maxTime = Number(text('max_time'));
  const difficulty = DIFFICULTIES.find((level) => level === text('difficulty'));

  if (text('query')) filters.query = text('query');
  if (/^[A-Z]{2}$/.test(text('country'))) filters.country = text('country');
  if (text('term')) filters.term = text('term');
  const wanted = [...new Set(ingredients.filter(Boolean))].slice(0, 5);
  if (wanted.length > 0) filters.ingredient = wanted;
  if (Number.isInteger(maxTime) && maxTime > 0 && maxTime <= 100_000) filters.max_time = maxTime;
  if (difficulty) filters.difficulty = difficulty;
  return filters;
}

export function writeFilters({ ingredient = [], ...single }: Filters): URLSearchParams {
  const address = new URLSearchParams();
  for (const name of ['query', 'country', 'term'] as const) {
    if (single[name]) address.set(name, single[name]);
  }
  for (const name of ingredient) address.append('ingredient', name);
  if (single.max_time) address.set('max_time', String(single.max_time));
  if (single.difficulty) address.set('difficulty', single.difficulty);
  return address;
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
  const { query, country, term, ingredient = [], max_time, difficulty } = filters;
  const without = (name: keyof Filters): Filters => {
    const others = { ...filters };
    // eslint-disable-next-line @typescript-eslint/no-dynamic-delete -- a copy, and a known name
    delete others[name];
    return others;
  };
  const active: ActiveFilter[] = [];
  if (query) active.push({ label: query, without: without('query') });
  if (country) active.push({ label: countryName(country), without: without('country') });
  if (term) active.push({ label: term.replaceAll('-', ' '), without: without('term') });
  for (const name of ingredient) {
    const others = ingredient.filter((other) => other !== name);
    active.push({
      label: name,
      without: { ...without('ingredient'), ...(others.length > 0 && { ingredient: others }) },
    });
  }
  if (max_time) {
    const label = t('search.maxTime.option', { time: formatMinutes(max_time) });
    active.push({ label, without: without('max_time') });
  }
  if (difficulty) {
    active.push({ label: t(`recipe.difficulty.${difficulty}`), without: without('difficulty') });
  }
  return active;
}
