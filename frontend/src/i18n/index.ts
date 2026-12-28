import { readStored, store } from '@/lib/stored';

import { texts as en } from './en';

export type MessageKey = keyof typeof en;
export type MessageValues = Record<string, string | number>;
export type Language = 'en' | 'fr';

/** Each language in its own words. */
export const LANGUAGES = [
  ['en', 'English'],
  ['fr', 'Français'],
] as const;

/** The language of the interface. It only changes with a new page: some texts are read once. */
export const language: Language = readStored('language') === 'fr' ? 'fr' : 'en';

let texts: Record<MessageKey, string> = en;

/** Get the texts of the chosen language. Call it before anything else is loaded. */
export async function loadTexts(): Promise<void> {
  document.documentElement.lang = language;
  if (language === 'fr') texts = (await import('./fr')).texts;
}

/** Remember a language, then load the page again. */
export function chooseLanguage(wanted: Language): void {
  store('language', wanted);
  window.location.reload();
}

/** In French, a line never starts with one of these signs. */
function keepTogether(text: string): string {
  return text.replace(/ ([:;?!»])/g, '\u00a0$1').replace(/« /g, '«\u00a0');
}

/** Return a text of the interface. `{name}` is replaced by the value of that name. */
export function t(key: MessageKey, values: MessageValues = {}): string {
  const text = language === 'fr' ? keepTogether(texts[key]) : texts[key];
  return text.replace(/\{(\w+)\}/g, (whole, name: string) =>
    name in values ? String(values[name]) : whole,
  );
}

/** Tell whether a key built at run time, such as an error code, has a text. */
export function hasMessage(key: string): key is MessageKey {
  return key in en;
}

/** Say how many recipes there are, with the right plural. */
export function countRecipes(count: number): string {
  if (count === 1) return t('count.recipes.one');
  return t('count.recipes.many', { count });
}

const lists = new Intl.ListFormat(language, { type: 'conjunction' });

/** Write names one after the other: "eggs, milk, and nuts". */
export function joinNames(names: readonly string[]): string {
  return lists.format(names);
}

const numbers = new Intl.NumberFormat(language, { maximumFractionDigits: 3, useGrouping: false });

/** Write a number as people do: 1.5 in English, 1,5 in French. */
export function formatNumber(value: number): string {
  return numbers.format(value);
}

const places = new Intl.DisplayNames(language, { type: 'region' });

/** Name a country. The server only knows the English names. */
export function nameCountry({ code, name }: { code: string; name: string }): string {
  return language === 'en' ? name : (places.of(code) ?? name);
}

/** The codes that the United Nations give to the continents. */
const CONTINENTS: Record<string, string> = {
  Africa: '002',
  Antarctica: 'AQ',
  Asia: '142',
  Europe: '150',
  'North America': '003',
  Oceania: '009',
  'South America': '005',
};

export function nameContinent(name: string): string {
  const code = CONTINENTS[name];
  return language === 'en' || !code ? name : (places.of(code) ?? name);
}

const dates = new Intl.DateTimeFormat(language, { dateStyle: 'medium' });

export function formatDate(value: string): string {
  return dates.format(new Date(value));
}

const moments = new Intl.DateTimeFormat(language, { dateStyle: 'medium', timeStyle: 'short' });

/** Write a date with its time, in the time zone of the reader. */
export function formatMoment(value: string): string {
  return moments.format(new Date(value));
}
