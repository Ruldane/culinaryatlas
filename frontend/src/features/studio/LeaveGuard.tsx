import { type KeyboardEvent, useCallback } from 'react';
import { type BlockerFunction, useBeforeUnload, useBlocker } from 'react-router';

import { Button } from '@/components/ui/Button';
import { focusOnShow } from '@/components/ui/focus';
import { t } from '@/i18n';

import styles from './LeaveGuard.module.css';

/** Give this with a move that the page itself decides, once everything is saved. */
export const SETTLED = { state: { settled: true } };

/** Ask before unsaved words are lost, inside the site and when the tab closes. */
export function LeaveGuard({ active }: { active: boolean }) {
  const blocks = useCallback<BlockerFunction>(
    ({ currentLocation, nextLocation }) => {
      const settled = (nextLocation.state as { settled?: boolean } | null)?.settled;
      return active && !settled && currentLocation.pathname !== nextLocation.pathname;
    },
    [active],
  );
  const blocker = useBlocker(blocks);
  useBeforeUnload(
    useCallback(
      (event) => {
        if (active) event.preventDefault();
      },
      [active],
    ),
  );
  if (blocker.state !== 'blocked') return null;
  const onKeyDown = (event: KeyboardEvent) => {
    if (event.key === 'Escape') blocker.reset();
  };
  return (
    <div
      role="alertdialog"
      aria-labelledby="leave-title"
      aria-describedby="leave-text"
      className={styles.guard}
    >
      <h2 id="leave-title">{t('leave.title')}</h2>
      <p id="leave-text">{t('leave.text')}</p>
      <Button
        ref={focusOnShow}
        onKeyDown={onKeyDown}
        onClick={() => {
          blocker.reset();
        }}
      >
        {t('leave.stay')}
      </Button>
      <Button
        variant="secondary"
        onKeyDown={onKeyDown}
        onClick={() => {
          blocker.proceed();
        }}
      >
        {t('leave.go')}
      </Button>
    </div>
  );
}
