import { accounts } from './en/accounts';
import { assistant } from './en/assistant';
import { atlas } from './en/atlas';
import { common } from './en/common';
import { community } from './en/community';
import { cooking } from './en/cooking';
import { household } from './en/household';
import { imports } from './en/imports';
import { library } from './en/library';
import { planning } from './en/planning';
import { recipes } from './en/recipes';
import { studio } from './en/studio';

/** Every text of the interface. A new language provides the same keys. */
const en = {
  ...common,
  ...accounts,
  ...recipes,
  ...atlas,
  ...assistant,
  ...community,
  ...cooking,
  ...studio,
  ...library,
  ...imports,
  ...household,
  ...planning,
} as const;

/** The language of the interface. */
export const language = 'en';

export type MessageKey = keyof typeof en;

export type MessageValues = Record<string, string | number>;

/** Return a text of the interface. `{name}` is replaced by the value of that name. */
export function t(key: MessageKey, values: MessageValues = {}): string {
  return en[key].replace(/\{(\w+)\}/g, (whole, name: string) =>
    name in values ? String(values[name]) : whole,
  );
}

/** Tell whether a key built at run time, such as an error code, has a text. */
export function hasMessage(key: string): key is MessageKey {
  return key in en;
}

/** Say how many recipes there are, with the right plural. */
export function countRecipes(count: number): string {
  return count === 1 ? t('count.recipes.one') : t('count.recipes.many', { count });
}

const lists = new Intl.ListFormat(language, { type: 'conjunction' });

/** Write names one after the other: "eggs, milk, and nuts". */
export function joinNames(names: readonly string[]): string {
  return lists.format(names);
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
