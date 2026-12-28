import { en } from './en';

export type MessageKey = keyof typeof en;

/** Return a text of the interface. English is the only language for now. */
export function t(key: MessageKey): string {
  return en[key];
}
