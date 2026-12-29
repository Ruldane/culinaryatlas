import { type ReactNode, useEffect, useRef, useState } from 'react';

import { PageTitle } from '@/components/ui/PageTitle';

import styles from './WelcomePage.module.css';
import { WelcomeScene } from './WelcomeScene';

interface WelcomePageProps {
  title: string;
  text: string;
  children: ReactNode;
  /** Other ways on, under the form. */
  aside?: ReactNode;
}

const isSecret = (target: EventTarget | null) =>
  target instanceof HTMLInputElement && target.type === 'password';

/** The door of the site: a table that reacts to the form beside it. */
export function WelcomePage({ title, text, children, aside }: WelcomePageProps) {
  const card = useRef<HTMLDivElement>(null);
  const [letters, setLetters] = useState(0);
  const [secret, setSecret] = useState(false);
  useEffect(() => {
    const node = card.current;
    if (!node) return;
    // Only the length is looked at, and never that of a password.
    const count = ({ target }: Event) => {
      if (target instanceof HTMLInputElement && !isSecret(target)) setLetters(target.value.length);
    };
    const enter = ({ target }: Event) => {
      setSecret(isSecret(target));
    };
    const leave = () => {
      setSecret(false);
    };
    node.addEventListener('input', count);
    node.addEventListener('focusin', enter);
    node.addEventListener('focusout', leave);
    return () => {
      node.removeEventListener('input', count);
      node.removeEventListener('focusin', enter);
      node.removeEventListener('focusout', leave);
    };
  }, []);
  return (
    <div className={styles.page}>
      <PageTitle>{title}</PageTitle>
      <WelcomeScene letters={letters} secret={secret} />
      <div ref={card} className={styles.card}>
        <h1>{title}</h1>
        <p>{text}</p>
        {children}
        {aside}
      </div>
    </div>
  );
}
