import { t } from '@/i18n';

import styles from './reading.module.css';
import type { Reading } from './useReading';

/** Offered when the recipe uses cups, ounces, pounds or Fahrenheit. */
export function MeasureChoice({ measures }: Pick<Reading, 'measures'>) {
  if (!measures.offered) return null;
  return (
    <label className={styles.measures}>
      <input
        type="checkbox"
        checked={measures.metric}
        onChange={(event) => {
          measures.setMetric(event.target.checked);
        }}
      />
      <span>{t('measures.metric')}</span>
    </label>
  );
}
