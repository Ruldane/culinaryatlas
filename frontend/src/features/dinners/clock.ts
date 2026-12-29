import { useEffect, useState } from 'react';

import type { Room, TimedStep } from '@/lib/api';

/**
 * Seconds before the meal, second after second. The clock of the server counts: that of a
 * phone can be wrong by minutes, and both kitchens must ring together.
 */
export function useSecondsLeft(room: Room, receivedAt: number): number {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    const tick = window.setInterval(() => {
      setNow(Date.now());
    }, 1000);
    return () => {
      window.clearInterval(tick);
    };
  }, []);
  const ahead = Date.parse(room.now) - receivedAt;
  return Math.round((Date.parse(room.serve_at) - (now + ahead)) / 1000);
}

/** Write a countdown: "1:05:09", "4:07", and "0:00" once it is over. */
export function writeCountdown(seconds: number): string {
  const left = Math.max(0, seconds);
  const hours = Math.floor(left / 3600);
  const minutes = Math.floor((left % 3600) / 60);
  const parts = hours > 0 ? [hours, String(minutes).padStart(2, '0')] : [minutes];
  return [...parts, String(left % 60).padStart(2, '0')].join(':');
}

export type Moment = 'early' | 'cooking' | 'served';

export function momentOf(left: number, room: Room): Moment {
  if (left > room.seconds) return 'early';
  return left > 0 ? 'cooking' : 'served';
}

/** The step to do now, when its hour has come. */
export function dueStep(left: number, steps: TimedStep[], done: number): number | null {
  const next = steps[done];
  return next && left <= next.starts_before ? done : null;
}
