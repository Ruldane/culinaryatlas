import type { ReactNode } from 'react';

import styles from './Tag.module.css';

/** `quiet` states a fact, `waiting` asks for a look, `done` is over. */
export type TagTone = 'quiet' | 'waiting' | 'done';

/** One or two words about where something stands. The words say it, the color only helps. */
export function Tag({ tone = 'quiet', children }: { tone?: TagTone; children: ReactNode }) {
  return <span className={`${styles.tag ?? ''} ${styles[tone] ?? ''}`}>{children}</span>;
}
