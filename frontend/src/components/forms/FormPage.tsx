import type { ReactNode } from 'react';

import { Page } from '@/components/ui/Page';
import { PageHeader } from '@/components/ui/PageHeader';
import { Panel } from '@/components/ui/Panel';

import styles from './FormPage.module.css';

interface FormPageProps {
  title: string;
  text?: string;
  /** What can be done with the whole page, beside its title. */
  actions?: ReactNode;
  children: ReactNode;
  /** Other ways on, beside the sheet. */
  aside?: ReactNode;
}

/** A page around one sheet of paper: something to fill in, to read or to decide. */
export function FormPage({ title, text, actions, children, aside }: FormPageProps) {
  return (
    <Page title={title}>
      <PageHeader title={title} text={text} actions={actions} />
      <div className={styles.sides}>
        <Panel>{children}</Panel>
        {aside && <aside className={styles.aside}>{aside}</aside>}
      </div>
    </Page>
  );
}
