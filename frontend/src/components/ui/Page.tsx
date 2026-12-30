import type { ReactNode } from 'react';

import styles from './Page.module.css';
import { PageTitle } from './PageTitle';

interface PageProps {
  /** For the tab of the browser. The title on the page belongs to its PageHeader. */
  title: string;
  children: ReactNode;
  className?: string;
}

/** The frame of a page: its sides, its width and the space between its parts. */
export function Page({ title, children, className }: PageProps) {
  return (
    <div className={[styles.page, className].filter(Boolean).join(' ')}>
      <PageTitle>{title}</PageTitle>
      {children}
    </div>
  );
}
