/** Drawings of the five places, in a box of 24 by 24: a path and its paint. */
const DRAWINGS = {
  recipes: [
    [
      'M12 6.5C10 4.7 6.8 4 2.5 4v14.5c4.3 0 7.5.7 9.5 2.5 2-1.8 5.2-2.5 9.5-2.5V4C17.2 4 14 4.7 12 6.5z',
      'cream',
    ],
    ['M12 6.5V21M5.5 8.5c1.5.1 2.7.4 3.8.9M18.5 8.5c-1.5.1-2.7.4-3.8.9'],
  ],
  atlas: [
    ['M12 2.5a9.5 9.5 0 1 0 0 19 9.5 9.5 0 0 0 0-19z', 'sea'],
    ['M2.5 12h19M12 2.5c4 4.5 4 14.5 0 19M12 2.5c-4 4.5-4 14.5 0 19'],
  ],
  kitchen: [
    ['M5 10.5C5 7 8 5.5 12 5.5s7 1.5 7 5z', 'rose'],
    ['M4 10.5h16V17c0 2.5-1.5 4-4 4H8c-2.5 0-4-1.5-4-4z', 'tomato'],
    ['M1.5 13H4M20 13h2.5M12 5.5V3'],
  ],
  wonders: [
    ['M12 2l2.9 6.3 6.9.8-5.1 4.7 1.4 6.8L12 17.2l-6.1 3.4 1.4-6.8L2.2 9.1l6.9-.8z', 'lemon'],
  ],
  assistant: [
    [
      'M5 3.5h14c1.5 0 2.5 1 2.5 2.5v8.5c0 1.5-1 2.5-2.5 2.5h-7l-5 4v-4H5c-1.5 0-2.5-1-2.5-2.5V6c0-1.5 1-2.5 2.5-2.5z',
      'sprout',
    ],
    ['M8 10.3v.1M12 10.3v.1M16 10.3v.1'],
  ],
  news: [
    ['M12 3c-4 0-6 2.8-6 6.5 0 5-2.5 6-2.5 8h17c0-2-2.5-3-2.5-8C18 5.8 16 3 12 3z', 'lemon'],
    ['M9.8 20.5c.8 1.2 3.6 1.2 4.4 0'],
  ],
} as const satisfies Record<string, readonly (readonly [path: string, paint?: string])[]>;

export type PlaceName = keyof typeof DRAWINGS;

/** A small drawing beside the name of a place. It adds nothing that the name does not say. */
export function PlaceDrawing({ place, className }: { place: PlaceName; className?: string }) {
  const parts: readonly (readonly [path: string, paint?: string])[] = DRAWINGS[place];
  return (
    <svg viewBox="0 0 24 24" className={className} aria-hidden="true" focusable="false">
      {parts.map(([path, paint]) => (
        <path key={path} d={path} fill={paint ? `var(--paint-${paint})` : 'none'} />
      ))}
    </svg>
  );
}
