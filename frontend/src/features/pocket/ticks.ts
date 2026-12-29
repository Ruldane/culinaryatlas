import type { Shopping } from '@/lib/api';
import { readStored, store } from '@/lib/stored';

/** A line ticked without network, to be told to the site later. */
export interface Tick {
  person: string;
  list: string;
  item: string;
  bought: boolean;
}

const NAME = 'waiting-ticks';
const listeners = new Set<() => void>();
let known: { text: string; ticks: readonly Tick[] } = { text: '', ticks: [] };

function isTick(value: unknown): value is Tick {
  if (typeof value !== 'object' || value === null) return false;
  const { person, list, item, bought } = value as Partial<Record<keyof Tick, unknown>>;
  return [person, list, item].every((id) => typeof id === 'string') && typeof bought === 'boolean';
}

function parse(text: string): Tick[] {
  try {
    const values: unknown = JSON.parse(text);
    return Array.isArray(values) ? values.filter(isTick) : [];
  } catch {
    return [];
  }
}

/** The same array as long as nothing changes, as React asks. */
export function readTicks(): readonly Tick[] {
  const text = readStored(NAME) ?? '[]';
  if (text !== known.text) known = { text, ticks: parse(text) };
  return known.ticks;
}

function write(ticks: readonly Tick[]) {
  store(NAME, JSON.stringify(ticks));
  for (const listener of listeners) listener();
}

export function onTicks(listener: () => void): () => void {
  listeners.add(listener);
  return () => listeners.delete(listener);
}

/** Only the last word on a line counts. */
export function addTick(tick: Tick): void {
  write([...readTicks().filter(({ item }) => item !== tick.item), tick]);
}

/** Take out a tick that was told, unless the person changed their mind since. */
export function dropTick(tick: Tick): void {
  write(readTicks().filter(({ item, bought }) => item !== tick.item || bought !== tick.bought));
}

export function dropTicks(): void {
  if (readTicks().length > 0) write([]);
}

/** The list as the person left it, with what still waits. */
export function withTicks(list: Shopping, ticks: readonly Tick[]): Shopping {
  const waiting = new Map(ticks.map(({ item, bought }) => [item, bought]));
  if (!list.items.some(({ id }) => waiting.has(id))) return list;
  const items = list.items.map((item) => ({
    ...item,
    bought: waiting.get(item.id) ?? item.bought,
  }));
  return { ...list, items };
}
