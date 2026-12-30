import { useSearchParams } from 'react-router';

import { MOST_SERVINGS } from '@/lib/servings';

/** Choices for a recipe that does not say how many it serves. */
export const FACTORS = [
  [0.5, 'half'],
  [1, 'one'],
  [2, 'double'],
  [3, 'triple'],
] as const;

export interface Scale {
  /** Null when the recipe does not say how many it serves. */
  servings: number | null;
  /** What every quantity is multiplied by. */
  factor: number;
}

/** Read the choice of the reader. It lives in the address, so it follows into the cooking mode. */
export function readScale(address: URLSearchParams, written: number | null): Scale {
  if (written === null) {
    const wanted = Number(address.get('scale'));
    const factor = FACTORS.find(([value]) => value === wanted)?.[0] ?? 1;
    return { servings: null, factor };
  }
  const wanted = Number(address.get('servings'));
  const valid = Number.isInteger(wanted) && wanted >= 1 && wanted <= MOST_SERVINGS;
  const servings = valid ? wanted : written;
  return { servings, factor: servings / written };
}

export function writeScale({ servings, factor }: Scale): URLSearchParams {
  const address = new URLSearchParams();
  if (factor === 1) return address;
  if (servings === null) address.set('scale', String(factor));
  else address.set('servings', String(servings));
  return address;
}

export function useScale(written: number | null) {
  const [address, setAddress] = useSearchParams();
  const scale = readScale(address, written);
  return {
    ...scale,
    search: writeScale(scale).toString(),
    setScale: (wanted: Scale) => {
      // Going back must leave the page, not replay each press of a button.
      setAddress(writeScale(wanted), { replace: true, preventScrollReset: true });
    },
  };
}
