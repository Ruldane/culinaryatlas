import { GestureText } from '@/features/gestures/GestureText';
import { ActionPicture } from '@/features/pictures/ActionPicture';
import { actionOf } from '@/features/pictures/actions';
import { language, t } from '@/i18n';
import type { StepItem } from '@/lib/api';

import styles from './MethodSteps.module.css';
import { formatDuration } from '@/i18n/quantity';

/** The steps along a dotted road. The drawing of each one does what the words ask. */
export function MethodSteps({ steps, lang }: { steps: StepItem[]; lang?: string }) {
  return (
    <ol lang={lang} className={styles.method}>
      {steps.map((step, position) => (
        <li key={`${String(position)} ${step.instruction}`} data-reveal="">
          <span className={styles.scene}>
            <ActionPicture action={actionOf(step.instruction)} />
          </span>
          <div>
            <p>
              <GestureText text={step.instruction} lang={lang} />
            </p>
            {step.duration_seconds !== null && (
              <small lang={language}>
                {t('timer.set', { time: formatDuration(step.duration_seconds) })}
              </small>
            )}
          </div>
        </li>
      ))}
    </ol>
  );
}
