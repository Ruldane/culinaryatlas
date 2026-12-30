import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';

import styles from './StepTimer.module.css';
import { formatCountdown, isRunning, timeLeft } from './timers';
import type { TimerControls } from './useTimers';

interface StepTimerProps extends TimerControls {
  step: number;
  seconds: number;
}

/** The timer of the step on screen. */
export function StepTimer({ step, seconds, timers, now, change }: StepTimerProps) {
  const timer = timers[step];
  const left = timer ? timeLeft(timer, now) : seconds;
  const running = isRunning(timer) && left > 0;
  let start: 'timer.start' | 'timer.resume' = 'timer.start';
  if (timer) start = 'timer.resume';
  return (
    <div className={styles.timer} role="group" aria-label={t('timer.label', { step })}>
      <span className={styles.left} role="timer">
        {formatCountdown(left)}
      </span>
      {running && (
        <Button
          onClick={() => {
            change('pause', step, seconds);
          }}
        >
          {t('timer.pause')}
        </Button>
      )}
      {!running && left > 0 && (
        <Button
          onClick={() => {
            change('start', step, seconds);
          }}
        >
          {t(start)}
        </Button>
      )}
      {timer && (
        <Button
          variant="secondary"
          onClick={() => {
            change('reset', step, seconds);
          }}
        >
          {t('timer.reset')}
        </Button>
      )}
    </div>
  );
}
