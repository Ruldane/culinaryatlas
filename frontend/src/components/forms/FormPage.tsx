import type { ReactNode } from 'react';

import { PageTitle } from '@/components/ui/PageTitle';

import styles from './FormPage.module.css';

interface FormPageProps {
  title: string;
  text?: string;
  children: ReactNode;
  /** Other ways on, under the text. */
  aside?: ReactNode;
}

/** The words on one side, what there is to fill in on the other. */
export function FormPage({ title, text, children, aside }: FormPageProps) {
  return (
    <div className={styles.page}>
      <PageTitle>{title}</PageTitle>
      <div className={styles.words}>
        <h1>{title}</h1>
        {text && <p>{text}</p>}
        {aside}
      </div>
      <div className={styles.content}>{children}</div>
    </div>
  );
}
