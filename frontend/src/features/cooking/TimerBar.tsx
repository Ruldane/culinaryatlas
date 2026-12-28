import { t } from '@/i18n';

import styles from './TimerBar.module.css';
import { formatCountdown, timeLeft } from './timers';
import type { TimerControls } from './useTimers';

interface TimerBarProps extends TimerControls {
  /** Step on screen. Its own timer is already there. */
  current: number;
  onOpen: (step: number) => void;
}

/** Timers of the other steps, and an alert for each one that ends, wherever the cook is. */
export function TimerBar({ timers, now, change, current, onOpen }: TimerBarProps) {
  const all = Object.entries(timers).map(([step, timer]) => ({
    step: Number(step),
    left: timeLeft(timer, now),
  }));
  const over = all.filter(({ left }) => left === 0);
  const others = all.filter(({ step, left }) => left > 0 && step !== current);
  return (
    <>
      {/* Always there: a screen reader only announces what changes inside. */}
      <div role="alert" className={styles.over}>
        {over.map(({ step }) => (
          <p key={step}>
            {t('timer.over', { step })}{' '}
            <button
              type="button"
              onClick={() => {
                change('reset', step, 0);
              }}
            >
              {t('timer.stop')}
            </button>
          </p>
        ))}
      </div>
      {others.length > 0 && (
        <ul className={styles.others} aria-label={t('timer.all')}>
          {others.map(({ step, left }) => (
            <li key={step}>
              <button
                type="button"
                className="quiet"
                onClick={() => {
                  onOpen(step);
                }}
              >
                {t('timer.goTo', { step })} <strong>{formatCountdown(left)}</strong>
              </button>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
