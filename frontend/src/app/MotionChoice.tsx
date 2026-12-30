import { Button } from '@/components/ui/Button';
import { t } from '@/i18n';
import { setCalm, useCalm } from '@/lib/calm';

import styles from './LanguageChoice.module.css';

/** Stop everything that moves by itself. */
export function MotionChoice() {
  const calm = useCalm();
  return (
    <div className={styles.choice}>
      <Button
        variant="plain"
        aria-pressed={calm}
        onClick={() => {
          setCalm(!calm);
        }}
      >
        {t('app.calm')}
      </Button>
    </div>
  );
}
