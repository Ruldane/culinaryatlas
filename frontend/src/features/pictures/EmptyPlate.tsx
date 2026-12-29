import type { ReactNode } from 'react';

import styles from './EmptyPlate.module.css';
import type { Food } from './foods';
import { Orbit } from './Orbit';

interface EmptyPlateProps {
  foods: readonly Food[];
  /** What is missing, and where to go. */
  children: ReactNode;
}

/** A page with nothing on it yet: a clean plate, and foods that wait around it. */
export function EmptyPlate({ foods, children }: EmptyPlateProps) {
  return (
    <div className={styles.empty}>
      <Orbit foods={foods} className={styles.table}>
        <div className={styles.plate} aria-hidden="true" />
      </Orbit>
      <div className={styles.words}>{children}</div>
    </div>
  );
}
