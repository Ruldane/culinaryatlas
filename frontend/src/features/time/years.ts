import type { CountryPast, FoodArrival } from '@/lib/api';
import { t } from '@/i18n';

/** The share of the recipes of a country where nothing is known to be missing. */
export function shareIn({ recipe_count: count, waits_until: waits }: CountryPast, year: number) {
  if (count === 0) return 0;
  return (count - waits.filter((one) => one > year).length) / count;
}

/** A date with its honesty: "1548", "about 1550", "between 1600 and 1699". */
export function writeYear({ year, precision }: Pick<FoodArrival, 'year' | 'precision'>): string {
  if (precision === 'year') return String(year);
  if (precision === 'decade') return t('time.decade', { year: String(year) });
  const century = Math.floor(year / 100) * 100;
  return t('time.century', { century: String(century), end: String(century + 99) });
}
