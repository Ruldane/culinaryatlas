import type { ReactNode } from 'react';

import styles from './Panel.module.css';

interface PanelProps {
  /** `sun` for what must be seen first, such as a warning or an answer. */
  tone?: 'plain' | 'sun';
  children: ReactNode;
  className?: string;
}

/** A sheet of paper on the page: a form to fill in, or something that holds together. */
export function Panel({ tone = 'plain', children, className }: PanelProps) {
  return (
    <div className={[styles.panel, styles[tone], className].filter(Boolean).join(' ')}>
      {children}
    </div>
  );
}
