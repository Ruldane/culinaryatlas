import type { ReactNode } from 'react';

import styles from './PageHeader.module.css';

interface PageHeaderProps {
  title: ReactNode;
  /** One line that says what the page is for. */
  text?: ReactNode;
  /** A drawing before the title. */
  picture?: ReactNode;
  /** What can be done with the whole page, at the end of the line. */
  actions?: ReactNode;
  /** Under the header, over its whole width. */
  children?: ReactNode;
}

/** The top of a page. It has the only first level title. */
export function PageHeader({ title, text, picture, actions, children }: PageHeaderProps) {
  return (
    <header className={styles.header}>
      <div className={styles.line} data-picture={picture ? '' : undefined}>
        {picture && <div className={styles.picture}>{picture}</div>}
        <h1>{title}</h1>
        {text && <p>{text}</p>}
        {actions && <div className={styles.actions}>{actions}</div>}
      </div>
      {children}
    </header>
  );
}
