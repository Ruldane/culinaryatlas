import { t } from '@/i18n';

import styles from './ServiceStatus.module.css';
import { useServiceStatus } from './useServiceStatus';

/** One line that tells whether the backend answers. */
export function ServiceStatus() {
  const state = useServiceStatus();
  return (
    <p role="status" className={styles.status} data-state={state}>
      {t(`status.${state}`)}
    </p>
  );
}
