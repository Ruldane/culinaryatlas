import { isCalm } from '@/lib/calm';

/** A plate that leaves a list lands on the page of its recipe. */
interface Departure {
  slug: string;
  box: DOMRect;
  time: number;
}

const TOO_LATE_MS = 4000;
let departure: Departure | undefined;

/** Remember where the plate was, just before its page opens. */
export function leavePlate(slug: string, plate: Element | null | undefined): void {
  if (plate) departure = { slug, box: plate.getBoundingClientRect(), time: Date.now() };
}

/** Bring the plate from where it was to its new place. Without a departure, it rolls in. */
export function landPlate(slug: string, plate: Element | null): void {
  if (!plate || isCalm() || typeof plate.animate !== 'function') return;
  const from = departure;
  departure = undefined;
  const easing = 'cubic-bezier(.3,1.25,.5,1)';
  if (from?.slug !== slug || Date.now() - from.time > TOO_LATE_MS) {
    plate.animate([{ transform: 'translateX(45vw) rotate(200deg)' }, { transform: 'none' }], {
      duration: 1000,
      easing,
    });
    return;
  }
  const to = plate.getBoundingClientRect();
  if (to.width === 0) return;
  const x = from.box.left + from.box.width / 2 - to.left - to.width / 2;
  const y = from.box.top + from.box.height / 2 - to.top - to.height / 2;
  const scale = from.box.width / to.width;
  const start = `translate(${String(x)}px, ${String(y)}px) scale(${String(scale)}) rotate(0deg)`;
  plate.animate([{ transform: start }, { transform: 'translate(0, 0) scale(1) rotate(360deg)' }], {
    duration: 900,
    easing,
  });
}
