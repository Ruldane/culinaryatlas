import type { ComponentProps } from 'react';
import { Link } from 'react-router';

import styles from './Button.module.css';

/**
 * `primary` is the one thing to do here, `secondary` is every other thing, `plain` is a small
 * help beside a text, and `bare` is a drawing or a card that is pressed: it brings its own look.
 */
export type ButtonVariant = 'primary' | 'secondary' | 'plain' | 'bare';

interface Look {
  variant?: ButtonVariant;
  /** Large for the one step that the whole page leads to. */
  size?: 'medium' | 'large';
}

type ButtonProps = ComponentProps<'button'> & Look;
type LinkProps = ComponentProps<typeof Link> & Look;
type AnchorProps = ComponentProps<'a'> & Look;

const lookOf = ({ variant = 'primary', size = 'medium' }: Look, className?: string) =>
  [variant !== 'bare' && styles.button, styles[variant], styles[size], className]
    .filter(Boolean)
    .join(' ');

/** What does something on this page. */
export function Button({ variant, size, type = 'button', className, ...button }: ButtonProps) {
  return <button {...button} type={type} className={lookOf({ variant, size }, className)} />;
}

/** A link that leads to the next step, and looks like it. */
export function ButtonLink({ variant, size, className, ...link }: LinkProps) {
  return <Link {...link} className={lookOf({ variant, size }, className)} />;
}

/** The same, for an address outside the pages of the site: a file or a message to write. */
export function ButtonAnchor({ variant, size, className, children, ...anchor }: AnchorProps) {
  return (
    <a {...anchor} className={lookOf({ variant, size }, className)}>
      {children}
    </a>
  );
}
