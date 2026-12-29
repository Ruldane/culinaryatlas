import { useEffect, useState } from 'react';

import { useCalm } from '@/lib/calm';

const EVERY_MS = 2200;

/** Light one country after the other, here and there, until the reader takes the lead. */
export function useBeacon(codes: readonly string[], resting: boolean): string | undefined {
  const calm = useCalm();
  const [turn, setTurn] = useState(0);
  const still = calm || resting || codes.length < 2;
  useEffect(() => {
    if (still) return;
    const timer = setInterval(() => {
      setTurn((current) => current + 1);
    }, EVERY_MS);
    return () => {
      clearInterval(timer);
    };
  }, [still]);
  // Steps of a third of the world, so that the light jumps from one continent to another.
  const step = Math.max(1, Math.floor(codes.length / 3) | 1);
  return still || turn === 0 ? undefined : codes[(turn * step) % codes.length];
}
