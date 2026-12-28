import { t } from '@/i18n';

import styles from './Notice.module.css';

/** Shown while a page waits for its data. */
export function Waiting() {
  return (
    <p className={styles.notice} role="status">
      {t('app.loading')}
    </p>
  );
}
