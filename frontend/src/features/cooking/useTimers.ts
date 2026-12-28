import { useEffect, useReducer, useRef, useState } from 'react';

import { createBell } from './bell';
import { loadTimers, saveTimers } from './storage';
import { changeTimers, isRunning, timeLeft, type TimerAction, type Timers } from './timers';

export interface TimerControls {
  timers: Timers;
  now: number;
  change: (type: TimerAction['type'], step: number, seconds: number) => void;
}

/** Keep the timers of a recipe, and ring when one ends. They go on when the step changes. */
export function useTimers(recipe: string): TimerControls {
  const [timers, dispatch] = useReducer(changeTimers, recipe, loadTimers);
  const [now, setNow] = useState(() => Date.now());
  const [bell] = useState(createBell);
  const rung = useRef(new Set<number>());

  const entries = Object.entries(timers).map(([step, timer]) => ({ step: Number(step), timer }));
  const counting = entries.some(({ timer }) => isRunning(timer) && timeLeft(timer, now) > 0);
  const over = entries.filter(({ timer }) => timeLeft(timer, now) === 0).map(({ step }) => step);
  const overKey = over.join();

  useEffect(() => {
    if (!counting) return;
    const tick = () => {
      setNow(Date.now());
    };
    const interval = setInterval(tick, 250);
    // A hidden page is slowed down: catch up as soon as it is seen again.
    document.addEventListener('visibilitychange', tick);
    return () => {
      clearInterval(interval);
      document.removeEventListener('visibilitychange', tick);
    };
  }, [counting]);

  useEffect(() => {
    const steps = new Set(overKey ? overKey.split(',').map(Number) : []);
    if ([...steps].some((step) => !rung.current.has(step))) bell.ring();
    rung.current = steps;
  }, [overKey, bell]);

  useEffect(() => {
    saveTimers(recipe, timers);
  }, [recipe, timers]);

  useEffect(() => bell.close, [bell]);

  return {
    timers,
    now,
    change: (type, step, seconds) => {
      const moment = Date.now();
      // Browsers only allow sound after a gesture, and this is one.
      if (type === 'start') bell.prepare();
      setNow(moment);
      dispatch({ type, step, seconds, now: moment });
    },
  };
}
