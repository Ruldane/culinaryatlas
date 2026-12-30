import type { ReactNode } from 'react';

import styles from './List.module.css';

/** Things of the same kind, one under the other. */
export function List({ children }: { children: ReactNode }) {
  return <ul className={styles.list}>{children}</ul>;
}

interface ListRowProps {
  /** What the line is about, alone on the first line. */
  title: ReactNode;
  children?: ReactNode;
}

export function ListRow({ title, children }: ListRowProps) {
  return (
    <li className={styles.row}>
      <span className={styles.title}>{title}</span>
      {children}
    </li>
  );
}
