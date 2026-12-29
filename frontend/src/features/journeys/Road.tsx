import { PaintedMap } from '@/features/atlas/PaintedMap';
import type { JourneyState } from '@/lib/api';

import { drawRoad, findCenter } from './centers';
import styles from './Road.module.css';

/** The world, the road, and a pot under a balloon that flies to the next dinner. */
export function Road({ journey }: { journey: JourneyState }) {
  const shares = Object.fromEntries(journey.stops.map((stop) => [stop.code, stop.dinner ? 1 : 0]));
  const codes = journey.stops.map(({ code }) => code);
  const here = journey.next?.code ?? codes[0];
  return (
    <PaintedMap shares={shares} chosen={journey.next?.code}>
      {(world) => {
        const [x, y] = (here && findCenter(world, here)) || [0, 0];
        return (
          <>
            <path className={styles.road} d={drawRoad(world, codes)} />
            <g
              className={styles.traveler}
              style={{ transform: `translate(${String(x)}px, ${String(y)}px)` }}
            >
              <g className={styles.balloon}>
                <path d="M0-60C-90-130-80-250 0-250S90-130 0-60z" />
                <path className={styles.stripe} d="M0-60C-38-130-34-250 0-250S38-130 0-60z" />
                <path d="M-34-46h68l-6 40h-56z" className={styles.pot} />
              </g>
            </g>
          </>
        );
      }}
    </PaintedMap>
  );
}
