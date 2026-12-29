import { useEffect, useId, useState } from 'react';

import { t } from '@/i18n';

import styles from './HowItWorks.module.css';
import type { Tool } from './tools';

const PARTS = ['does', 'asks', 'gives'] as const;

/** What a tool does, what it asks and what comes out. For a mouse, a finger or a keyboard. */
export function HowItWorks({ tool }: { tool: Tool }) {
  const [kept, setKept] = useState(false);
  const [passing, setPassing] = useState(false);
  const id = useId();
  const open = kept || passing;
  useEffect(() => {
    if (!open) return;
    const close = ({ key }: KeyboardEvent) => {
      if (key !== 'Escape') return;
      setKept(false);
      setPassing(false);
    };
    document.addEventListener('keydown', close);
    return () => {
      document.removeEventListener('keydown', close);
    };
  }, [open]);
  return (
    <div
      className={styles.help}
      onPointerEnter={({ pointerType }) => {
        if (pointerType === 'mouse') setPassing(true);
      }}
      onPointerLeave={() => {
        setPassing(false);
      }}
    >
      <button
        type="button"
        className="quiet"
        aria-expanded={open}
        aria-controls={id}
        onClick={() => {
          setKept(!kept);
          if (kept) setPassing(false);
        }}
      >
        <span aria-hidden="true">?</span> {t('help.title')}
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
      </div>
    </div>
  );
}
