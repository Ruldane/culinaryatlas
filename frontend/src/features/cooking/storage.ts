import type { Timers } from './timers';

const key = (recipe: string) => `timers:${recipe}`;

/**
 * Timers of the last visit in this tab. Phones close hidden pages to save memory, and a cook
 * who comes back must still find the timer of the oven.
 */
export function loadTimers(recipe: string): Timers {
  try {
    const saved: unknown = JSON.parse(sessionStorage.getItem(key(recipe)) ?? '{}');
    if (typeof saved !== 'object' || saved === null) return {};
    return Object.fromEntries(
      Object.entries(saved).filter(([step, timer]) => Number(step) > 0 && isTimer(timer)),
    );
  } catch {
    // Storage can be blocked, or changed by hand. Cooking works without it.
    return {};
  }
}

export function saveTimers(recipe: string, timers: Timers) {
  try {
    sessionStorage.setItem(key(recipe), JSON.stringify(timers));
  } catch {
    // Storage is blocked or full: the timers still run in this page.
  }
}

function isTimer(value: unknown): boolean {
  if (typeof value !== 'object' || value === null) return false;
  const time = 'endsAt' in value ? value.endsAt : 'leftMs' in value && value.leftMs;
  return typeof time === 'number' && Number.isFinite(time);
}
