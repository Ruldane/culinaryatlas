/** One timer: running until a moment, or paused with some time left. */
export type Timer = { endsAt: number } | { leftMs: number };

/** Timers in use, by step. */
export type Timers = Partial<Record<number, Timer>>;

export interface TimerAction {
  type: 'start' | 'pause' | 'reset';
  step: number;
  /** Full length of the timer. */
  seconds: number;
  now: number;
}

function leftMs(timer: Timer, now: number): number {
  return 'endsAt' in timer ? Math.max(0, timer.endsAt - now) : timer.leftMs;
}

/**
 * A running timer only knows when it ends. Browsers slow down hidden pages, so counting
 * seconds one by one would burn the dish.
 */
export function changeTimers(timers: Timers, { type, step, seconds, now }: TimerAction): Timers {
  const timer = timers[step];
  switch (type) {
    case 'start':
      return { ...timers, [step]: { endsAt: now + (timer ? leftMs(timer, now) : seconds * 1000) } };
    case 'pause':
      return timer ? { ...timers, [step]: { leftMs: leftMs(timer, now) } } : timers;
    case 'reset':
      return Object.fromEntries(Object.entries(timers).filter(([key]) => key !== String(step)));
  }
}

/** Seconds left, rounded up: zero means that the time is really up. */
export function timeLeft(timer: Timer | undefined, now: number): number {
  return timer ? Math.ceil(leftMs(timer, now) / 1000) : 0;
}

export function isRunning(timer: Timer | undefined): boolean {
  return timer !== undefined && 'endsAt' in timer;
}

/** Write a countdown: 1:05, or 1:02:05 above an hour. */
export function formatCountdown(total: number): string {
  const two = (value: number) => String(value).padStart(2, '0');
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const seconds = two(total % 60);
  return hours > 0
    ? `${String(hours)}:${two(minutes)}:${seconds}`
    : `${String(minutes)}:${seconds}`;
}
