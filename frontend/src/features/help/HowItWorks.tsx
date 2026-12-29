import { useEffect, useId, useRef, useState } from 'react';

import { t } from '@/i18n';
import { readStored, store } from '@/lib/stored';

import styles from './HowItWorks.module.css';
import { isWonder, type Tool } from './tools';

const PARTS = ['does', 'asks', 'gives'] as const;

interface HowItWorksProps {
  tool: Tool;
  /** The name on the door, when the help stands on one and not on the page of the tool. */
  door?: string;
}

/**
 * What a tool does, what it asks and what comes out. For a mouse, a finger or a keyboard.
 *
 * The page of a wonder opens with it, until the person has understood.
 */
export function HowItWorks({ tool, door }: HowItWorksProps) {
  const [greeting, setGreeting] = useState(
    () => !door && isWonder(tool) && readStored(`understood-${tool}`) === null,
  );
  const [kept, setKept] = useState(greeting);
  const [passing, setPassing] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  /** Where the mouse is since it came in: on the button, or on the words. */
  const mouse = useRef<'away' | 'button' | 'words'>('away');
  const id = useId();
  const open = kept || passing;

  useEffect(() => {
    if (!open) return;
    const close = ({ key }: KeyboardEvent) => {
      if (key !== 'Escape') return;
      put(true);
    };
    document.addEventListener('keydown', close);
    return () => {
      document.removeEventListener('keydown', close);
    };
  });

  function understand() {
    if (!greeting) return;
    store(`understood-${tool}`, 'yes');
    setGreeting(false);
  }

  function put(away: boolean) {
    setKept(!away);
    if (!away) return;
    setPassing(false);
    // The words vanish: a mouse that was on them is no longer here.
    if (mouse.current === 'words') mouse.current = 'away';
    understand();
  }

  return (
    <div
      className={[styles.help, door && styles.door, greeting && styles.greeting]
        .filter(Boolean)
        .join(' ')}
      // Not on "enter": a page that slides under a mouse at rest must open nothing.
      onPointerMove={({ pointerType, target }) => {
        if (pointerType !== 'mouse') return;
        if (mouse.current === 'away') setPassing(true);
        mouse.current = button.current?.contains(target as Node) ? 'button' : 'words';
      }}
      onPointerLeave={() => {
        mouse.current = 'away';
        setPassing(false);
      }}
    >
      <button
        ref={button}
        type="button"
        className="quiet"
        aria-label={door && t('help.door', { name: door })}
        aria-expanded={open}
        aria-controls={id}
        onClick={() => {
          put(kept);
        }}
      >
        <span aria-hidden="true">?</span> {!door && t('help.title')}
      </button>
      <div id={id} className={styles.panel} hidden={!open}>
        {open && (
          <dl>
            {PARTS.map((part) => (
              <div key={part}>
                <dt>{t(`help.${part}`)}</dt>
                <dd>{t(`help.${tool}.${part}`)}</dd>
              </div>
            ))}
          </dl>
        )}
        {greeting && (
          <button
            type="button"
            onClick={() => {
              put(true);
              button.current?.focus();
            }}
          >
            {t('help.understood')}
          </button>
        )}
      </div>
    </div>
  );
}
