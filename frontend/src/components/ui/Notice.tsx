import type { ReactNode } from 'react';

import styles from './Notice.module.css';
import { PageTitle } from './PageTitle';

interface NoticeProps {
  title: string;
  text: string;
  /** What the reader can do next. */
  children?: ReactNode;
}

/** A page that only has one thing to say. */
export function Notice({ title, text, children }: NoticeProps) {
  return (
    <div className={styles.notice}>
      <PageTitle>{title}</PageTitle>
      <h1>{title}</h1>
      <p>{text}</p>
      {children}
    </div>
  );
}
