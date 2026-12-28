import { accounts } from './en/accounts';
import { common } from './en/common';
import { recipes } from './en/recipes';

/** Every text of the interface. A new language provides the same keys. */
const en = { ...common, ...accounts, ...recipes } as const;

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

const dates = new Intl.DateTimeFormat('en', { dateStyle: 'medium' });

export function formatDate(value: string): string {
  return dates.format(new Date(value));
}
