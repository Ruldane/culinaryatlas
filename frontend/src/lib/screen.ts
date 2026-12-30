/** Tell if the screen is as narrow as a phone. */
export function isNarrow(): boolean {
  return typeof matchMedia === 'function' && matchMedia('(max-width: 40rem)').matches;
}
