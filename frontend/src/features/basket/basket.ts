/** Recipes to shop for. The basket stays in this browser: the server never keeps it. */
import { useSyncExternalStore } from 'react';

import { readStored, store } from '@/lib/stored';

export interface BasketItem {
  slug: string;
  title: string;
  /** Null when the recipe does not say how many it serves. */
  servings: number | null;
}

/** The server refuses more. */
export const MOST_RECIPES = 30;
const NAME = 'basket';
const watchers = new Set<() => void>();
let read = '';
let items: readonly BasketItem[] = [];

function isItem(value: unknown): value is BasketItem {
  if (typeof value !== 'object' || value === null) return false;
  const { slug, title, servings } = value as Record<string, unknown>;
  const fits = servings === null || (typeof servings === 'number' && servings >= 1);
  return typeof slug === 'string' && typeof title === 'string' && fits;
}

/** Read what this browser holds. The same text gives the same list, as React asks. */
export function readBasket(): readonly BasketItem[] {
  const text = readStored(NAME) ?? '[]';
  if (text === read) return items;
  read = text;
  try {
    const found: unknown = JSON.parse(text);
    items = Array.isArray(found) ? found.filter(isItem).slice(0, MOST_RECIPES) : [];
  } catch {
    items = [];
  }
  return items;
}

function write(next: readonly BasketItem[]) {
  store(NAME, JSON.stringify(next));
  for (const tell of watchers) tell();
}

/** Put a recipe in, or change its servings when it is already there. */
export function pushToBasket(item: BasketItem): boolean {
  const others = readBasket().filter(({ slug }) => slug !== item.slug);
  if (others.length >= MOST_RECIPES) return false;
  write([...others, item]);
  return true;
}

export function changeServings(slug: string, servings: number): void {
  write(readBasket().map((item) => (item.slug === slug ? { ...item, servings } : item)));
}

export function takeOut(slug: string): void {
  write(readBasket().filter((item) => item.slug !== slug));
}

export function emptyBasket(): void {
  write([]);
}

function watch(tell: () => void) {
  watchers.add(tell);
  // Another tab of the same browser holds the same basket.
  window.addEventListener('storage', tell);
  return () => {
    watchers.delete(tell);
    window.removeEventListener('storage', tell);
  };
}

export function useBasket(): readonly BasketItem[] {
  return useSyncExternalStore(watch, readBasket);
}
