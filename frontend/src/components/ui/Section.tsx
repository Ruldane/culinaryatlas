import { type ReactNode, useId } from 'react';

import styles from './Section.module.css';

interface SectionProps {
  title: string;
  text?: ReactNode;
  /** At the end of the line of the title. */
  actions?: ReactNode;
  children: ReactNode;
  className?: string;
}

/** A part of a page, under its own title. */
export function Section({ title, text, actions, children, className }: SectionProps) {
  const id = useId();
  return (
    <section aria-labelledby={id} className={[styles.section, className].filter(Boolean).join(' ')}>
      <div className={styles.line}>
        <h2 id={id}>{title}</h2>
        {actions}
      </div>
      {text && <p className={styles.text}>{text}</p>}
      {children}
    </section>
  );
}
