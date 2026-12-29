import { isCalm } from '@/lib/calm';

const TARGET = '[data-basket]';

/** Send copies of the drawings through the air, into the basket of the header. */
export function flyToBasket(drawings: Iterable<Element>): void {
  const target = document.querySelector(TARGET);
  if (!target || isCalm() || typeof target.animate !== 'function') return;
  const end = target.getBoundingClientRect();
  [...drawings].forEach((drawing, position) => {
    const start = drawing.getBoundingClientRect();
    const copy = drawing.cloneNode(true) as SVGElement;
    Object.assign(copy.style, {
      position: 'fixed',
      left: `${String(start.left)}px`,
      top: `${String(start.top)}px`,
      width: `${String(start.width)}px`,
      height: `${String(start.height)}px`,
      zIndex: '10',
      pointerEvents: 'none',
    });
    document.body.append(copy);
    const x = end.left + end.width / 2 - start.left - start.width / 2;
    const y = end.top + end.height / 2 - start.top - start.height / 2;
    const flight = copy.animate(
      [
        { transform: 'none', opacity: 1 },
        {
          transform: `translate(${String(x * 0.45)}px, ${String(Math.min(y, 0) * 0.6 - 90)}px) rotate(160deg) scale(1.5)`,
          opacity: 1,
          offset: 0.5,
        },
        {
          transform: `translate(${String(x)}px, ${String(y)}px) rotate(360deg) scale(0.3)`,
          opacity: 0.4,
        },
      ],
      { duration: 850, delay: position * 70, easing: 'cubic-bezier(.4,0,.5,1)', fill: 'both' },
    );
    const land = () => {
      copy.remove();
    };
    flight.finished.then(land, land);
  });
}
