/** Movement is a choice: of the device, or of this button. */
import { useSyncExternalStore } from 'react';

import { readStored, store } from './stored';

const watchers = new Set<() => void>();

function devicePrefersCalm(): boolean {
  return typeof matchMedia === 'function' && matchMedia('(prefers-reduced-motion: reduce)').matches;
}

/** Tell whether nothing may move by itself. */
export function isCalm(): boolean {
  return document.documentElement.hasAttribute('data-calm') || devicePrefersCalm();
}

export function startCalm(): void {
  document.documentElement.toggleAttribute('data-calm', readStored('calm') === 'yes');
}

export function setCalm(calm: boolean): void {
  store('calm', calm ? 'yes' : 'no');
  document.documentElement.toggleAttribute('data-calm', calm);
  for (const tell of watchers) tell();
}

function watch(tell: () => void) {
  watchers.add(tell);
  return () => watchers.delete(tell);
}

export function useCalm(): boolean {
  return useSyncExternalStore(watch, isCalm);
}
