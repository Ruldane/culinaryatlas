import { useEffect, useId, useRef, useState } from 'react';

import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import styles from './DoorHelp.module.css';
import { HelpWords } from './HelpWords';
import type { Tool } from './tools';

interface DoorHelpProps {
  tool: Tool;
  /** The name on the door. */
  name: string;
}

/** What is behind a door, before it is opened. For a mouse, a finger or a keyboard. */
export function DoorHelp({ tool, name }: DoorHelpProps) {
  const [kept, setKept] = useState(false);
  const [passing, setPassing] = useState(false);
  const button = useRef<HTMLButtonElement>(null);
  /** Where the mouse is since it came in: on the button, or on the words. */
  const mouse = useRef<'away' | 'button' | 'words'>('away');
  const id = useId();
  const open = kept || passing;

  function putAway() {
    setKept(false);
    setPassing(false);
    // The words vanish: a mouse that was on them is no longer here.
    if (mouse.current === 'words') mouse.current = 'away';
  }

  useEffect(() => {
    if (!open) return;
    const close = ({ key }: KeyboardEvent) => {
      if (key === 'Escape') putAway();
    };
    document.addEventListener('keydown', close);
    return () => {
      document.removeEventListener('keydown', close);
    };
  });

  return (
    <div
      className={styles.help}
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
      <Button
        ref={button}
        variant="bare"
        className={styles.button}
        aria-label={t('help.door', { name })}
        aria-expanded={open}
        aria-controls={id}
        onClick={() => {
          if (kept) putAway();
          else setKept(true);
        }}
      >
        <span aria-hidden="true">?</span>
      </Button>
      <div id={id} className={styles.panel} hidden={!open}>
        {open && <HelpWords tool={tool} />}
      </div>
    </div>
  );
}
