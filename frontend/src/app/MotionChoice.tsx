import { t } from '@/i18n';
import { setCalm, useCalm } from '@/lib/calm';

import styles from './LanguageChoice.module.css';

/** Stop everything that moves by itself. */
export function MotionChoice() {
  const calm = useCalm();
  return (
    <div className={styles.choice}>
      <button
        type="button"
        aria-pressed={calm}
        onClick={() => {
          setCalm(!calm);
        }}
      >
        {t('app.calm')}
      </button>
    </div>
  );
}
