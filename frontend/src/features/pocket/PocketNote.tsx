import { Link } from 'react-router';

import { t } from '@/i18n';

import styles from './PocketNote.module.css';
import { useOnline, useTellTicks, useTicks } from './usePocket';

/** One line above every page when the network is gone, or when ticks still wait. */
export function PocketNote() {
  useTellTicks();
  const online = useOnline();
  const count = useTicks().length;
  return (
    <div aria-live="polite">
      {(!online || count > 0) && (
        <p className={styles.note}>
          {!online && <Link to="/pocket">{t('pocket.offline')}</Link>}
          {count > 0 && <span>{t('pocket.waiting', { count })}</span>}
        </p>
      )}
    </div>
  );
}
